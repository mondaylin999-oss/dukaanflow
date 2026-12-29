from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "DukaanFlow"
    app_env: str = "development"
    secret_key: str = "dev-only-change-me-dukaanflow"
    frontend_url: str = "http://localhost:3000"
    backend_url: str = "http://localhost:8000"
    cors_origins: str = "http://localhost:3000"

    database_url: str = "sqlite:///./dukaanflow.db"

    jwt_expire_minutes: int = 10080
    jwt_algorithm: str = "HS256"

    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"
    whisper_model: str = "whisper-1"
    ai_timeout_seconds: int = 60

    demo_mode: bool = True
    seed_demo_data: bool = True
    max_audio_size_mb: int = 10
    rate_limit_per_minute: int = 120
    default_timezone: str = "Asia/Kolkata"

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]

    @property
    def max_audio_size_bytes(self) -> int:
        return self.max_audio_size_mb * 1024 * 1024

    @property
    def live_ai_enabled(self) -> bool:
        return bool(self.openai_api_key.strip()) and not self.demo_mode

    @property
    def assistant_mode(self) -> str:
        return "live" if self.live_ai_enabled else "demo"

    @property
    def assistant_mode_label(self) -> str:
        if self.live_ai_enabled:
            return "Live AI provider"
        return "Demo mode: rule-based fallback (no live AI API)"


@lru_cache
def get_settings() -> Settings:
    return Settings()
