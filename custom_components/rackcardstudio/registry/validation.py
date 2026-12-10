"""Shared schema-driven validation. No Home Assistant dependencies."""
from __future__ import annotations

import copy
import json
import math
import re
import unicodedata
from pathlib import Path


class ValidationError(ValueError):
    """Invalid registry input."""


def require(condition, message):
    if not condition:
        raise ValidationError(message)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def decode_json(text):
    """Reject duplicate object keys and nonstandard numeric constants."""
    def invalid_constant(value):
        raise ValidationError(f"Invalid JSON constant: {value}")
    return json.loads(text, object_pairs_hook=_unique_object,
                      parse_constant=invalid_constant)


def load_common_schema():
    path = Path(__file__).resolve().parents[1] / "schemas" / "common.json"
    return decode_json(path.read_text(encoding="utf-8"))


def validate_name(value, schema):
    """Normalize NFC; validate Unicode code points and approved punctuation."""
    require(isinstance(value, str), "Name must be text")
    value = unicodedata.normalize("NFC", value)
    rules = schema["name"]
    require(rules["min_length"] <= len(value) <= rules["max_length"],
            f"Name must have {rules['min_length']}–{rules['max_length']} characters")
    require(value == value.strip(), "Name must not start or end with whitespace")
    require(all(unicodedata.category(c).startswith("L") or
                "0" <= c <= "9" or c == " " or c in rules["punctuation"]
                for c in value), "Name contains a prohibited character")
    return value


def name_key(value, schema):
    return unicodedata.normalize("NFC", validate_name(value, schema).casefold())


def validate_unique_name(value, records, name_field, schema, exclude_id=None):
    """Check all types in the supplied category, excluding the edited record."""
    value = validate_name(value, schema)
    key = name_key(value, schema)
    for identifier, record in records.items():
        if identifier != exclude_id:
            require(name_key(record[name_field], schema) != key,
                    f"Name already exists in category: {value}")
    return value


def validate_description(value, schema, max_length=None):
    require(isinstance(value, str), "Description must be text")
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    limit = schema["description"]["max_length"] if max_length is None else max_length
    require(len(value) <= limit, f"Description must not exceed {limit} characters")
    require(value == value.strip(), "Description must not start or end with whitespace")
    require(all(c == "\n" or c.isprintable() for c in value),
            "Description contains a prohibited control or nonprintable character")
    return value


def validate_json_value(value, path="$", active=None):
    """Accept JSON-compatible data only; reject cycles and nonfinite numbers."""
    if active is None:
        active = set()
    if value is None or type(value) in (bool, int):
        return
    if type(value) is float:
        require(math.isfinite(value), f"{path}: number must be finite")
        return
    if type(value) is str:
        require(not any(0xD800 <= ord(c) <= 0xDFFF for c in value),
                f"{path}: invalid Unicode surrogate")
        return
    require(type(value) in (dict, list), f"{path}: not a JSON value")
    require(id(value) not in active, f"{path}: circular reference")
    active.add(id(value))
    try:
        if type(value) is dict:
            for key, item in value.items():
                require(type(key) is str, f"{path}: object keys must be strings")
                validate_json_value(key, path, active)
                validate_json_value(item, f"{path}.{key}", active)
        else:
            for index, item in enumerate(value):
                validate_json_value(item, f"{path}[{index}]", active)
    finally:
        active.remove(id(value))


def validate_value(value, rule, schema, path="value"):
    """Validate a value using the shared field-rule vocabulary.

    Rules support type, enum, minimum, maximum, min_length, max_length,
    pattern, properties, required, additional_properties, items and format.
    Defaults are applied only by validate_fields to omitted properties.
    """
    validate_json_value(value, path)
    kind = rule.get("type")
    kinds = {"string": (str,), "integer": (int,), "number": (int, float),
             "boolean": (bool,), "object": (dict,), "array": (list,), "null": (type(None),)}
    if kind is not None:
        require(kind in kinds, f"{path}: unknown schema type {kind}")
        require(type(value) in kinds[kind], f"{path}: expected {kind}")
    fmt = rule.get("format")
    if fmt == "name":
        value = validate_name(value, schema)
    elif fmt == "description":
        value = validate_description(value, schema)
    elif fmt == "long_description":
        value = validate_description(value, schema, 2048)
    elif fmt is not None:
        raise ValidationError(f"{path}: unknown format {fmt}")
    if "enum" in rule:
        require(any(type(value) is type(v) and value == v for v in rule["enum"]),
                f"{path}: value not in allowed enumeration")
    if "minimum" in rule or "maximum" in rule:
        require(type(value) in (int, float), f"{path}: expected number")
        require("minimum" not in rule or value >= rule["minimum"], f"{path}: below minimum")
        require("maximum" not in rule or value <= rule["maximum"], f"{path}: above maximum")
    if "min_length" in rule or "max_length" in rule:
        require(type(value) in (str, list, dict), f"{path}: no length")
        require("min_length" not in rule or len(value) >= rule["min_length"], f"{path}: too short")
        require("max_length" not in rule or len(value) <= rule["max_length"], f"{path}: too long")
    if "pattern" in rule:
        require(isinstance(value, str) and re.fullmatch(rule["pattern"], value) is not None,
                f"{path}: invalid format")
    if type(value) is dict and ("properties" in rule or "required" in rule or "additional_properties" in rule):
        return validate_fields(value, rule, schema, path)
    if type(value) is list and "items" in rule:
        return [validate_value(v, rule["items"], schema, f"{path}[{i}]") for i, v in enumerate(value)]
    return copy.deepcopy(value)


def validate_fields(value, rule, schema, path="record"):
    require(type(value) is dict, f"{path}: expected object")
    validate_json_value(value, path)
    props = rule.get("properties", {})
    result = {}
    for key, val in value.items():
        if key in props:
            result[key] = validate_value(val, props[key], schema, f"{path}.{key}")
        else:
            extra = rule.get("additional_properties", False)
            require(extra is True or type(extra) is dict, f"{path}: unknown field {key}")
            result[key] = validate_value(val, extra if type(extra) is dict else {}, schema, f"{path}.{key}")
    for key, prop in props.items():
        if key not in result and "default" in prop:
            result[key] = validate_value(copy.deepcopy(prop["default"]), prop, schema, f"{path}.{key}")
    for key in rule.get("required", []):
        require(key in result, f"{path}: missing required field {key}")
    return result
