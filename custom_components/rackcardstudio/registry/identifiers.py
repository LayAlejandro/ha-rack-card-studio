"""Canonical component identifiers and transaction-local allocation."""
from __future__ import annotations

import re
from dataclasses import dataclass

from .validation import ValidationError, require
from .messages import message

_ID = re.compile(r"([a-z][a-z0-9]*)_([a-z][a-z0-9]*)_(0|[1-9][0-9]*)", re.ASCII)


@dataclass(frozen=True)
class Identity:
    category: str
    type_code: str
    number: int


def category_rules(schema, category):
    require(isinstance(category, str) and category in schema["categories"],
            message('registry_unknown_component_category_value', p1=category))
    return schema["categories"][category]


def build_id(schema, category, type_code, number):
    rules = category_rules(schema, category)
    require(isinstance(type_code, str) and type_code in rules["types"],
            message('registry_unsupported_type_for_value_value', p1=category, p2=type_code))
    require(type(number) is int and number >= 0, message('registry_id_number_must_be_a_nonnegative_integer'))
    require(number != 0 or type_code in rules["generic_types"],
            message('registry_zero_is_reserved_for_declared_generic_types'))
    return f"{rules['prefix']}_{type_code}_{number}"


def parse_id(schema, identifier):
    require(isinstance(identifier, str), message('registry_id_must_be_text'))
    match = _ID.fullmatch(identifier)
    require(match is not None, message('registry_invalid_canonical_id'))
    prefix, type_code, digits = match.groups()
    category = next((k for k, v in schema["categories"].items() if v["prefix"] == prefix), None)
    require(category is not None, message('registry_unknown_id_category_prefix_value', p1=prefix))
    try:
        number = int(digits)
    except ValueError as exc:
        raise ValidationError(message('registry_id_number_exceeds_integer_conversion_limit')) from exc
    require(build_id(schema, category, type_code, number) == identifier, message('registry_invalid_canonical_id'))
    return Identity(category, type_code, number)


def allocate_id(schema, counters, category, type_code):
    """Advance the category high-water mark in a transaction's working copy."""
    category_rules(schema, category)
    require(category in counters, message('registry_missing_counter_for_value', p1=category))
    previous = counters[category]
    require(type(previous) is int and previous >= 0, message('registry_invalid_persistent_counter'))
    identifier = build_id(schema, category, type_code, previous + 1)
    counters[category] = previous + 1
    return identifier


def retype_id(schema, identifier, new_type):
    """Construct a new ID only; reference changes belong to the transaction layer."""
    old = parse_id(schema, identifier)
    require(old.number != 0, message('registry_built_in_ids_cannot_be_retyped'))
    return build_id(schema, old.category, new_type, old.number)
