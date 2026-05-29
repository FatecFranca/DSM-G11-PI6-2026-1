import json
from pathlib import Path

from app.model.plu_map import display_name, plu_for_class


def build_labels(class_names: list[str]) -> dict:
    classes = []
    for index, name in enumerate(class_names):
        classes.append(
            {
                "index": index,
                "name": name,
                "display_name": display_name(name),
                "code": plu_for_class(name, index),
            }
        )
    return {
        "version": "fruits-360",
        "model_version": "fruits360-cnn-v1",
        "classes": classes,
    }


def save_labels(labels: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(labels, ensure_ascii=False, indent=2), encoding="utf-8")


def load_labels(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(
            f"Arquivo de rótulos não encontrado: {path}. "
            "Execute o treino: python -m app.model.train"
        )
    return json.loads(path.read_text(encoding="utf-8"))
