"""
Configuration Management using Pydantic Settings
- Validates env vars at startup (fail fast)
- Secrets masked in logs (SecretStr)
"""

from functools import lru_cache
from typing import Literal, Optional

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    llm_provider: Literal["groq", "openai"] = Field(default="groq")

    # === Groq LLM /Open AI===
    groq_api_key: Optional[SecretStr] = Field(default=None, description="Groq API Key")
    openai_api_key: Optional[SecretStr] = Field(default=None, description="OpenAI API Key")

    # === LangSmith Observability ===
    langchain_tracing_v2: bool = Field(default=True)
    langchain_api_key: SecretStr = Field(..., description="LangSmith API Key")
    langchain_project: str = Field(default="dexter")
    langchain_endpoint: str = Field(default="https://api.smith.langchain.com")

    # === Application ===
    app_env: Literal["development", "staging", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "DEBUG"
    log_file_path: str = Field(default="logs/dexter.log")

    # === Timeouts (seconds) ===
    agent_timeout: int = Field(default=30, ge=5, le=120)
    llm_timeout: int = Field(default=60, ge=10, le=180)

    # === Retry Config ===
    max_retries: int = Field(default=3, ge=1, le=10)
    retry_delay: float = Field(default=1.0, ge=0.1, le=10.0)

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()