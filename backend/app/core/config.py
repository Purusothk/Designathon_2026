from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://postgres:ChangeMe@localhost:5432/cashless_claims"
    cors_origins: str = "http://localhost:5173"
    upload_dir: str = "../data/uploads"
    max_upload_mb: int = 20
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"
    anthropic_api_key: str = ""
    llm_model: str = "claude-3-5-sonnet-latest"
    llm_provider: str = "anthropic"
    ai_enabled: bool = True
    use_cache: bool = True
    model_config = SettingsConfigDict(env_file="../.env", extra="ignore")
    @property
    def cors_list(self):
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

settings = Settings()
