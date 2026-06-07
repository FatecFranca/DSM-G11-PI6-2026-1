"""Evaluate a trained Fruits-360 model and save metrics.

Produces:
- metrics.json (accuracy, precision, recall, f1)
- confusion_matrix.csv
- confusion_matrix.png
- classification_report.json

Usage:
  python -m app.model.evaluate --dataset-path PATH --model-path PATH --labels-path PATH --output-dir ./eval
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import tensorflow as tf
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

from app.config import settings


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate trained Fruits-360 model")
    parser.add_argument("--dataset-path", default=settings.DATASET_PATH)
    parser.add_argument("--model-path", default=settings.MODEL_PATH)
    parser.add_argument("--labels-path", default=settings.LABELS_PATH)
    parser.add_argument("--image-size", type=int, default=settings.IMAGE_SIZE)
    parser.add_argument("--batch-size", type=int, default=settings.BATCH_SIZE)
    parser.add_argument("--output-dir", default="./eval")
    return parser.parse_args()


def load_labels(labels_path: Path) -> list[str]:
    with labels_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def build_dataset(dataset_dir: Path, image_size: int, batch_size: int):
    # If dataset has Test folder, use it; otherwise use validation split from directory
    test_dir = dataset_dir / "Test"
    if test_dir.exists():
        ds = tf.keras.preprocessing.image_dataset_from_directory(
            test_dir,
            labels="inferred",
            image_size=(image_size, image_size),
            batch_size=batch_size,
            shuffle=False,
        )
        class_names = ds.class_names
        return ds, class_names

    # Fallback: load a validation subset from the root (assumes dataset is structured)
    ds = tf.keras.preprocessing.image_dataset_from_directory(
        dataset_dir,
        labels="inferred",
        validation_split=0.2,
        subset="validation",
        seed=123,
        image_size=(image_size, image_size),
        batch_size=batch_size,
    )
    class_names = ds.class_names
    return ds, class_names


def predict_on_dataset(model: tf.keras.Model, ds):
    y_true = []
    y_pred = []
    for batch, labels in ds:
        preds = model.predict(batch)
        preds_idx = np.argmax(preds, axis=1).tolist()
        y_pred.extend(preds_idx)
        y_true.extend(labels.numpy().tolist())
    return y_true, y_pred


def save_confusion_matrix(cm, labels, path: Path):
    df = pd.DataFrame(cm, index=labels, columns=labels)
    df.to_csv(path / "confusion_matrix.csv")

    plt.figure(figsize=(12, 10))
    sns.heatmap(df, annot=False, fmt="d", cmap="Blues")
    plt.title("Confusion Matrix")
    plt.ylabel("True")
    plt.xlabel("Predicted")
    plt.tight_layout()
    plt.savefig(path / "confusion_matrix.png")
    plt.close()


def main():
    args = parse_args()
    dataset_dir = Path(args.dataset_path)
    model_path = Path(args.model_path)
    labels_path = Path(args.labels_path)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if not dataset_dir.exists():
        raise FileNotFoundError(f"Dataset not found: {dataset_dir}")
    if not model_path.exists():
        raise FileNotFoundError(f"Model not found: {model_path}")
    if not labels_path.exists():
        raise FileNotFoundError(f"Labels not found: {labels_path}")

    print("Loading model and labels...")
    model = tf.keras.models.load_model(str(model_path))
    labels = load_labels(labels_path)

    print("Preparing dataset...")
    ds, class_names = build_dataset(dataset_dir, args.image_size, args.batch_size)

    print("Running predictions...")
    y_true, y_pred = predict_on_dataset(model, ds)

    print("Computing metrics...")
    acc = accuracy_score(y_true, y_pred)
    report = classification_report(y_true, y_pred, target_names=class_names, output_dict=True)
    cm = confusion_matrix(y_true, y_pred)

    metrics = {"accuracy": float(acc)}
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2))
    (out_dir / "classification_report.json").write_text(json.dumps(report, indent=2))

    print(f"Saving confusion matrix to {out_dir}")
    save_confusion_matrix(cm, class_names, out_dir)

    print("Evaluation complete.")
    print(f"Metrics saved to: {out_dir}/metrics.json")


if __name__ == "__main__":
    main()
