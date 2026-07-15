"""Application settings loaded from environment / .env."""

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    """Typed runtime config. Secrets stay in .env (gitignored)."""

    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gemini_api_key: str = Field(default="", description="Required for live Gemini calls")

    gemini_llm_model: str = "gemini-flash-latest"
    gemini_judge_model: str = "gemini-pro-latest"
    gemini_data_model: str = "gemini-3.1-flash-lite"
    gemini_embedding_model: str = "gemini-embedding-2"

    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = "https://cloud.langfuse.com"

    chroma_path: str = ".chroma"
    data_dir: str = "data"

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls,
        init_settings,
        env_settings,
        dotenv_settings,
        file_secret_settings,
    ):
        # Prefer project .env over inherited shell exports (e.g. stale LANGFUSE_* in ~/.zshrc).
        return (
            init_settings,
            dotenv_settings,
            env_settings,
            file_secret_settings,
        )

    @property
    def data_path(self) -> Path:
        path = Path(self.data_dir)
        return path if path.is_absolute() else ROOT_DIR / path

    @property
    def chroma_persist_path(self) -> Path:
        path = Path(self.chroma_path)
        return path if path.is_absolute() else ROOT_DIR / path

    def require_gemini(self) -> str:
        """Fail loudly when a Gemini call is attempted without a key."""
        if not self.gemini_api_key.strip():
            raise ValueError(
                "GEMINI_API_KEY is missing. Copy .env.example to .env and set the key."
            )
        return self.gemini_api_key

    @property
    def langfuse_enabled(self) -> bool:
        return bool(self.langfuse_public_key and self.langfuse_secret_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
