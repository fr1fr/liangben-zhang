from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "两本账"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
