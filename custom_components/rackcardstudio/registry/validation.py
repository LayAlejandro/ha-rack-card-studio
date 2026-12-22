"""Shared schema-driven validation. No Home Assistant dependencies."""
from __future__ import annotations

import copy
import json
import math
import re
import unicodedata
from pathlib import Path
from .messages import message


class ValidationError(ValueError):
    """Invalid registry input."""


def require(condition, message):
    if not condition:
        raise ValidationError(message)


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, message('registry_duplicate_json_key_value', p1=key))
        result[key] = value
    return result


def decode_json(text):
    """Reject duplicate object keys and nonstandard numeric constants."""
    def invalid_constant(value):
        raise ValidationError(message('registry_invalid_json_constant_value', p1=value))
    return json.loads(text, object_pairs_hook=_unique_object,
                      parse_constant=invalid_constant)


def load_common_schema():
    path = Path(__file__).resolve().parents[1] / "schemas" / "common.json"
    return decode_json(path.read_text(encoding="utf-8"))


def validate_name(value, schema):
    """Normalize NFC; validate Unicode code points and approved punctuation."""
    require(isinstance(value, str), message('registry_name_must_be_text'))
    value = unicodedata.normalize("NFC", value)
    rules = schema["name"]
    require(rules["min_length"] <= len(value) <= rules["max_length"],
            message('registry_name_must_have_value_value_characters', p1=rules['min_length'], p2=rules['max_length']))
    require(value == value.strip(), message('registry_name_must_not_start_or_end_with_whitespace'))
    require(all(unicodedata.category(c).startswith("L") or
                "0" <= c <= "9" or c == " " or c in rules["punctuation"]
                for c in value), message('registry_name_contains_a_prohibited_character'))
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
                    message('registry_name_already_exists_in_category_value', p1=value))
    return value


def validate_description(value, schema, max_length=None):
    require(isinstance(value, str), message('registry_description_must_be_text'))
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    limit = schema["description"]["max_length"] if max_length is None else max_length
    require(len(value) <= limit, message('registry_description_must_not_exceed_value_characters', p1=limit))
    require(value == value.strip(), message('registry_description_must_not_start_or_end_with_whitespace'))
    require(all(c == "\n" or c.isprintable() for c in value),
            message('registry_description_contains_a_prohibited_control_or_nonprintable_character'))
    return value


def validate_json_value(value, path="$", active=None):
    """Accept JSON-compatible data only; reject cycles and nonfinite numbers."""
    if active is None:
        active = set()
    if value is None or type(value) in (bool, int):
        return
    if type(value) is float:
        require(math.isfinite(value), message('registry_value_number_must_be_finite', p1=path))
        return
    if type(value) is str:
        require(not any(0xD800 <= ord(c) <= 0xDFFF for c in value),
                message('registry_value_invalid_unicode_surrogate', p1=path))
        return
    require(type(value) in (dict, list), message('registry_value_not_a_json_value', p1=path))
    require(id(value) not in active, message('registry_value_circular_reference', p1=path))
    active.add(id(value))
    try:
        if type(value) is dict:
            for key, item in value.items():
                require(type(key) is str, message('registry_value_object_keys_must_be_strings', p1=path))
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
        require(kind in kinds, message('registry_value_unknown_schema_type_value', p1=path, p2=kind))
        require(type(value) in kinds[kind], message('registry_value_expected_value', p1=path, p2=kind))
    fmt = rule.get("format")
    if fmt == "name":
        value = validate_name(value, schema)
    elif fmt == "description":
        value = validate_description(value, schema)
    elif fmt == "long_description":
        value = validate_description(value, schema, 2048)
    elif fmt is not None:
        raise ValidationError(message('registry_value_unknown_format_value', p1=path, p2=fmt))
    if "enum" in rule:
        require(any(type(value) is type(v) and value == v for v in rule["enum"]),
                message('registry_value_value_not_in_allowed_enumeration', p1=path))
    if "minimum" in rule or "maximum" in rule:
        require(type(value) in (int, float), message('registry_value_expected_number', p1=path))
        require("minimum" not in rule or value >= rule["minimum"], message('registry_value_below_minimum', p1=path))
        require("maximum" not in rule or value <= rule["maximum"], message('registry_value_above_maximum', p1=path))
    if "min_length" in rule or "max_length" in rule:
        require(type(value) in (str, list, dict), message('registry_value_no_length', p1=path))
        require("min_length" not in rule or len(value) >= rule["min_length"], message('registry_value_too_short', p1=path))
        require("max_length" not in rule or len(value) <= rule["max_length"], message('registry_value_too_long', p1=path))
    if "pattern" in rule:
        require(isinstance(value, str) and re.fullmatch(rule["pattern"], value) is not None,
                message('registry_value_invalid_format', p1=path))
    if type(value) is dict and ("properties" in rule or "required" in rule or "additional_properties" in rule):
        result = validate_fields(value, rule, schema, path)
        if rule.get('visual_condition'):
            op = result['operator']
            required = {'value'} if op in ('eq','ne') else {'threshold','upper'} if op == 'between' else {'threshold'} if op != 'number' else set()
            require(set(result) - {'entity','operator'} == required, f'Invalid graphical condition operands: {path}')
            require(op != 'between' or result['threshold'] <= result['upper'], f'Invalid graphical condition range: {path}')
        return result
    if type(value) is list and "items" in rule:
        return [validate_value(v, rule["items"], schema, f"{path}[{i}]") for i, v in enumerate(value)]
    return copy.deepcopy(value)


def validate_fields(value, rule, schema, path="record"):
    require(type(value) is dict, message('registry_value_expected_object', p1=path))
    validate_json_value(value, path)
    props = rule.get("properties", {})
    result = {}
    for key, val in value.items():
        if key in props:
            result[key] = validate_value(val, props[key], schema, f"{path}.{key}")
        else:
            match = re.fullmatch(r'alternate_state_([a-z0-9]+)_([a-z0-9]+)_([a-z0-9]+)_(.+)', key) if props else None
            if match:
                from .layout_rules import ALTERNATE_FIELDS
                field = match[4]
                require(all(len(match[i]) <= 64 for i in (1,2,3)) and match[3] != 'default' and field in rule.get('alternate_fields', ALTERNATE_FIELDS) and field in props, f'Invalid alternate property: {key}')
                result[key] = validate_value(val, props[field], schema, f"{path}.{key}")
                continue
            extra = rule.get("additional_properties", False)
            require(extra is True or type(extra) is dict, message('registry_value_unknown_field_value', p1=path, p2=key))
            result[key] = validate_value(val, extra if type(extra) is dict else {}, schema, f"{path}.{key}")
    for key, prop in props.items():
        if key not in result and "default" in prop:
            result[key] = validate_value(copy.deepcopy(prop["default"]), prop, schema, f"{path}.{key}")
    for key in rule.get("required", []):
        require(key in result, message('registry_value_missing_required_field_value', p1=path, p2=key))
    return result
