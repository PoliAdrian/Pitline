from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Pitline"
    DATABASE_URL: str = "sqlite:///./data/pitline.db"
    PUBLIC_APP_URL: str = "http://localhost:8000"
    N8N_WEBHOOK_URL: str = ""
    TELEGRAM_BOT_TOKEN: str = ""
    GOOGLE_REVIEW_URL: str = "https://g.page/r/pitline-taller/review"
    AUTO_SEED: bool = True
    DAILY_APPOINTMENT_CAPACITY: int = 8
    CORS_ORIGINS: str = "*"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
