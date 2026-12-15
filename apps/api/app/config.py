from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "sqlite:///./eventhall.db"
    app_name: str = "EventHall API"
    cors_origins: str = "http://localhost:3000"  # comma separated
    staff_api_key: str = ""  # holds are disabled while empty
    inquiries_per_minute: int = 10
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
