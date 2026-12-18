"""Application configuration loaded from environment variables."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    llm_api_key: str = ""
    model_name: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"

    database_url: str = "postgresql://helpdesk:password@postgres:5432/helpdesk"
    readonly_database_url: str = "postgresql://readonly:password@postgres:5432/helpdesk"
    mcp_server_url: str = "http://mcp_server:8001/sse"

    stt_provider: str = "whisper"
    tts_provider: str = "openai"
    openai_api_key: str = ""
    deepgram_api_key: str = ""
    elevenlabs_api_key: str = ""


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
