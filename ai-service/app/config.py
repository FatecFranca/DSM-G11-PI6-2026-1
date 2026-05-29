from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    MODEL_PATH: str = "app/model/weights/fruits360_cnn.keras"
    LABELS_PATH: str = "app/model/weights/labels.json"
    USE_MOCK: bool = False
    IMAGE_SIZE: int = 100

    DATASET_DIR: str = "data/fruits-360"
    TRAIN_EPOCHS: int = 15
    TRAIN_FINE_TUNE_EPOCHS: int = 5
    TRAIN_BATCH_SIZE: int = 32

    class Config:
        env_file = ".env"


settings = Settings()
