import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    postgres_user: str = os.getenv("POSTGRES_USER", "postgres")
    postgres_password: str = os.getenv("POSTGRES_PASSWORD", "root")
    postgres_server: str = os.getenv("POSTGRES_SERVER", "localhost")
    postgres_port: str = os.getenv("POSTGRES_PORT", "5432")
    postgres_db: str = os.getenv("POSTGRES_DB", "eventease_db")

    sqlalchemy_database_url: str = (
        f"postgresql://{postgres_user}:{postgres_password}@{postgres_server}:"
        f"{postgres_port}/{postgres_db}"
    )
    jwt_secret_key: str = os.getenv("JWT_SECRET_KEY", "devsecret_change_me")
    jwt_algorithm: str = "HS256"
    access_token_expires_minutes: int = 60 * 24


settings = Settings()


