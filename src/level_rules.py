from pathlib import Path
from typing import Any
import json


def load_level_rules(path: Path) -> dict[str, Any] | None:
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
    except OSError, ValueError, KeyError, TypeError:
        return None
    return data


def get_level_rules(rules: dict[str, Any], level: int) -> dict[str, Any]:
    i = len(rules["levels"])
    return rules["levels"][level if level < i else i - 1]
