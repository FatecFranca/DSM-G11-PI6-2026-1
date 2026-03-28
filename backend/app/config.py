from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/hortivision"
    AI_SERVICE_URL: str = "http://localhost:8001"
    DEBUG: bool = False
    JWT_SECRET: str = "hortivision-secret-troque-em-producao"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 480  # 8 horas

    class Config:
        env_file = ".env"


settings = Settings()
