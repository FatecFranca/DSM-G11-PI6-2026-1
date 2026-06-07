"""Mapeia nomes de classe do Fruits-360 para códigos PLU e famílias PT-BR."""

import csv
import re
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
        if re.search(r"\b" + re.escape(keyword) + r"\b", lowered):
            return code

    for hint, code in PLU_HINTS:
        if re.search(r"\b" + re.escape(hint) + r"\b", lowered):
            return code

    return f"{4300 + index:04d}"


def display_name(class_name: str) -> str:
    return class_name.replace("_", " ").strip()


# Mapa de famílias PT-BR. A ordem importa: padrões mais específicos primeiro.
FAMILY_PTBR: list[tuple[str, str]] = [
    ("bell pepper", "Pimentão"),
    ("passion fruit", "Maracujá"),
    ("dragon fruit", "Pitaia"),
    ("sugar apple", "Fruta-do-conde"),
    ("custard apple", "Fruta-do-conde"),
    ("strawberry", "Morango"),
    ("banana", "Banana"),
    ("apple", "Maçã"),
    ("orange", "Laranja"),
    ("lemon", "Limão"),
    ("lime", "Lima"),
    ("grape", "Uva"),
    ("grapefruit", "Toranja"),
    ("pineapple", "Abacaxi"),
    ("watermelon", "Melancia"),
    ("melon", "Melão"),
    ("cantaloupe", "Melão Cantaloupe"),
    ("mango", "Manga"),
    ("mangostan", "Mangostão"),
    ("carrot", "Cenoura"),
    ("tomato", "Tomate"),
    ("avocado", "Abacate"),
    ("pear", "Pera"),
    ("peach", "Pêssego"),
    ("cucumber", "Pepino"),
    ("potato", "Batata"),
    ("onion", "Cebola"),
    ("pepper", "Pimentão"),
    ("chili", "Pimenta"),
    ("kiwi", "Kiwi"),
    ("blueberry", "Mirtilo"),
    ("raspberry", "Framboesa"),
    ("blackberry", "Amora"),
    ("cranberry", "Cranberry"),
    ("redcurrant", "Groselha"),
    ("cherry", "Cereja"),
    ("plum", "Ameixa"),
    ("cabbage", "Repolho"),
    ("broccoli", "Brócolis"),
    ("lettuce", "Alface"),
    ("corn", "Milho"),
    ("eggplant", "Berinjela"),
    ("zucchini", "Abobrinha"),
    ("quince", "Marmelo"),
    ("pomegranate", "Romã"),
    ("papaya", "Mamão"),
    ("coconut", "Coco"),
    ("fig", "Figo"),
    ("guava", "Goiaba"),
    ("almond", "Amêndoa"),
    ("walnut", "Noz"),
    ("hazelnut", "Avelã"),
    ("pecan", "Noz pecã"),
    ("pistachio", "Pistache"),
    ("chestnut", "Castanha"),
    ("nut", "Nozes"),
    ("apricot", "Damasco"),
    ("nectarine", "Nectarina"),
    ("ginger", "Gengibre"),
    ("garlic", "Alho"),
    ("beetroot", "Beterraba"),
    ("cauliflower", "Couve-flor"),
    ("pumpkin", "Abóbora"),
    ("dates", "Tâmara"),
    ("physalis", "Physalis"),
    ("kaki", "Caqui"),
    ("persimmon", "Caqui"),
    ("tamarillo", "Tomate-de-árvore"),
    ("lychee", "Lichia"),
    ("rambutan", "Rambutan"),
    ("salak", "Salak"),
    ("granadilla", "Granadilha"),
    ("clementine", "Clementina"),
    ("tangelo", "Tangelo"),
    ("mandarine", "Tangerina"),
    ("mulberry", "Amora"),
    ("huckleberry", "Huckleberry"),
    ("pepino", "Pepino-doce"),
    ("kohlrabi", "Couve-rábano"),
    ("kumquats", "Kumquat"),
    ("limes", "Lima"),
]


def family_name(class_name: str) -> str:
    """Reduz 'Apple Crimson Snow 1' → 'Maçã' (PT-BR).

    Usa word boundary (regex) para evitar matches indevidos
    (ex: 'apple' não casa com 'pineapple').
    """
    cleaned = re.sub(r"\s+\d+$", "", class_name.replace("_", " ")).strip()
    lowered = cleaned.lower()
    for keyword, ptbr in FAMILY_PTBR:
        pattern = r"\b" + re.escape(keyword) + r"\b"
        if re.search(pattern, lowered):
            return ptbr
    return cleaned

