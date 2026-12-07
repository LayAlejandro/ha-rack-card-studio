"""Canonical component identifiers and transaction-local allocation."""
from __future__ import annotations

import re
from dataclasses import dataclass

from .validation import ValidationError, require

_ID = re.compile(r"([a-z][a-z0-9]*)_([a-z][a-z0-9]*)_(0|[1-9][0-9]*)", re.ASCII)


@dataclass(frozen=True)
class Identity:
    category: str
    type_code: str
    number: int


def category_rules(schema, category):
    require(isinstance(category, str) and category in schema["categories"],
            f"Unknown component category: {category}")
    return schema["categories"][category]


def build_id(schema, category, type_code, number):
    rules = category_rules(schema, category)
    require(isinstance(type_code, str) and type_code in rules["types"],
            f"Unsupported type for {category}: {type_code}")
    require(type(number) is int and number >= 0, "ID number must be a nonnegative integer")
    require(number != 0 or type_code in rules["generic_types"],
            "Zero is reserved for declared generic types")
    return f"{rules['prefix']}_{type_code}_{number}"


def parse_id(schema, identifier):
    require(isinstance(identifier, str), "ID must be text")
    match = _ID.fullmatch(identifier)
    require(match is not None, "Invalid canonical ID")
    prefix, type_code, digits = match.groups()
    category = next((k for k, v in schema["categories"].items() if v["prefix"] == prefix), None)
    require(category is not None, f"Unknown ID category prefix: {prefix}")
    try:
        number = int(digits)
    except ValueError as exc:
        raise ValidationError("ID number exceeds integer conversion limit") from exc
    require(build_id(schema, category, type_code, number) == identifier, "Invalid canonical ID")
    return Identity(category, type_code, number)


def allocate_id(schema, counters, category, type_code):
    """Advance the category high-water mark in a transaction's working copy."""
    category_rules(schema, category)
    require(category in counters, f"Missing counter for {category}")
    previous = counters[category]
    require(type(previous) is int and previous >= 0, "Invalid persistent counter")
    identifier = build_id(schema, category, type_code, previous + 1)
    counters[category] = previous + 1
    return identifier


def retype_id(schema, identifier, new_type):
    """Construct a new ID only; reference changes belong to the transaction layer."""
    old = parse_id(schema, identifier)
    require(old.number != 0, "Built-in IDs cannot be retyped")
    return build_id(schema, old.category, new_type, old.number)
