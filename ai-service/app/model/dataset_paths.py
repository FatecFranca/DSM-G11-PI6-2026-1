"""Localiza as pastas Training/Test do Fruits-360 em caminhos comuns."""

from pathlib import Path


def find_training_dir(base: Path) -> Path:
    """Retorna a pasta com subpastas por classe (imagens de treino)."""
    base = base.expanduser().resolve()
    candidates = [
        base,
        base / "Training",
        base / "fruits-360" / "Training",
        base / "fruits-360_dataset" / "fruits-360" / "Training",
    ]
    for path in candidates:
        if _is_class_folder_tree(path):
            return path
    raise FileNotFoundError(
        f"Não encontrei a pasta Training do Fruits-360 em '{base}'.\n"
        "Estrutura esperada: .../Training/<classe>/*.jpg\n"
        "Baixe em https://www.kaggle.com/datasets/moltean/fruits e extraia em ai-service/data/"
    )


def find_test_dir(base: Path) -> Path | None:
    """Retorna a pasta de teste, se existir."""
    base = base.expanduser().resolve()
    candidates = [
        base / "Test",
        base / "fruits-360" / "Test",
        base / "fruits-360_dataset" / "fruits-360" / "Test",
    ]
    for path in candidates:
        if _is_class_folder_tree(path):
            return path
    return None


def _is_class_folder_tree(path: Path) -> bool:
    if not path.is_dir():
        return False
    class_dirs = [d for d in path.iterdir() if d.is_dir()]
    if len(class_dirs) < 2:
        return False
    sample = class_dirs[0]
    return any(sample.glob("*.jpg")) or any(sample.glob("*.png"))
