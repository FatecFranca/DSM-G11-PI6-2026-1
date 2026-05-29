"""
Treina a CNN no dataset Fruits-360.

Uso (na pasta ai-service, com venv ativo):
    python -m app.model.train
    python -m app.model.train --data-dir data/fruits-360 --epochs 20

Requisitos:
    pip install -r requirements-train.txt
    Dataset em ai-service/data/ (ver data/README.md)
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import tensorflow as tf

from app.config import settings
from app.model.build_model import compile_for_fine_tune, create_model
from app.model.dataset_paths import find_test_dir, find_training_dir
from app.model.labels_io import build_labels, save_labels


def _save_confusion_report(model, val_ds, class_names: list[str], out_dir: Path) -> None:
    """Gera relatório de classificação (suporte à disciplina de mineração de dados)."""
    try:
        from sklearn.metrics import classification_report, confusion_matrix
    except ImportError:
        print("scikit-learn não instalado — pulando matriz de confusão.")
        return

    y_true: list[int] = []
    y_pred: list[int] = []
    for batch_x, batch_y in val_ds:
        preds = model.predict(batch_x, verbose=0)
        y_pred.extend(int(i) for i in preds.argmax(axis=1))
        y_true.extend(int(i) for i in batch_y.numpy())

    report = classification_report(y_true, y_pred, target_names=class_names, output_dict=True)
    matrix = confusion_matrix(y_true, y_pred).tolist()

    out_path = out_dir / "classification_report.json"
    out_path.write_text(
        json.dumps({"classification_report": report, "confusion_matrix": matrix}, indent=2),
        encoding="utf-8",
    )
    print(f"Relatório salvo em {out_path}")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Treina a CNN HortiVision (Fruits-360)")
    parser.add_argument(
        "--data-dir",
        default=settings.DATASET_DIR,
        help="Pasta raiz do dataset (contém Training/ ou será detectada)",
    )
    parser.add_argument("--epochs", type=int, default=settings.TRAIN_EPOCHS)
    parser.add_argument("--batch-size", type=int, default=settings.TRAIN_BATCH_SIZE)
    parser.add_argument(
        "--fine-tune-epochs",
        type=int,
        default=settings.TRAIN_FINE_TUNE_EPOCHS,
        help="Épocas extras com camadas do MobileNetV2 descongeladas",
    )
    parser.add_argument("--image-size", type=int, default=settings.IMAGE_SIZE)
    parser.add_argument("--model-out", default=settings.MODEL_PATH)
    parser.add_argument("--labels-out", default=settings.LABELS_PATH)
    parser.add_argument(
        "--subset-classes",
        type=int,
        default=0,
        help="Usar só N classes (0 = todas). Útil para teste rápido.",
    )
    parser.add_argument(
        "--max-per-class",
        type=int,
        default=0,
        help="Limitar imagens por classe (0 = sem limite).",
    )
    return parser.parse_args()


def _maybe_subset_dataset(train_dir: Path, subset_classes: int, max_per_class: int) -> Path:
    if subset_classes <= 0 and max_per_class <= 0:
        return train_dir

    tmp = train_dir.parent / "_train_subset_tmp"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)

    class_dirs = sorted(d for d in train_dir.iterdir() if d.is_dir())
    if subset_classes > 0:
        class_dirs = class_dirs[:subset_classes]

    for class_dir in class_dirs:
        dest = tmp / class_dir.name
        dest.mkdir()
        images = sorted(class_dir.glob("*.jpg")) + sorted(class_dir.glob("*.png"))
        if max_per_class > 0:
            images = images[:max_per_class]
        for img in images:
            shutil.copy2(img, dest / img.name)

    return tmp


def _make_datasets(
    train_dir: Path,
    test_dir: Path | None,
    image_size: int,
    batch_size: int,
    seed: int,
):
    train_kwargs = dict(
        directory=str(train_dir),
        image_size=(image_size, image_size),
        batch_size=batch_size,
        label_mode="int",
        seed=seed,
    )

    if test_dir:
        train_ds = tf.keras.utils.image_dataset_from_directory(
            **train_kwargs,
            validation_split=None,
            shuffle=True,
        )
        val_ds = tf.keras.utils.image_dataset_from_directory(
            directory=str(test_dir),
            image_size=(image_size, image_size),
            batch_size=batch_size,
            label_mode="int",
            shuffle=False,
            class_names=train_ds.class_names,
        )
    else:
        train_ds = tf.keras.utils.image_dataset_from_directory(
            **train_kwargs,
            validation_split=0.15,
            subset="training",
        )
        val_ds = tf.keras.utils.image_dataset_from_directory(
            **train_kwargs,
            validation_split=0.15,
            subset="validation",
        )

    autotune = tf.data.AUTOTUNE
    train_ds = train_ds.cache().prefetch(autotune)
    val_ds = val_ds.cache().prefetch(autotune)
    return train_ds, val_ds, train_ds.class_names


def train() -> None:
    args = _parse_args()
    data_root = Path(args.data_dir)
    train_dir = find_training_dir(data_root)
    test_dir = find_test_dir(data_root)

    print(f"Treino: {train_dir}")
    if test_dir:
        print(f"Validação: {test_dir}")
    else:
        print("Validação: 15% do treino (pasta Test não encontrada)")

    effective_train = _maybe_subset_dataset(train_dir, args.subset_classes, args.max_per_class)
    if effective_train != train_dir:
        print(f"Subset temporário: {effective_train}")

    train_ds, val_ds, class_names = _make_datasets(
        effective_train,
        test_dir,
        args.image_size,
        args.batch_size,
        seed=42,
    )

    num_classes = len(class_names)
    print(f"Classes: {num_classes}")

    labels = build_labels(class_names)
    labels["image_size"] = args.image_size
    labels_path = Path(args.labels_out)
    save_labels(labels, labels_path)
    print(f"Rótulos salvos em {labels_path}")

    model, base = create_model(num_classes, args.image_size)

    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_accuracy",
            patience=4,
            restore_best_weights=True,
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=2,
            min_lr=1e-6,
        ),
    ]

    print("\n--- Fase 1: treino com base congelada ---")
    history1 = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=args.epochs,
        callbacks=callbacks,
    )

    val_accuracies = list(history1.history.get("val_accuracy", [0]))

    if args.fine_tune_epochs > 0:
        print("\n--- Fase 2: fine-tuning ---")
        compile_for_fine_tune(model, base, learning_rate=1e-4)
        history2 = model.fit(
            train_ds,
            validation_data=val_ds,
            epochs=args.fine_tune_epochs,
            callbacks=callbacks,
        )
        val_accuracies.extend(history2.history.get("val_accuracy", []))

    model_out = Path(args.model_out)
    model_out.parent.mkdir(parents=True, exist_ok=True)
    model.save(model_out)
    print(f"\nModelo salvo em {model_out}")

    metrics_path = model_out.parent / "train_metrics.json"
    val_acc = float(max(val_accuracies)) if val_accuracies else 0.0
    metrics_path.write_text(
        json.dumps(
            {
                "num_classes": num_classes,
                "val_accuracy": val_acc,
                "epochs": args.epochs,
                "fine_tune_epochs": args.fine_tune_epochs,
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Métricas: val_accuracy={val_acc:.4f}")

    _save_confusion_report(model, val_ds, class_names, model_out.parent)

    if effective_train != train_dir and effective_train.name == "_train_subset_tmp":
        shutil.rmtree(effective_train, ignore_errors=True)

    print("\nPróximo passo: em ai-service/.env defina USE_MOCK=false e reinicie o Docker.")


if __name__ == "__main__":
    train()
