import argparse
import json
from pathlib import Path

import tensorflow as tf

from app.config import settings
from app.model.build_model import create_model, compile_for_fine_tune


def build_augmentation() -> tf.keras.Sequential:
    """Pipeline pesado de augmentation — essencial pra generalizar do Fruits-360
    (fotos de estúdio) para fotos reais de celular.
    """
    return tf.keras.Sequential(
        [
            tf.keras.layers.RandomFlip("horizontal_and_vertical"),
            tf.keras.layers.RandomRotation(0.25),
            tf.keras.layers.RandomZoom(0.2),
            tf.keras.layers.RandomTranslation(0.1, 0.1),
            tf.keras.layers.RandomBrightness(0.25),
            tf.keras.layers.RandomContrast(0.25),
        ],
        name="augmentation",
    )


def build_transfer_model(num_classes: int, image_size: int):
    """MobileNetV2 (pre-trained em ImageNet) + augmentation + classifier."""
    augmentation = build_augmentation()
    backbone_model, base = create_model(num_classes=num_classes, image_size=image_size)

    inputs = tf.keras.Input(shape=(image_size, image_size, 3))
    x = augmentation(inputs)
    # MobileNetV2 espera valores em [-1, 1]. Rescaling é camada Keras nativa
    # (serializa entre versões; evita TFOpLambda do preprocess_input).
    x = tf.keras.layers.Rescaling(scale=1.0 / 127.5, offset=-1.0)(x)
    outputs = backbone_model(x)
    model = tf.keras.Model(inputs, outputs)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model, backbone_model, base


def load_dataset(
    dataset_dir: Path,
    image_size: int,
    batch_size: int,
    validation_split: float,
    seed: int,
):
    training_dir = dataset_dir / "Training"
    test_dir = dataset_dir / "Test"

    if training_dir.exists() and test_dir.exists():
        train_ds = tf.keras.preprocessing.image_dataset_from_directory(
            training_dir,
            labels="inferred",
            image_size=(image_size, image_size),
            batch_size=batch_size,
            shuffle=True,
            seed=seed,
        )
        val_ds = tf.keras.preprocessing.image_dataset_from_directory(
            test_dir,
            labels="inferred",
            image_size=(image_size, image_size),
            batch_size=batch_size,
            shuffle=False,
            seed=seed,
        )
        class_names = train_ds.class_names
    else:
        train_ds = tf.keras.preprocessing.image_dataset_from_directory(
            dataset_dir,
            labels="inferred",
            validation_split=validation_split,
            subset="training",
            seed=seed,
            image_size=(image_size, image_size),
            batch_size=batch_size,
        )
        val_ds = tf.keras.preprocessing.image_dataset_from_directory(
            dataset_dir,
            labels="inferred",
            validation_split=validation_split,
            subset="validation",
            seed=seed,
            image_size=(image_size, image_size),
            batch_size=batch_size,
        )
        class_names = train_ds.class_names

    return train_ds, val_ds, class_names


def prepare_dataset(dataset):
    return dataset.prefetch(buffer_size=tf.data.AUTOTUNE)


def save_labels(labels: list[str], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(labels, handle, ensure_ascii=False, indent=2)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train the Fruits-360 CNN model and save weights and labels."
    )
    parser.add_argument(
        "--dataset-path",
        "--data-dir",
        dest="dataset_path",
        default=settings.DATASET_PATH,
        help="Path to the Fruits-360 dataset root folder.",
    )
    parser.add_argument(
        "--model-path",
        "--model-out",
        dest="model_path",
        default=settings.MODEL_PATH,
        help="Path where the trained Keras model will be saved.",
    )
    parser.add_argument(
        "--labels-path",
        "--labels-out",
        dest="labels_path",
        default=settings.LABELS_PATH,
        help="Path where the class labels JSON file will be saved.",
    )
    parser.add_argument("--image-size", type=int, default=settings.IMAGE_SIZE)
    parser.add_argument("--batch-size", type=int, default=settings.BATCH_SIZE)
    parser.add_argument("--epochs", type=int, default=settings.EPOCHS)
    parser.add_argument("--validation-split", type=float, default=settings.VALIDATION_SPLIT)
    parser.add_argument("--seed", type=int, default=123)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    dataset_dir = Path(args.dataset_path)
    if not dataset_dir.exists():
        raise FileNotFoundError(
            f"Dataset path not found: {dataset_dir}. Download Fruits-360 and point --dataset-path to its root."
        )

    print(f"Loading dataset from: {dataset_dir}")
    train_ds, val_ds, class_names = load_dataset(
        dataset_dir,
        image_size=args.image_size,
        batch_size=args.batch_size,
        validation_split=args.validation_split,
        seed=args.seed,
    )
    train_ds = prepare_dataset(train_ds)
    val_ds = prepare_dataset(val_ds)

    print(f"Found {len(class_names)} classes.")
    model, backbone_model, base = build_transfer_model(
        num_classes=len(class_names), image_size=args.image_size
    )
    model.summary()

    model_path = Path(args.model_path)
    labels_path = Path(args.labels_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    labels_path.parent.mkdir(parents=True, exist_ok=True)

    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_accuracy",
            mode="max",
            patience=4,
            restore_best_weights=True,
        ),
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(model_path),
            save_best_only=True,
            monitor="val_accuracy",
            mode="max",
        ),
    ]

    print("==> Fase 1: treinando apenas o classifier (backbone congelado).")
    model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=args.epochs,
        callbacks=callbacks,
    )

    fine_tune_epochs = int(getattr(settings, "TRAIN_FINE_TUNE_EPOCHS", 0) or 0)
    if fine_tune_epochs > 0:
        print(f"==> Fase 2: fine-tuning das últimas 30 camadas por {fine_tune_epochs} epochs.")
        compile_for_fine_tune(backbone_model, base, learning_rate=1e-5)
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
            loss="sparse_categorical_crossentropy",
            metrics=["accuracy"],
        )
        model.fit(
            train_ds,
            validation_data=val_ds,
            epochs=fine_tune_epochs,
            callbacks=callbacks,
        )

    print("Saving trained model and label map...")
    model.save(model_path)
    save_labels(class_names, labels_path)

    print("Training complete.")
    print(f"Model saved to: {model_path}")
    print(f"Labels saved to: {labels_path}")
    print("Use USE_MOCK=false in ai-service/.env to enable the trained model.")


if __name__ == "__main__":
    main()
