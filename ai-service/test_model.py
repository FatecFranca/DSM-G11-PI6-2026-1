#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste completo do modelo Fruits-360 CNN.

Carrega o modelo, as labels e executa uma previsão em uma imagem.
Exibe: classe prevista, confiança e top 5 previsões.

Uso:
    python test_model.py [--image-path PATH] [--top-n 5]

Exemplos:
    python test_model.py
    python test_model.py --image-path ./data/fruits-360-extract/fruits-360/Test/Apple\ Red\ 1/0_100.jpg
    python test_model.py --top-n 10
"""

import argparse
import json
import sys
import os
from pathlib import Path

def configure_utf8_output() -> None:
    """Keep Windows terminals from failing on accented text and symbols."""
    os.environ["PYTHONIOENCODING"] = "utf-8"
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


configure_utf8_output()

import numpy as np
import tensorflow as tf
from PIL import Image

from app.config import settings


def load_model(model_path: Path) -> tf.keras.Model:
    """Carregar modelo TensorFlow."""
    print(f"[*] Carregando modelo de: {model_path}")
    if not model_path.exists():
        raise FileNotFoundError(f"Modelo não encontrado em: {model_path}")
    model = tf.keras.models.load_model(str(model_path))
    print("[+] Modelo carregado com sucesso")
    return model


def load_labels(labels_path: Path) -> list[str]:
    """Carregar labels do JSON."""
    print(f"[*] Carregando labels de: {labels_path}")
    if not labels_path.exists():
        raise FileNotFoundError(f"Labels não encontradas em: {labels_path}")
    with labels_path.open("r", encoding="utf-8-sig") as f:
        labels = json.load(f)
    print(f"[+] {len(labels)} classes carregadas")
    return labels


def validate_model_labels(model: tf.keras.Model, labels: list[str]) -> None:
    """Ensure the model output layer matches labels.json."""
    output_shape = model.output_shape
    num_outputs = int(output_shape[-1]) if output_shape and output_shape[-1] else None
    if num_outputs != len(labels):
        raise ValueError(
            "Modelo e labels incompatíveis: "
            f"o modelo retorna {num_outputs} classes, mas labels.json tem {len(labels)}. "
            "Regere labels.json a partir do mesmo dataset usado no treinamento ou treine novamente."
        )


def label_name(labels: list[str], index: int) -> str:
    if 0 <= index < len(labels):
        return labels[index]
    return f"class_{index}"


def find_test_image() -> Path:
    """Encontrar uma imagem de teste no dataset."""
    test_dir = Path(settings.DATASET_PATH) / "Test"
    if test_dir.exists():
        for class_dir in sorted(test_dir.iterdir()):
            if class_dir.is_dir():
                for img_file in class_dir.glob("*.jpg"):
                    return img_file
    
    # Fallback: procurar no diretório fruits-360-extract
    fallback_dir = Path("./data/fruits-360-extract/fruits-360/Test")
    if fallback_dir.exists():
        for class_dir in sorted(fallback_dir.iterdir()):
            if class_dir.is_dir():
                for img_file in class_dir.glob("*.jpg"):
                    return img_file
    
    raise FileNotFoundError("Nenhuma imagem de teste encontrada no dataset")


def predict_image(
    model: tf.keras.Model,
    image_path: Path,
    labels: list[str],
    image_size: int = 100,
    top_n: int = 5,
) -> dict:
    """Executar previsão em uma imagem."""
    print(f"\n[*] Carregando imagem de: {image_path}")
    if not image_path.exists():
        raise FileNotFoundError(f"Imagem não encontrada em: {image_path}")

    # Carregar e processar imagem
    img = Image.open(image_path).convert("RGB")
    print(f"   Tamanho original: {img.size}")

    img = img.resize((image_size, image_size))
    arr = np.array(img, dtype="float32")
    arr = np.expand_dims(arr, axis=0)  # (1, 100, 100, 3)

    # Fazer previsão
    print("🤖 Executando previsão...")
    predictions = model.predict(arr, verbose=0)
    
    # Top-N previsões
    top_indices = np.argsort(predictions[0])[::-1][:top_n]
    top_predictions = [
        {
            "index": int(idx),
            "class": label_name(labels, int(idx)),
            "confidence": float(predictions[0][idx]),
        }
        for idx in top_indices
    ]

    best_idx = int(np.argmax(predictions[0]))
    confidence = float(predictions[0][best_idx])

    return {
        "image_path": str(image_path),
        "predicted_class": label_name(labels, best_idx),
        "predicted_index": best_idx,
        "confidence": confidence,
        "top_predictions": top_predictions,
    }


def print_results(result: dict, top_n: int = 5) -> None:
    """Exibir resultados formatados."""
    print("\n" + "=" * 70)
    print("RESULTADO DA PREVISÃO")
    print("=" * 70)
    print(f"Imagem:              {Path(result['image_path']).name}")
    print(f"Classe Predita:      {result['predicted_class']}")
    print(f"Confiança:           {result['confidence']:.2%}")
    print(f"Índice da classe:    {result['predicted_index']}")
    
    print(f"\nTop {top_n} Previsões:")
    print("-" * 70)
    for i, pred in enumerate(result["top_predictions"], 1):
        print(
            f"  {i:2d}. {pred['class']:40s} {pred['confidence']:6.2%} "
            f"(idx={pred['index']})"
        )
    print("=" * 70)


def main() -> None:
    """Função principal."""
    parser = argparse.ArgumentParser(
        description="Teste do modelo Fruits-360 CNN",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  python test_model.py
  python test_model.py --image-path ./data/fruits-360-extract/fruits-360/Test/Apple\\ Red\\ 1/0_100.jpg
  python test_model.py --top-n 10
        """,
    )
    parser.add_argument(
        "--image-path",
        type=Path,
        default=None,
        help="Caminho para a imagem de teste. Se não informado, usa uma do dataset.",
    )
    parser.add_argument(
        "--model-path",
        type=Path,
        default=settings.MODEL_PATH,
        help="Caminho do modelo (padrão: settings.MODEL_PATH)",
    )
    parser.add_argument(
        "--labels-path",
        type=Path,
        default=settings.LABELS_PATH,
        help="Caminho do arquivo de labels (padrão: settings.LABELS_PATH)",
    )
    parser.add_argument(
        "--top-n",
        type=int,
        default=5,
        help="Número de top previsões para exibir (padrão: 5)",
    )
    parser.add_argument(
        "--image-size",
        type=int,
        default=settings.IMAGE_SIZE,
        help="Tamanho das imagens (padrão: 100)",
    )

    args = parser.parse_args()

    try:
        # Carregar modelo e labels
        print("📊 TESTE DO MODELO FRUITS-360 CNN\n")
        print(f"Configurações:")
        print(f"  MODEL_PATH:      {args.model_path}")
        print(f"  LABELS_PATH:     {args.labels_path}")
        print(f"  IMAGE_SIZE:      {args.image_size}")
        print(f"  USE_MOCK:        {settings.USE_MOCK}")
        print()

        model = load_model(args.model_path)
        labels = load_labels(args.labels_path)
        validate_model_labels(model, labels)

        # Encontrar imagem de teste
        if args.image_path is None:
            print("🔍 Procurando imagem de teste no dataset...")
            image_path = find_test_image()
            print(f"✓ Imagem de teste encontrada: {image_path}")
        else:
            image_path = args.image_path

        # Fazer previsão
        result = predict_image(
            model,
            image_path,
            labels,
            image_size=args.image_size,
            top_n=args.top_n,
        )

        # Exibir resultados
        print_results(result, top_n=args.top_n)

        sys.exit(0)

    except Exception as e:
        print(f"\n❌ Erro: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
