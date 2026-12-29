import json
from json import JSONDecodeError
from typing import cast

from constants import DEFAULT_LEVEL_COUNT, LEVEL_SCHEMA, SCHEMA


def receive_json(path: str) -> dict | None:
    """
    read and parse a JSON configuration file

    lines starting with '#' or '//' are comments and are ignored

    Args:
        path: Path to the JSON configuration file

    Returns:
        a dictionary containing the parsed JSON data,
        or None if the file cannot be found or contains invalid JSON
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            lines = [
                line for line in f if not line.lstrip().startswith(("#", "//"))
            ]
            clean_lines = "".join(lines)
            data = json.loads(clean_lines)
            if not isinstance(data, dict):
                print("the config file must contain a JSON object,"
                      " using default configuration")
                return {}
            return data
    except FileNotFoundError:
        print("the file path could not be found")
        return None
    except JSONDecodeError:
        print("the config file contains invalid JSON,"
              " using default configuration")
        return {}


def apply_schema(raw_config: dict, schema: dict) -> dict:
    """
    validate configuration values and apply default values when necessary

    for each configuration key, checks whether its value has the
    expected type and satisfies its minimum allowed value
    invalid or missing values are replaced with their defaults

    Args:
        raw_config: Dictionary containing the raw configuration values
        schema: Rules (default, type and min) for each key

    Returns:
        a dictionary containing validated configuration values
    """
    final_cfg = {}

    for key, rule in schema.items():
        value = raw_config.get(key, rule["default"])

        # bool is a subclass of int, so true/false must be rejected explicitly
        if (isinstance(value, bool)
                or not isinstance(value, cast(type, rule["type"]))):
            print(f"{key} have wrong value {value}, "
                  f"using default value {rule['default']}")
            value = rule["default"]
        elif "min" in rule and cast(int, value) < cast(int, rule["min"]):
            print(f"{key} = {value} out of range, "
                  f"using default value {rule['default']}")
            value = rule["default"]

        final_cfg[key] = value

    return final_cfg


def parse_levels(raw_levels: object) -> list[dict]:
    """
    validate the "levels" array

    Args:
        raw_levels: Value of the "levels" key, or None if it is missing

    Returns:
        a list with the width and height of each level, never empty
    """
    if not isinstance(raw_levels, list) or not raw_levels:
        print("levels is missing or is not a list of levels,"
              f" using {DEFAULT_LEVEL_COUNT} default levels")
        raw_levels = [{} for _ in range(DEFAULT_LEVEL_COUNT)]

    levels = []
    for number, level in enumerate(raw_levels, start=1):
        if not isinstance(level, dict):
            print(f"level {number} have wrong value {level}, "
                  "using default size")
            level = {}
        levels.append(apply_schema(level, LEVEL_SCHEMA))
    return levels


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

    cfg = apply_schema(raw_data, SCHEMA)
    cfg["levels"] = parse_levels(raw_data.get("levels"))
    return cfg
