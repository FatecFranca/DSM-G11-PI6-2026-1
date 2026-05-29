"""Mapeia nomes de classe do Fruits-360 para códigos PLU."""

import csv
from pathlib import Path

PLU_CSV = Path(__file__).parent / "plu_overrides.csv"

PLU_HINTS: list[tuple[str, str]] = [
    ("strawberry", "3176"),
    ("banana", "4011"),
    ("apple", "4129"),
    ("orange", "4012"),
    ("lemon", "4053"),
    ("grape", "4022"),
    ("pineapple", "4430"),
    ("watermelon", "3421"),
    ("mango", "3114"),
    ("carrot", "4562"),
    ("tomato", "3664"),
    ("avocado", "4046"),
    ("pear", "4416"),
    ("peach", "4037"),
    ("cucumber", "4062"),
    ("potato", "4083"),
    ("onion", "4093"),
    ("bell pepper", "4688"),
    ("pepper", "4688"),
    ("kiwi", "3278"),
    ("blueberry", "3079"),
    ("raspberry", "3068"),
    ("cherry", "4259"),
    ("plum", "4036"),
    ("cabbage", "4554"),
    ("broccoli", "4547"),
    ("lettuce", "4632"),
    ("corn", "4078"),
    ("eggplant", "4598"),
    ("zucchini", "4785"),
]

_csv_cache: dict[str, str] | None = None


def _load_csv_overrides() -> dict[str, str]:
    global _csv_cache  # noqa: PLW0603
    if _csv_cache is not None:
        return _csv_cache

    overrides: dict[str, str] = {}
    if PLU_CSV.exists():
        with PLU_CSV.open(encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                key = row.get("class_keyword", "").strip().lower()
                code = row.get("plu_code", "").strip()
                if key and code:
                    overrides[key] = code
    _csv_cache = overrides
    return overrides


def plu_for_class(class_name: str, index: int) -> str:
    lowered = class_name.lower().replace("_", " ")

    for keyword, code in _load_csv_overrides().items():
        if keyword in lowered:
            return code

    for hint, code in PLU_HINTS:
        if hint in lowered:
            return code

    return f"{4300 + index:04d}"


def display_name(class_name: str) -> str:
    return class_name.replace("_", " ").strip()
