import argparse
import json
from pathlib import Path

import tensorflow as tf

from app.config import settings


def build_model(num_classes: int, image_size: int) -> tf.keras.Model:
    return tf.keras.Sequential(
        [
            tf.keras.layers.InputLayer(input_shape=(image_size, image_size, 3)),
            tf.keras.layers.Rescaling(1.0 / 255),
            tf.keras.layers.Conv2D(32, 3, activation="relu"),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.Conv2D(64, 3, activation="relu"),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.Conv2D(128, 3, activation="relu"),
            tf.keras.layers.MaxPooling2D(),
            tf.keras.layers.Flatten(),
            tf.keras.layers.Dense(256, activation="relu"),
            tf.keras.layers.Dropout(0.5),
            tf.keras.layers.Dense(num_classes, activation="softmax"),
        ]
    )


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
    model = build_model(num_classes=len(class_names), image_size=args.image_size)
    model.compile(
        optimizer="adam",
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.summary()

    model_path = Path(args.model_path)
    labels_path = Path(args.labels_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    labels_path.parent.mkdir(parents=True, exist_ok=True)

    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=3, restore_best_weights=True),
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(model_path),
            save_best_only=True,
            monitor="val_loss",
        ),
    ]

    model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=args.epochs,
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
