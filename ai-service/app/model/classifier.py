"""
CNN classifier for Fruits-360 dataset.

Dataset: https://www.kaggle.com/datasets/moltean/fruits
Classes: 131 fruit/vegetable categories
Input:   100x100 RGB images
Output:  class label + confidence score

Training (future):
    1. Download Fruits-360 from Kaggle.
    2. Set USE_MOCK=False in .env.
    3. Run: python -m app.model.train
    4. Place generated weights at MODEL_PATH.
"""

import random
from pathlib import Path

from app.config import settings

# Mock PLU codes (real PLU ranges: 3000-4999 for produce)
MOCK_CATALOG: list[dict] = [
    {"name": "Apple Fuji", "code": "4129"},
    {"name": "Banana", "code": "4011"},
    {"name": "Strawberry", "code": "3176"},
    {"name": "Mango", "code": "3114"},
    {"name": "Lemon", "code": "4053"},
    {"name": "Grape White", "code": "4022"},
    {"name": "Pineapple", "code": "4430"},
    {"name": "Watermelon", "code": "3421"},
    {"name": "Orange", "code": "4012"},
    {"name": "Carrot", "code": "4562"},
    {"name": "Tomato", "code": "3664"},
    {"name": "Avocado", "code": "4046"},
]

_model = None  # lazy-loaded


def _load_model():
    """Load TensorFlow model from disk. Called once on first prediction."""
    import tensorflow as tf  # noqa: PLC0415 — optional heavy import

    global _model  # noqa: PLW0603
    weights_path = Path(settings.MODEL_PATH)
    if not weights_path.exists():
        raise FileNotFoundError(
            f"Model weights not found at {weights_path}. "
            "Train the model first or set USE_MOCK=True."
        )
    _model = tf.keras.models.load_model(str(weights_path))


def predict(image_bytes: bytes) -> dict:
    """
    Classify an image and return product_name, product_code, confidence.

    In mock mode returns a random catalog entry with simulated confidence.
    In real mode loads the CNN and runs inference on the 100x100 image.
    """
    if settings.USE_MOCK:
        return _mock_predict()
    return _real_predict(image_bytes)


def _mock_predict() -> dict:
    item = random.choice(MOCK_CATALOG)
    confidence = round(random.uniform(0.75, 0.99), 4)
    return {
        "product_name": item["name"],
        "product_code": item["code"],
        "confidence": confidence,
    }


def _real_predict(image_bytes: bytes) -> dict:
    import io  # noqa: PLC0415

    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    global _model  # noqa: PLW0603
    if _model is None:
        _load_model()

    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize((settings.IMAGE_SIZE, settings.IMAGE_SIZE))
    arr = np.array(img, dtype="float32") / 255.0
    arr = np.expand_dims(arr, axis=0)  # (1, 100, 100, 3)

    predictions = _model.predict(arr)
    class_idx = int(np.argmax(predictions[0]))
    confidence = float(predictions[0][class_idx])

    # MOCK_CATALOG used as label map until real labels file is added
    item = MOCK_CATALOG[class_idx % len(MOCK_CATALOG)]
    return {
        "product_name": item["name"],
        "product_code": item["code"],
        "confidence": round(confidence, 4),
    }
