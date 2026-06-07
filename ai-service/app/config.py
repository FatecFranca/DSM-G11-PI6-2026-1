from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    MODEL_PATH: str = "app/model/weights/fruits360_cnn.h5"
    LABELS_PATH: str = "app/model/labels.json"
    DATASET_PATH: str = "./data/fruits-360"
    USE_MOCK: bool = False
    IMAGE_SIZE: int = 100
    BATCH_SIZE: int = 16
    EPOCHS: int = 20
    VALIDATION_SPLIT: float = 0.2
    CONFIDENCE_THRESHOLD: float = 0.6
    TOP_K: int = 3

    # Backward-compatible names used by newer training helpers.
    DATASET_DIR: str = "./data/fruits-360"
    TRAIN_EPOCHS: int = 20
    TRAIN_FINE_TUNE_EPOCHS: int = 0
    TRAIN_BATCH_SIZE: int = 16

    class Config:
        env_file = ".env"


settings = Settings()
