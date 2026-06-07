"""Continue o treino do modelo salvo fazendo fine-tuning das ultimas N camadas
do backbone MobileNetV2. Usa legacy.Adam para evitar bug do tensorflow-metal.

Uso:
    .venv-train/bin/python continue_finetune.py \\
        --model-path app/model/weights/fruits360_cnn.h5 \\
        --dataset-path ./data/fruits-360 \\
        --image-size 100 \\
        --batch-size 64 \\
        --epochs 5 \\
        --unfreeze 30
"""
import argparse
from pathlib import Path

import tensorflow as tf


def load_dataset(dataset_dir: Path, image_size: int, batch_size: int):
    train_ds = tf.keras.preprocessing.image_dataset_from_directory(
        dataset_dir / "Training",
        labels="inferred",
        image_size=(image_size, image_size),
        batch_size=batch_size,
        shuffle=True,
        seed=123,
    )
    val_ds = tf.keras.preprocessing.image_dataset_from_directory(
        dataset_dir / "Test",
        labels="inferred",
        image_size=(image_size, image_size),
        batch_size=batch_size,
        shuffle=False,
        seed=123,
    )
    return train_ds.prefetch(tf.data.AUTOTUNE), val_ds.prefetch(tf.data.AUTOTUNE)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-path", required=True)
    parser.add_argument("--dataset-path", required=True)
    parser.add_argument("--image-size", type=int, default=100)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--unfreeze", type=int, default=30, help="Descongelar as ultimas N camadas do backbone.")
    parser.add_argument("--learning-rate", type=float, default=1e-5)
    args = parser.parse_args()

    model_path = Path(args.model_path)
    print(f"Carregando modelo de {model_path}")
    model = tf.keras.models.load_model(model_path)
    model.summary()

    # Encontrar o backbone MobileNetV2 (sub-modelo dentro do model)
    backbone = None
    for layer in model.layers:
        if isinstance(layer, tf.keras.Model) and "mobilenetv2" in layer.name.lower():
            backbone = layer
            break
    if backbone is None:
        # fallback: maior submodelo
        sub_models = [l for l in model.layers if isinstance(l, tf.keras.Model)]
        if sub_models:
            backbone = max(sub_models, key=lambda m: m.count_params())
    if backbone is None:
        print("ERRO: nao consegui encontrar o backbone para descongelar.")
        return 1

    print(f"Backbone encontrado: {backbone.name} com {len(backbone.layers)} camadas")
    backbone.trainable = True
    for layer in backbone.layers[: -args.unfreeze]:
        layer.trainable = False
    trainable = sum(1 for l in backbone.layers if l.trainable)
    print(f"Descongeladas: {trainable}/{len(backbone.layers)} camadas do backbone")

    # legacy.Adam evita o crash do metal_plugin em fine-tune
    model.compile(
        optimizer=tf.keras.optimizers.legacy.Adam(learning_rate=args.learning_rate),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )

    print("Carregando dataset...")
    train_ds, val_ds = load_dataset(Path(args.dataset_path), args.image_size, args.batch_size)

    callbacks = [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_accuracy", mode="max", patience=3, restore_best_weights=True
        ),
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(model_path),
            save_best_only=True,
            monitor="val_accuracy",
            mode="max",
        ),
    ]

    print(f"==> Fine-tuning por ate {args.epochs} epochs (lr={args.learning_rate}, legacy.Adam)")
    model.fit(train_ds, validation_data=val_ds, epochs=args.epochs, callbacks=callbacks)

    print("Salvando modelo final em:", model_path)
    model.save(model_path)
    print("OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
