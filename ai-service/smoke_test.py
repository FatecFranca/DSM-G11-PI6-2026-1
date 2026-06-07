#!/usr/bin/env python3
"""Smoke test do modelo atual: roda /predict em todas imagens de um diretório
e gera um relatório do que ele acerta — útil pra escolher imagens da demo.

Uso:
    python smoke_test.py ./demo_images
    python smoke_test.py ./demo_images --threshold 0.85

Estrutura esperada:
    demo_images/
        banana/   # nome da pasta = ground truth (família PT-BR esperada)
            foto1.jpg
            foto2.jpg
        maca/
            foto1.jpg
        ...
"""
import argparse
import json
import sys
import unicodedata
from pathlib import Path

import requests


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.lower().replace("_", " ").strip()


VALID_EXT = {".jpg", ".jpeg", ".png", ".webp"}
MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("images_dir", help="Diretório com subpastas por família esperada.")
    parser.add_argument("--url", default="http://localhost:8001/predict")
    parser.add_argument("--threshold", type=float, default=0.85)
    parser.add_argument("--report", default="smoke_report.json")
    args = parser.parse_args()

    images_dir = Path(args.images_dir)
    if not images_dir.is_dir():
        print(f"ERRO: {images_dir} não é um diretório.", file=sys.stderr)
        return 1

    results = []
    counters = {"total": 0, "ok": 0, "wrong": 0, "low_confidence": 0}

    for class_dir in sorted(p for p in images_dir.iterdir() if p.is_dir()):
        expected = class_dir.name.lower()
        for img in sorted(class_dir.iterdir()):
            if img.suffix.lower() not in VALID_EXT:
                continue
            counters["total"] += 1
            with img.open("rb") as fh:
                try:
                    r = requests.post(
                        args.url,
                        files={"file": (img.name, fh, MIME[img.suffix.lower()])},
                        timeout=60,
                    )
                    r.raise_for_status()
                    data = r.json()
                except Exception as exc:
                    print(f"[ERRO] {img}: {exc}")
                    continue

            predicted_raw = data.get("product_name") or ""
            predicted = _norm(predicted_raw)
            expected_n = _norm(expected)
            conf = float(data.get("confidence") or 0)
            status = "ok"
            if conf < args.threshold:
                status = "low_confidence"
                counters["low_confidence"] += 1
            elif (
                expected_n not in predicted
                and predicted not in expected_n
                and not any(tok in predicted for tok in expected_n.split())
            ):
                status = "wrong"
                counters["wrong"] += 1
            else:
                counters["ok"] += 1

            emoji = {"ok": "✅", "wrong": "❌", "low_confidence": "⚠️"}[status]
            print(
                f"{emoji} {img.relative_to(images_dir)} "
                f"esperado={expected!r} → predito={data.get('product_name')!r} "
                f"conf={conf:.2%}"
            )
            results.append(
                {
                    "image": str(img.relative_to(images_dir)),
                    "expected": expected,
                    "predicted": data.get("product_name"),
                    "confidence": conf,
                    "top_predictions": data.get("top_predictions"),
                    "status": status,
                }
            )

    print()
    print("===== RESUMO =====")
    print(f"Total:           {counters['total']}")
    print(f"✅ Acertos:      {counters['ok']}")
    print(f"❌ Errados:      {counters['wrong']}")
    print(f"⚠️  Baixa conf.:  {counters['low_confidence']}")
    if counters["total"]:
        print(f"Acurácia (>= threshold): {counters['ok'] / counters['total']:.1%}")

    Path(args.report).write_text(
        json.dumps({"summary": counters, "results": results}, indent=2, ensure_ascii=False)
    )
    print(f"\nRelatório salvo em: {args.report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
