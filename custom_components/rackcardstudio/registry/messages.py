"""Stable registry exception keys and technical placeholders. No HA dependency."""
from functools import lru_cache
import json
from pathlib import Path


@lru_cache(maxsize=1)
def _catalog():
    path = Path(__file__).resolve().parents[1] / "translations" / "en.json"
    return json.loads(path.read_text(encoding="utf-8"))["exceptions"]


class RegistryMessage(str):
    def __new__(cls, text, key, placeholders):
        obj = super().__new__(cls, text)
        obj.key = key
        obj.placeholders = placeholders
        return obj


def message(key, *, diagnostic=None, **values):
    placeholders = {k: str(v) for k, v in values.items()}
    text = _catalog()[key]["message"].format(**placeholders)
    return RegistryMessage(text if diagnostic is None else diagnostic, key, placeholders)


def error_details(exc, fallback="invalid_request"):
    value = exc.args[0] if exc.args else None
    if isinstance(value, RegistryMessage):
        return {"translation_domain": "rackcardstudio", "translation_key": value.key,
                "translation_placeholders": value.placeholders}
    from .validation import ValidationError
    if fallback == "invalid_request" and isinstance(exc, ValidationError) and value is not None:
        return {"translation_domain":"rackcardstudio", "translation_key":"registry_validation_detail", "translation_placeholders":{"detail":str(value)}}
    return {"translation_domain": "rackcardstudio", "translation_key": fallback,
            "translation_placeholders": {}}
