from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    opcortex_env: str = "development"

    database_url: str = "postgresql+asyncpg://opcortex:opcortex@localhost:5432/contractmesh"
    redis_url: str = "redis://localhost:6379/0"

    contractmesh_jwt_private_key_path: str = ".secrets/jwt_private.pem"
    contractmesh_jwt_public_key_path: str = ".secrets/jwt_public.pem"
    contractmesh_access_token_ttl_minutes: int = 15
    contractmesh_refresh_token_ttl_days: int = 7

    contractmesh_field_encryption_key: str = ""

    contractmesh_cors_origins: str = "http://localhost:3000"

    contractmesh_min_samples_for_inference: int = 20
    contractmesh_inference_window: int = 100
    contractmesh_sample_retention_hours: int = 24
    contractmesh_strict_nullability: bool = True
    contractmesh_max_ingest_body_bytes: int = 256 * 1024

    anthropic_api_key: str = ""

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.contractmesh_cors_origins.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        return self.opcortex_env == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
