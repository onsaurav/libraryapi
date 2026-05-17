from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Library API"
    database_url: str = "sqlite:///./libraryapidb.sqlite"
    secret_key: str = "change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    class Config:
        env_file = ".env"


settings = Settings()
