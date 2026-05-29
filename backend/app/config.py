from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/hortivision"
    AI_SERVICE_URL: str = "http://localhost:8001"
    DEBUG: bool = False

    JWT_SECRET: str = "hortivision-secret-troque-em-producao"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 480

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    UPLOAD_DIR: str = "uploads"
    CONFIDENCE_WARN_THRESHOLD: float = 0.5

    DB_CREATE_ALL: bool = False

    class Config:
        env_file = ".env"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()
