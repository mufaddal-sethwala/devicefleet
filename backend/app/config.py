"""Application configuration using pydantic-settings."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Database
    database_url: str = "postgresql://devicefleet:devicefleet@localhost:5432/devicefleet"

    # Backend Server
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    secret_key: str = "dev-secret-key-change-in-production"
    debug: bool = True

    # Device Mode
    device_mode: Literal["simulated", "real"] = "simulated"
    simulated_device_count: int = 6

    # ADB Configuration
    adb_path: str = "/usr/bin/adb"
    adb_server_host: str = "localhost"
    adb_server_port: int = 5037

    # Emulator Configuration
    emulator_path: str = "/usr/bin/emulator"
    avd_home: str = "~/.android/avd"

    # Job Queue
    job_max_retries: int = 3
    job_retry_delay_seconds: int = 30
    job_timeout_seconds: int = 3600

    # OCR
    tesseract_path: str = "/usr/bin/tesseract"
    tesseract_lang: str = "eng"

    # LLM Integration
    llm_enabled: bool = False
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama2"

    # CORS
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse CORS origins into a list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
