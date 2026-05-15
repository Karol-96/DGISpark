from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_url: str = "http://localhost:3000"
    api_url: str = "http://localhost:8000"

    database_url: str = "postgresql+psycopg://contentfactory:contentfactory@localhost:5432/contentfactory"
    redis_url: str = "redis://localhost:6379/0"

    s3_endpoint: str = "http://localhost:9000"
    s3_region: str = "us-east-1"
    s3_bucket: str = "contentfactory-media"
    s3_access_key: str = "minioadmin"
    s3_secret_key: str = "minioadmin"
    s3_public_url: str = "http://localhost:9000"

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "gemma4:31b"

    clerk_jwt_issuer: str = ""
    clerk_secret_key: str = ""

    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""
    stripe_price_starter: str = ""
    stripe_price_growth: str = ""

    meta_app_id: str = ""
    meta_app_secret: str = ""
    meta_redirect_uri: str = "http://localhost:3000/api/auth/meta/callback"

    resend_api_key: str = ""
    resend_from: str = "ContentFactory <hello@contentfactory.local>"

    encryption_key: str = "dev-only-not-secure-32bytes-aaaa"


@lru_cache
def get_settings() -> Settings:
    return Settings()
