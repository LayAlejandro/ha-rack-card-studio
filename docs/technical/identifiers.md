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

Numbers are unique across all types in a category. The Ethernet port counter, for example, advances from `epc_rj45_97` to `epc_sfp_98` even if port 97 is deleted. Each category has its own persistent high-water mark. Ordinary allocation never reuses committed numbers; a failed transaction consumes no committed number. Explicit `restore_backup` can recover an absent original identity without lowering the category counter.

## Type changes

Changing a type retains its numeric identity, generates the new canonical ID and updates valid registry references atomically. External dashboard YAML and scripts containing the old ID must be updated separately. A type change is rejected when the resulting definition or reference is invalid.
