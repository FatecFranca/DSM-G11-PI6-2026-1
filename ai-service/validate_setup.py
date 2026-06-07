#!/usr/bin/env python3
"""
Validação rápida de arquivos do modelo (sem carregar TensorFlow).
"""

import json
from pathlib import Path
import sys


def configure_utf8_output() -> None:
    """Keep Windows terminals from failing on accented text and symbols."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def main():
    configure_utf8_output()
    model_dir = Path("app/model")
    model_path = model_dir / "weights" / "fruits360_cnn.h5"
    labels_path = model_dir / "labels.json"
    
    print("=" * 70)
    print("VALIDAÇÃO RÁPIDA DO MODELO")
    print("=" * 70)
    
    # Verificar modelo
    if model_path.exists():
        size_mb = model_path.stat().st_size / (1024 * 1024)
        print(f"✓ Modelo encontrado: {model_path}")
        print(f"  Tamanho: {size_mb:.2f} MB")
    else:
        print(f"✗ Modelo NÃO encontrado: {model_path}")
        return False
    
    # Verificar labels
    if labels_path.exists():
        with labels_path.open("r", encoding="utf-8-sig") as f:
            labels = json.load(f)
        print(f"✓ Labels encontradas: {labels_path}")
        print(f"  Total de classes: {len(labels)}")
        print(f"  Primeiras 5: {labels[:5]}")
        print(f"  Últimas 5: {labels[-5:]}")
    else:
        print(f"✗ Labels NÃO encontradas: {labels_path}")
        return False
    
    # Verificar .env
    env_path = Path(".env")
    if env_path.exists():
        with env_path.open("r") as f:
            env_content = f.read()
        print(f"\n.env configurado:")
        for line in env_content.strip().split("\n"):
            if line and not line.startswith("#"):
                print(f"  {line}")
        if "USE_MOCK=false" in env_content:
            print("  ✓ USE_MOCK = false (modelo real habilitado)")
        else:
            print("  ✗ USE_MOCK não está definido como false")
    
    print("\n" + "=" * 70)
    print("✓ Todos os arquivos necessários foram encontrados!")
    print("=" * 70)
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
