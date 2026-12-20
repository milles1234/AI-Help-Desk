"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    llm_api_key: str = ""
    llm_base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai/"
    model_name: str = "gemini-3.5-flash-lite"
    embedding_model: str = "gemini-embedding-001"
    embedding_dimensions: int = 1536

    guardrail_model_name: str = ""
    guardrail_timeout_seconds: float = 8.0
    guardrail_fail_closed: bool = True
    max_input_chars: int = 4000

    database_url: str = "postgresql://helpdesk:password@postgres:5432/helpdesk"
    readonly_database_url: str = "postgresql://readonly:password@postgres:5432/helpdesk"
    mcp_server_url: str = "http://mcp_server:8001/sse"

    stt_provider: str = "faster_whisper"
    whisper_model_size: str = "base"
    whisper_compute_type: str = "int8"
    tts_provider: str = "browser"
    openai_api_key: str = ""
    deepgram_api_key: str = ""
    elevenlabs_api_key: str = ""


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
