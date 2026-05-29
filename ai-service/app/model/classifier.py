"""
Classificador CNN treinado no Fruits-360.

Treino: python -m app.model.train  (ver ai-service/TRAINING.md)
"""

from pathlib import Path

import numpy as np

from app.config import settings
from app.model.labels_io import load_labels
from app.model.preprocess import preprocess_bytes

_model = None
_labels: dict | None = None


def _load_labels() -> dict:
    global _labels  # noqa: PLW0603
    if _labels is None:
        _labels = load_labels(Path(settings.LABELS_PATH))
    return _labels


def _load_model():
    import tensorflow as tf  # noqa: PLC0415

    global _model  # noqa: PLW0603
    weights_path = Path(settings.MODEL_PATH)
    if not weights_path.exists():
        raise FileNotFoundError(
            f"Modelo não encontrado em {weights_path}.\n"
            "Baixe o Fruits-360, execute: python -m app.model.train\n"
            "Guia: ai-service/TRAINING.md"
        )
    _model = tf.keras.models.load_model(str(weights_path))


def model_status() -> dict:
    model_path = Path(settings.MODEL_PATH)
    labels_path = Path(settings.LABELS_PATH)
    return {
        "model_exists": model_path.exists(),
        "labels_exists": labels_path.exists(),
        "model_path": str(model_path),
    }


def predict(image_bytes: bytes) -> dict:
    if settings.USE_MOCK:
        raise RuntimeError(
            "USE_MOCK está ativo. Defina USE_MOCK=false após treinar o modelo."
        )
    return _real_predict(image_bytes)


def _real_predict(image_bytes: bytes) -> dict:
    global _model  # noqa: PLW0603
    if _model is None:
        _load_model()

    labels = _load_labels()
    image_size = labels.get("image_size", settings.IMAGE_SIZE)
    batch = preprocess_bytes(image_bytes, image_size)

    predictions = _model.predict(batch, verbose=0)
    class_idx = int(np.argmax(predictions[0]))
    confidence = float(predictions[0][class_idx])

    classes = labels["classes"]
    if class_idx >= len(classes):
        raise ValueError(f"Índice {class_idx} fora do labels.json ({len(classes)} classes).")

    entry = classes[class_idx]
    return {
        "product_name": entry.get("display_name", entry["name"]),
        "product_code": entry["code"],
        "confidence": round(confidence, 4),
        "model_version": labels.get("model_version", "fruits360-cnn-v1"),
    }
