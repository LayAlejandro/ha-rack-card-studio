# Registry storage and transactions

The common store persists one UTF-8 JSON document. Its path is supplied by the integration adapter. A sidecar `.lock` file coordinates readers and writers; it is not a second component data store. The implementation uses POSIX advisory file locks and same-directory atomic replacement (the Home Assistant Linux environment). All access to the file must use the same locking protocol. In Home Assistant, invoke the synchronous store from an executor, not the event loop.

## Storage format

The empty registry has this envelope:

```json
{
  "format_version": 1,
  "revision": 0,
  "counters": {
    "ethernet_ports": 0, "clusters": 0, "panels": 0, "units": 0, "racks": 0
  },
  "components": {
    "ethernet_ports": {}, "clusters": {}, "panels": {}, "units": {}, "racks": {}
  },
  "requests": {}
}
```

`format_version` identifies the storage format. `revision` increments once per committed change. `counters` holds the category high-water marks. `components` contains ID-keyed custom definitions. `requests` holds committed request receipts keyed by request ID. Each receipt contains a SHA-256 digest and the original successful result, including its revision. The receipt is published atomically with the mutation. Existing receipts cannot be changed or removed by a transaction. The common envelope checks canonical IDs, ID/record/category agreement, unique numeric identities and names, counters, revision and declared type fields. The application layer supplies component-specific validation before persistence. Built-in definitions are provided from the component catalog rather than stored as mutable custom records.

## Python interface

| API | Behavior |
| --- | --- |
| `RegistryStore(path, schema=None)` | Construct store; load packaged common schema by default |
| `read()` | Read isolated snapshot; returns empty state if no registry file exists |
| `transaction(mutate, expected_revision=None)` | Serialize transaction, apply callback to a private working copy, validate and commit once; return `(snapshot, callback_result)` |
| `empty_state(schema)` | Construct independent empty registry envelope |
| `validate_state(state, schema)` | Validate common storage invariants |

A mutator must not perform external side effects or call a store for the same registry recursively. It receives the complete working state and may allocate IDs and alter records in that state. It cannot set the revision. The store rejects decreased counters and reuse of retired numbers. An optional `expected_revision` must equal the current revision; otherwise the operation is rejected. A no-op does not change the revision. A new operation that commits a request receipt is a change even if the component data is identical; replaying an identical request is a no-op. A failed mutation leaves the previous committed data untouched.

Internal Python example (illustrates the transaction primitive, not a Home Assistant action or a complete Ethernet definition):

```python
from custom_components.rackcardstudio.registry.storage import RegistryStore
from custom_components.rackcardstudio.registry.identifiers import allocate_id
from custom_components.rackcardstudio.registry.validation import validate_unique_name

store = RegistryStore("/tmp/rackcardstudio-demo.json")

def mutate(state):
    records = state["components"]["ethernet_ports"]
    name = validate_unique_name("Example port", records, "port_name", store.schema)
    port_id = allocate_id(store.schema, state["counters"], "ethernet_ports", "rj45")
    records[port_id] = {"port_id": port_id, "port_name": name, "port_type": "rj45"}
    return port_id

snapshot, port_id = store.transaction(mutate)
```

## Atomicity and errors

Each write creates a private temporary file in the registry directory, flushes and synchronizes its contents, atomically replaces the registry, and synchronizes the directory. A failure before replacement leaves the old document intact. If directory synchronization fails after replacement, `DurabilityError` signals that publication occurred but durable persistence could not be confirmed; reread before attempting any retry. A corrupt registry raises `StorageError` rather than silently resetting it. `ValidationError` indicates invalid data or revision conflict. Successful transactions preserve high-water marks across deletion and restart.

## Regression tests

From the repository root on a POSIX system with Python 3.10 or newer:

```sh
python -m unittest discover -s tests -p test_registry_foundation.py -v
```

The tests exercise the shared modules without requiring Home Assistant or third-party Python dependencies. They use temporary registry paths and do not alter the user's Home Assistant files.
