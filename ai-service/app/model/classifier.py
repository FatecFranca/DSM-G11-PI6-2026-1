"""
Classificador CNN treinado no Fruits-360.

Treino:
    python -m app.model.train --dataset-path ./data/fruits-360
"""

import json
import random
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

from app.config import settings
from app.model.plu_map import display_name, family_name, plu_for_class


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


def _letterbox(img: Image.Image, size: int, fill=(255, 255, 255)) -> Image.Image:
    """Resize preservando aspect ratio e preenchendo com branco até (size,size).

    Fruits-360 foi treinado com fundo branco; esticar fotos retangulares
    distorce o formato (banana → milho). Letterbox preserva a forma real.
    """
    w, h = img.size
    scale = size / max(w, h)
    new_w, new_h = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    resized = img.resize((new_w, new_h), Image.BILINEAR)
    canvas = Image.new("RGB", (size, size), fill)
    canvas.paste(resized, ((size - new_w) // 2, (size - new_h) // 2))
    return canvas


def _aggregate_by_family(probs: np.ndarray) -> list[tuple[str, float, int]]:
    """Soma probabilidades por família PT-BR.

    Retorna lista ordenada [(family, prob_total, idx_da_melhor_classe_dentro), ...].
    """
    assert _class_labels is not None
    fam_prob: dict[str, float] = defaultdict(float)
    fam_best_idx: dict[str, int] = {}
    for idx, p in enumerate(probs):
        fam = family_name(_class_labels[idx])
        fam_prob[fam] += float(p)
        if fam not in fam_best_idx or probs[fam_best_idx[fam]] < p:
            fam_best_idx[fam] = idx
    ranked = sorted(
        ((fam, prob, fam_best_idx[fam]) for fam, prob in fam_prob.items()),
        key=lambda x: x[1],
        reverse=True,
    )
    return ranked


def _real_predict(image_bytes: bytes) -> dict:
    import io  # noqa: PLC0415

    global _model  # noqa: PLW0603
    if _model is None:
        _load_model()

    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = _letterbox(img, settings.IMAGE_SIZE)
    arr = np.array(img, dtype="float32")

    # Test-time augmentation: média das probabilidades em variantes
    # (original, flip horizontal, flip vertical). Reduz chutes espúrios
    # quando o modelo não tem invariância natural àquela orientação.
    variants = np.stack(
        [
            arr,
            arr[:, ::-1, :],
            arr[::-1, :, :],
        ],
        axis=0,
    )
    probs = _model.predict(variants, verbose=0).mean(axis=0)
    raw_idx = int(np.argmax(probs))
    raw_class = (
        _class_labels[raw_idx]
        if _class_labels is not None and raw_idx < len(_class_labels)
        else f"class_{raw_idx}"
    )

    ranked = _aggregate_by_family(probs)
    top_family, top_prob, top_best_idx = ranked[0]
    threshold = float(settings.CONFIDENCE_THRESHOLD)
    low_confidence = top_prob < threshold

    if low_confidence:
        product_name = "Não identificado"
        product_code = "0000"
    else:
        product_name = top_family
        product_code = plu_for_class(_class_labels[top_best_idx], top_best_idx)

    top_k = max(1, int(settings.TOP_K))
    top_predictions = [
        {
            "family": fam,
            "confidence": round(float(prob), 4),
            "plu": plu_for_class(_class_labels[best_idx], best_idx),
            "raw_class": display_name(_class_labels[best_idx]),
        }
        for fam, prob, best_idx in ranked[:top_k]
    ]

    return {
        "product_name": product_name,
        "product_code": product_code,
        "confidence": round(float(top_prob), 4),
        "model_version": "fruits360-cnn-v2",
        "raw_class": display_name(raw_class),
        "low_confidence": low_confidence,
        "threshold": threshold,
        "top_predictions": top_predictions,
    }
