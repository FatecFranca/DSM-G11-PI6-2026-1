"""Pré-processamento compartilhado entre treino e inferência."""

import io

import numpy as np
from PIL import Image


def load_rgb_image(image_bytes: bytes) -> Image.Image:
    return Image.open(io.BytesIO(image_bytes)).convert("RGB")


def resize_image(img: Image.Image, image_size: int) -> Image.Image:
    return img.resize((image_size, image_size), Image.Resampling.BILINEAR)


def image_to_batch(img: Image.Image) -> np.ndarray:
    arr = np.array(img, dtype="float32") / 255.0
    return np.expand_dims(arr, axis=0)


def preprocess_bytes(image_bytes: bytes, image_size: int) -> np.ndarray:
    img = load_rgb_image(image_bytes)
    img = resize_image(img, image_size)
    return image_to_batch(img)
