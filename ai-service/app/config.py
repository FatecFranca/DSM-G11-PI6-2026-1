from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    MODEL_PATH: str = "app/model/weights/fruits360_cnn.h5"
    USE_MOCK: bool = True  # Set to False once real model weights are loaded
    IMAGE_SIZE: int = 100  # Fruits-360 images are 100x100

    class Config:
        env_file = ".env"


settings = Settings()
