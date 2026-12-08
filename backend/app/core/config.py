from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://user:pass@localhost:5432/schedule"
    llm_api_key: str = ""
    llm_base_url: str = "http://host.docker.internal:11434/v1"
    llm_model: str = "qwen2.5:7b"
    timezone: str = "Europe/Moscow"

    class Config:
        env_file = ".env"

settings = Settings()