from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    app_port: int = 8000
    api_prefix: str = "/api"

    postgres_user: str
    postgres_password: str
    postgres_host: str = "db"
    postgres_port: int = 5432
    postgres_db: str

    jwt_secret: str
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60

    admin_email: str = ""
    admin_password: str = ""
    admin_nombre: str = "Admin"
    admin_apellido: str = "TravelCoop"
    admin_dni: str = "00000000"

    redis_host: str = "redis"
    redis_port: int = 6379
    redis_db: int = 0
    cache_ttl_localidades: int = 86400

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()