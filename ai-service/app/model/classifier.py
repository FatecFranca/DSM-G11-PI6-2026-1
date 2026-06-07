"""
Classificador CNN treinado no Fruits-360.

Treino:
    python -m app.model.train --dataset-path ./data/fruits-360
"""

import json
import random
from pathlib import Path

import numpy as np
from PIL import Image

from app.config import settings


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

_model = None
_class_labels: list[str] | None = None


def _load_labels() -> list[str]:
    labels_path = Path(settings.LABELS_PATH)
    if not labels_path.exists():
        raise FileNotFoundError(
            f"Label map not found at {labels_path}. Train the model first or set USE_MOCK=True."
        )
    with labels_path.open("r", encoding="utf-8-sig") as handle:
        labels = json.load(handle)

    if isinstance(labels, dict) and "classes" in labels:
        return [entry.get("display_name", entry["name"]) for entry in labels["classes"]]
    return labels


def _load_model():
    import tensorflow as tf  # noqa: PLC0415

    global _model, _class_labels  # noqa: PLW0603
    weights_path = Path(settings.MODEL_PATH)
    if not weights_path.exists():
        raise FileNotFoundError(
            f"Model weights not found at {weights_path}. "
            "Train the model first or set USE_MOCK=True."
        )

    _model = tf.keras.models.load_model(str(weights_path))
    _class_labels = _load_labels()
    num_outputs = int(_model.output_shape[-1])
    if num_outputs != len(_class_labels):
        raise RuntimeError(
            "Model and labels are incompatible: "
            f"model returns {num_outputs} classes, but labels file has {len(_class_labels)}. "
            "Regenerate labels.json from the same dataset used for training or train the model again."
        )


def model_status() -> dict:
    model_path = Path(settings.MODEL_PATH)
    labels_path = Path(settings.LABELS_PATH)
    return {
        "model_exists": model_path.exists(),
        "labels_exists": labels_path.exists(),
        "model_path": str(model_path),
        "labels_path": str(labels_path),
    }


def predict(image_bytes: bytes) -> dict:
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
        "model_version": "mock",
    }


def _real_predict(image_bytes: bytes) -> dict:
    import io  # noqa: PLC0415

    global _model  # noqa: PLW0603
    if _model is None:
        _load_model()

    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize((settings.IMAGE_SIZE, settings.IMAGE_SIZE))
    arr = np.array(img, dtype="float32")
    arr = np.expand_dims(arr, axis=0)

    predictions = _model.predict(arr, verbose=0)
    class_idx = int(np.argmax(predictions[0]))
    confidence = float(predictions[0][class_idx])

    product_name = (
        _class_labels[class_idx]
        if _class_labels is not None and class_idx < len(_class_labels)
        else f"class_{class_idx}"
    )
    product_code = f"{3000 + class_idx:04d}"
    return {
        "product_name": product_name,
        "product_code": product_code,
        "confidence": round(confidence, 4),
        "model_version": "fruits360-cnn-v1",
    }
