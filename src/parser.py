import json
from json import JSONDecodeError
from typing import cast


SCHEMA = {
    "highscore_filename": {"default": "highscores.json", "type": str},
    "level_array_of_multiple_levels": {"default": 1, "type": int, "min": 1},
    "width": {"default": 40, "type": int, "min": 10},
    "height": {"default": 38, "type": int, "min": 10},
    "lives": {"default": 3, "type": int, "min": 1},
    "pacgum": {"default": 42, "type": int, "min": 1},
    "points_per_pacgum": {"default": 10, "type": int, "min": 5},
    "points_per_super_pacgum": {"default": 50, "type": int, "min": 25},
    "points_per_ghost": {"default": 200, "type": int, "min": 100},
    "seed": {"default": 42, "type": int, "min": 1},
    "level_max_time": {"default": 90, "type": int, "min": 30},
    "edible_duration": {"default": 8000, "type": int, "min": 5000}
}


def receive_json(path: str) -> dict | None:
    """
    read and parse a JSON configuration file

    lines starting with '#' are ignored

    Args:
        path: Path to the JSON configuration file

    Returns:
        a dictionary containing the parsed JSON data,
        or None if the file cannot be found or contains invalid JSON
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            lines = [
                line for line in f if not line.lstrip().startswith("#")
            ]
            clean_lines = "".join(lines)
            return cast(dict, json.loads(clean_lines))
    except FileNotFoundError:
        print("the file path could not be found")
        return None
    except JSONDecodeError:
        print("the config file contains invalid JSON,"
              " using default configuration")
        return {}


def apply_defaults_and_clamp(raw_config: dict) -> dict:
    """
    validate configuration values and apply default values when necessary

    for each configuration key, checks whether its value has the
    expected type and satisfies its minimum allowed value
    invalid or missing values are replaced with their defaults

    Args:
        raw_config: Dictionary containing the raw configuration values

    Returns:
        a dictionary containing validated configuration values
    """
    final_cfg = {}

    for key, rule in SCHEMA.items():
        value = raw_config.get(key, rule["default"])

        if not isinstance(value, cast(type, rule["type"])):
            print(f"{key} have wrong value {value}, "
                  f"using default value {rule['default']}")
            value = rule["default"]
        elif "min" in rule and cast(int, value) < cast(int, rule["min"]):
            print(f"{key} = {value} out of range, "
                  f"using default value {rule['default']}")
            value = rule["default"]

        final_cfg[key] = value

    return final_cfg


def parser(path: str) -> dict | None:
    """
    load, parse, and validate a configuration file

    reads the JSON file and applies the schema defaults and
    validation rules to its configuration values

    Args:
        path: Path to the JSON configuration file

    Returns:
        a validated configuration dictionary,
        or None if the file cannot be read or parsed
    """
    raw_data = receive_json(path)

    if raw_data is None:
        return None

    return apply_defaults_and_clamp(raw_data)
