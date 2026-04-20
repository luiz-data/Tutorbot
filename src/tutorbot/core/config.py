"""Application configuration via pydantic-settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration loaded from environment variables / .env file."""

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

    google_api_key: str
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    app_debug: bool = False
    chroma_persist_dir: str = "./data/chroma"
    pdf_data_dir: str = "./data/pdfs"
    chunk_size: int = 800
    chunk_overlap: int = 100
    top_k_results: int = 3
    session_max_messages: int = 20
    gemini_model: str = "gemini-2.5-flash"
    embedding_model: str = "models/text-embedding-004"


def get_settings() -> Settings:
    """Return a fresh Settings instance loaded from env / .env file."""
    return Settings()  # type: ignore[call-arg]
