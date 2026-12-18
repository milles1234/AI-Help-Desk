"""Shared embedding client with configurable base_url and vector normalization."""

import math

from openai import OpenAI

from app.config import get_settings


def _l2_normalize(vector: list[float]) -> list[float]:
    norm = math.sqrt(sum(v * v for v in vector))
    if norm == 0.0:
        return vector
    return [v / norm for v in vector]


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a batch of strings using the configured OpenAI-compatible embeddings endpoint."""
    settings = get_settings()
    api_key = settings.llm_api_key or settings.openai_api_key
    if not api_key:
        raise RuntimeError("Set LLM_API_KEY (or OPENAI_API_KEY) in .env before embedding.")

    client = OpenAI(
        api_key=api_key,
        base_url=settings.llm_base_url or None,
    )
    response = client.embeddings.create(
        model=settings.embedding_model,
        input=texts,
        dimensions=settings.embedding_dimensions,
    )
    return [_l2_normalize(item.embedding) for item in response.data]
