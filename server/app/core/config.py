from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "两本账"
    database_url: str = "mysql+pymysql://liangben:liangben@127.0.0.1:3306/liangben?charset=utf8mb4"
    jwt_secret: str = "dev-secret-change-me-please-32b"
    token_days: int = 14

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
