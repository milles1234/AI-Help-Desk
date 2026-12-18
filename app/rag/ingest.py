"""Ingest Markdown policy documents from data/policies/ into pgvector.

Run with:
    python -m app.rag.ingest
"""

from pathlib import Path
import re

import psycopg
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import get_settings

POLICIES_DIR = Path(__file__).resolve().parents[2] / "data" / "policies"


def _extract_category(text: str) -> str:
    match = re.search(r"\*\*Category:\*\*\s*(HR|IT)", text, re.IGNORECASE)
    return match.group(1).upper() if match else "HR"


def _split_markdown_by_sections(doc_name: str, text: str) -> list[dict]:
    category = _extract_category(text)
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1400,  # ~350 tokens
        chunk_overlap=200,
    )

    sections = re.split(r"(?m)^##\s+(.+)$", text)
    chunks: list[dict] = []

    if len(sections) == 1:
        for piece in splitter.split_text(text.strip()):
            chunks.append(
                {"doc_name": doc_name, "section": "Overview", "category": category, "content": piece}
            )
        return chunks

    intro = sections[0].strip()
    if intro:
        for piece in splitter.split_text(intro):
            chunks.append(
                {"doc_name": doc_name, "section": "Overview", "category": category, "content": piece}
            )

    for idx in range(1, len(sections), 2):
        section_title = sections[idx].strip()
        section_body = sections[idx + 1].strip() if idx + 1 < len(sections) else ""
        if not section_body:
            continue
        for piece in splitter.split_text(section_body):
            chunks.append(
                {
                    "doc_name": doc_name,
                    "section": section_title,
                    "category": category,
                    "content": f"## {section_title}\n\n{piece}",
                }
            )
    return chunks


def ingest_policies(policies_dir: Path = POLICIES_DIR) -> int:
    """Chunk, embed, and store all policy Markdown files in pgvector."""
    settings = get_settings()
    api_key = settings.openai_api_key or settings.llm_api_key
    if not api_key:
        raise RuntimeError("Set OPENAI_API_KEY or LLM_API_KEY in .env before running ingestion.")

    policy_files = sorted(policies_dir.glob("*.md"))
    if not policy_files:
        raise FileNotFoundError(f"No Markdown policy files found in {policies_dir}")

    all_chunks: list[dict] = []
    for path in policy_files:
        content = path.read_text(encoding="utf-8")
        all_chunks.extend(_split_markdown_by_sections(path.name, content))

    embedder = OpenAIEmbeddings(model=settings.embedding_model, api_key=api_key)
    vectors = embedder.embed_documents([chunk["content"] for chunk in all_chunks])

    with psycopg.connect(settings.database_url) as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE policy_chunks RESTART IDENTITY;")
            for chunk, vec in zip(all_chunks, vectors, strict=True):
                vec_literal = "[" + ",".join(f"{v:.8f}" for v in vec) + "]"
                cur.execute(
                    """
                    INSERT INTO policy_chunks (doc_name, section, category, content, embedding)
                    VALUES (%s, %s, %s, %s, %s::vector)
                    """,
                    (
                        chunk["doc_name"],
                        chunk["section"],
                        chunk["category"],
                        chunk["content"],
                        vec_literal,
                    ),
                )
        conn.commit()

    return len(all_chunks)


if __name__ == "__main__":
    count = ingest_policies()
    print(f"Ingested {count} policy chunks into pgvector.")
