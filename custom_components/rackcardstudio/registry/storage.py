"""Single JSON store, serialized transactions and atomic publication (POSIX)."""
from __future__ import annotations

import copy
import fcntl
import json
import os
import tempfile
import threading
from contextlib import contextmanager
from pathlib import Path

from .identifiers import parse_id
from .validation import (decode_json, load_common_schema,
                         name_key, require, validate_json_value, validate_name)


class StorageError(RuntimeError):
    """Registry cannot be read or persisted."""


class DurabilityError(StorageError):
    """Publication occurred, but directory synchronization failed."""

    committed = True


def empty_state(schema):
    categories = schema["categories"]
    return {"format_version": schema["format_version"], "revision": 0,
            "counters": {c: 0 for c in categories},
            "components": {c: {} for c in categories}, "requests": {}}


def validate_state(state, schema):
    """Validate the common envelope and identity invariants, not type payloads."""
    validate_json_value(state)
    require(type(state) is dict and set(state) in ({"format_version", "revision", "counters", "components"},
                                                   {"format_version", "revision", "counters", "components", "requests"}),
            "Invalid registry envelope")
    require(type(state["format_version"]) is int and state["format_version"] == schema["format_version"],
            "Unsupported registry format")
    require(type(state["revision"]) is int and state["revision"] >= 0, "Invalid revision")
    requests = state.get("requests", {})
    require(type(requests) is dict, "Invalid request ledger")
    for key, entry in requests.items():
        require(type(key) is str and type(entry) is dict and set(entry) == {"digest", "result"},
                "Invalid request ledger entry")
        require(type(entry["digest"]) is str and len(entry["digest"]) == 64 and
                all(c in "0123456789abcdef" for c in entry["digest"]), "Invalid request digest")
        require(type(entry["result"]) is dict and type(entry["result"].get("revision")) is int
                and 0 < entry["result"]["revision"] <= state["revision"] + 1,
                "Invalid request result")
    categories = schema["categories"]
    for field in ("counters", "components"):
        require(type(state[field]) is dict and set(state[field]) == set(categories),
                f"Invalid {field} categories")
    for category, rules in categories.items():
        counter = state["counters"][category]
        require(type(counter) is int and counter >= 0, f"Invalid counter for {category}")
        records = state["components"][category]
        require(type(records) is dict, f"Invalid collection: {category}")
        numbers = set()
        names = {name_key(name, schema) for name in rules.get("reserved_names", [])}
        for identifier, record in records.items():
            ident = parse_id(schema, identifier)
            require(ident.category == category, f"Wrong category for {identifier}")
            require(ident.number > 0, "Built-in generic definitions are not stored as custom records")
            require(ident.number <= counter and ident.number not in numbers,
                    f"Invalid or duplicate numeric identity: {identifier}")
            numbers.add(ident.number)
            require(type(record) is dict and record.get(rules["id_field"]) == identifier,
                    f"Record ID mismatch: {identifier}")
            name = record.get(rules["name_field"])
            require(validate_name(name, schema) == name, f"Noncanonical name: {identifier}")
            key = name_key(name, schema)
            require(key not in names, f"Duplicate name in {category}: {name}")
            names.add(key)
            if "type_field" in rules:
                require(record.get(rules["type_field"]) == ident.type_code,
                        f"Type mismatch: {identifier}")
    return state


class RegistryStore:
    """Synchronous store; callers must use a worker thread in HA's event loop.

    Mutators run under an exclusive lock and must not call this store again.
    All committed records and counters share one JSON file. A failed mutation
    before publication consumes no committed number.
    """

    def __init__(self, path, schema=None):
        self.path = Path(path).resolve()
        self.lock_path = self.path.with_name(self.path.name + ".lock")
        self.schema = copy.deepcopy(schema if schema is not None else load_common_schema())
        self._local = threading.local()

    @contextmanager
    def _locked(self):
        if getattr(self._local, "active", False):
            raise StorageError("Nested store access is not supported")
        self._local.active = True
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(self.lock_path, os.O_CREAT | os.O_RDWR, 0o600)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX)
                yield
            finally:
                os.close(fd)
        finally:
            self._local.active = False

    def _read(self):
        try:
            text = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return empty_state(self.schema)
        except (OSError, UnicodeError) as exc:
            raise StorageError(f"Cannot read registry: {exc}") from exc
        try:
            state = validate_state(decode_json(text), self.schema)
            require(all(entry["result"]["revision"] <= state["revision"] for entry in state.get("requests", {}).values()),
                    "Request receipt refers to a future revision")
            return state
        except (ValueError, TypeError, KeyError, RecursionError) as exc:
            raise StorageError(f"Invalid registry; original preserved: {exc}") from exc

    def read(self):
        """Return an isolated snapshot; no file is created by reading."""
        with self._locked():
            return copy.deepcopy(self._read())

    def _publish(self, state):
        payload = json.dumps(state, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                             prefix="." + self.path.name + ".",
                                             suffix=".tmp", dir=self.path.parent,
                                             delete=False) as output:
                temporary = Path(output.name)
                output.write(payload)
                output.flush()
                os.fsync(output.fileno())
            os.replace(temporary, self.path)
            temporary = None
        except OSError as exc:
            raise StorageError(f"Registry publication failed: {exc}") from exc
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        try:
            fd = os.open(self.path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        except OSError as exc:
            raise DurabilityError("Registry was published, but directory sync failed; reread before retrying") from exc

    def transaction(self, mutate, *, expected_revision=None):
        """Apply a mutator to a private copy, validate and publish once.

        Return (committed snapshot, mutator result). No-op mutations do not
        advance revision. expected_revision provides optimistic concurrency.
        """
        with self._locked():
            old = self._read()
            if expected_revision is not None:
                require(type(expected_revision) is int and expected_revision == old["revision"],
                        "Registry revision conflict")
            working = copy.deepcopy(old)
            result = copy.deepcopy(mutate(working))
            validate_state(working, self.schema)
            require(all(working.get("requests", {}).get(k) == v for k, v in old.get("requests", {}).items()),
                    "Committed request receipts cannot be modified or removed")
            require(working["revision"] == old["revision"], "Mutator cannot change revision")
            for category in self.schema["categories"]:
                require(working["counters"][category] >= old["counters"][category],
                        f"Counter cannot decrease: {category}")
                old_numbers = {parse_id(self.schema, k).number for k in old["components"][category]}
                for key in working["components"][category]:
                    number = parse_id(self.schema, key).number
                    require(number in old_numbers or number > old["counters"][category],
                            f"Cannot reuse retired numeric identity: {key}")
            if working != old:
                working["revision"] += 1
                self._publish(working)
            return copy.deepcopy(working), result
