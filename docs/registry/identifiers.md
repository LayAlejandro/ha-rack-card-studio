# Identifiers

Canonical format: `<category_prefix>_<type_prefix>_<number>`.

| Category | Prefix | Type codes | Example |
| --- | --- | --- | --- |
| `ethernet_ports` | `epc` | `rj45`, `sfp` | `epc_rj45_1` |
| `clusters` | `cid` | `swi` (switch), `pp` (patch panel), `con` (console), `custom` | `cid_pp_2` |
| `panels` | `panel` | `table`, `card`, `media`, `custom` | `panel_table_1` |
| `units` | `unit` | `equip`, `shelf`, `blank`, `cable`, `kvm`, `drawer` | `unit_equip_1` |
| `racks` | `rack` | `open`, `bottom`, `both`, `wall`, `wheels`, `feet` | `rack_bottom_1` |

IDs contain only ASCII lowercase letters, digits and underscores in the canonical format. No whitespace, accents, leading zeros, negative values or alternative casing is accepted. `epc_rj45_00001` is invalid, not an alias for `epc_rj45_1`. Custom numbers start at `1`; `0` is reserved only for declared generic types. The two Ethernet generic identities are `epc_rj45_0` and `epc_sfp_0`. Built-in generic identities cannot be retyped or stored as custom records.

Numbers are unique across all types in a category. The Ethernet port counter, for example, advances from `epc_rj45_97` to `epc_sfp_98` even if port 97 is deleted. Each category has its own persistent high-water mark. Committed numbers are never reused; failed transactions do not consume numbers that were never committed.

## Python interface

| Function | Inputs | Result |
| --- | --- | --- |
| `build_id` | `schema, category, type_code, number` | Canonical string |
| `parse_id` | `schema, identifier` | Immutable `Identity(category, type_code, number)` |
| `allocate_id` | `schema, counters, category, type_code` | Canonical string and updated transaction-local counter |
| `retype_id` | `schema, identifier, new_type` | Canonical string retaining numeric identity |

Invalid input raises `ValidationError`. The numeric identity is retained when a component type changes, but `retype_id` does not itself rewrite registry references. The application operation must validate compatibility and update references in the same transaction. External dashboard YAML references are outside the registry transaction boundary and require explicit handling by the application.

```python
from custom_components.rackcardstudio.registry.identifiers import build_id, parse_id
from custom_components.rackcardstudio.registry.validation import load_common_schema

schema = load_common_schema()
identifier = build_id(schema, "ethernet_ports", "rj45", 1)
assert identifier == "epc_rj45_1"
assert parse_id(schema, identifier).number == 1
```
