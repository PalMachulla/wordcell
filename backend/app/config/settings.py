"""
Application settings and configuration
"""

from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # API Keys
    anthropic_api_key: str
    tavily_api_key: str
    langsmith_api_key: Optional[str] = None
    langsmith_project: str = "eidra-ai-assessment"

    # Application
    environment: str = "development"
    api_port: int = 8000
    api_host: str = "0.0.0.0"

    # CORS
    cors_origins: str = "http://localhost:3000"

    # Database
    database_url: str = "sqlite:///./eidra.db"

    # Session
    session_timeout_minutes: int = 60
    max_concurrent_assessments: int = 10

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS origins from comma-separated string"""
        return [origin.strip() for origin in self.cors_origins.split(",")]

    @property
    def is_development(self) -> bool:
        """Check if running in development mode"""
        return self.environment.lower() == "development"


# Global settings instance
settings = Settings()
