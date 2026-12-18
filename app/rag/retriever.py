"""Policy RAG retriever tool backed by PostgreSQL + pgvector."""

import psycopg
from langchain_core.tools import tool
from langchain_openai import OpenAIEmbeddings

from app.config import get_settings

DEFAULT_TOP_K = 4
DEFAULT_MIN_SIMILARITY = 0.35


def query_policy_chunks(
    query: str,
    top_k: int = DEFAULT_TOP_K,
    min_similarity: float = DEFAULT_MIN_SIMILARITY,
) -> list[dict]:
    """Query pgvector for policy chunks above the similarity threshold."""
    settings = get_settings()
    api_key = settings.openai_api_key or settings.llm_api_key
    if not api_key:
        return []

    embedder = OpenAIEmbeddings(model=settings.embedding_model, api_key=api_key)
    query_vec = embedder.embed_query(query)
    vec_literal = "[" + ",".join(f"{v:.8f}" for v in query_vec) + "]"

    with psycopg.connect(settings.readonly_database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT doc_name, section, category, content,
                       1 - (embedding <=> %s::vector) AS similarity
                FROM policy_chunks
                ORDER BY embedding <=> %s::vector
                LIMIT %s
                """,
                (vec_literal, vec_literal, top_k),
            )
            rows = cur.fetchall()

    results = []
    for doc_name, section, category, content, similarity in rows:
        if similarity is not None and float(similarity) >= min_similarity:
            results.append(
                {
                    "doc": doc_name,
                    "section": section,
                    "category": category,
                    "content": content,
                    "similarity": round(float(similarity), 4),
                }
            )
    return results


@tool
def search_policies(query: str) -> dict:
    """Search verified HR and IT policy documents for rules, numbers, and procedures.

    Returns matching chunks wrapped as untrusted data plus verified source metadata,
    or indicates that no relevant policy was found.
    """
    matches = query_policy_chunks(query)
    if not matches:
        return {
            "found": False,
            "message": "No relevant policy found in the verified company policy documents.",
            "sources": [],
            "chunks": [],
        }

    sources = [{"doc": m["doc"], "section": m["section"]} for m in matches]
    # Wrap policy content in an explicit data block to mitigate indirect prompt injection.
    chunks = [
        f"<policy_data doc='{m['doc']}' section='{m['section']}'>\n{m['content']}\n</policy_data>"
        for m in matches
    ]
    return {
        "found": True,
        "sources": sources,
        "chunks": chunks,
    }
