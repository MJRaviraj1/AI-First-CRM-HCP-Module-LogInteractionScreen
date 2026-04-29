from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI First CRM HCP Module"
    environment: str = "local"
    api_prefix: str = "/api"
    frontend_origin: str = "http://localhost:5173"

    groq_api_key: str = ""
    groq_model: str = "gemma2-9b-it"
    groq_context_model: str = "llama-3.3-70b-versatile"

    database_url: str = "sqlite:///./ai_crm.db"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()

