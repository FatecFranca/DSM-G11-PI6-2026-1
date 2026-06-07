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
    S3_ENDPOINT_URL: str | None = None
    S3_ACCESS_KEY: str | None = None
    S3_SECRET_KEY: str | None = None
    S3_BUCKET: str = "hortivision-images"
    S3_REGION: str = "us-east-1"
    CONFIDENCE_WARN_THRESHOLD: float = 0.5
    RABBITMQ_URL: str = "amqp://guest:guest@localhost:5672/"
    RABBITMQ_EXCHANGE: str = "hortivision.identificacoes"
    RABBITMQ_QUEUE: str = "identificacoes.processar"
    RABBITMQ_RETRY_EXCHANGE: str = "hortivision.identificacoes.retry"
    RABBITMQ_RETRY_QUEUE: str = "identificacoes.retry"
    RABBITMQ_DLX_EXCHANGE: str = "hortivision.identificacoes.dlx"
    RABBITMQ_DLQ: str = "identificacoes.dlq"
    RABBITMQ_RETRY_DELAY_MS: int = 5000
    RABBITMQ_MAX_RETRIES: int = 3

    DB_CREATE_ALL: bool = False

    class Config:
        env_file = ".env"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()
