# Registry references

References connect component definitions without duplicating their data. An Ethernet port may be selected by a cluster, a cluster or panel may be selected by a unit, and units may be selected by a rack. The component schemas determine which fields hold references, valid target categories and type codes, and assignment restrictions. A generic port may be repeated; custom Ethernet port assignments must not be repeated within one cluster.

## Reference declarations

A component type's field schema contains an optional `references` array. Each declaration describes a path to a value in the record, not a string search over the entire registry.

| Property | Required | Default | Meaning |
| --- | --- | --- | --- |
| `path` | Yes | None | Nonempty array of literal object keys or `*` wildcard segments. `*` enumerates object values or array elements. |
| `category` | Yes | None | Target collection: `ethernet_ports`, `clusters`, `panels`, `units`, `racks`. |
| `types` | No | All permitted target types | Array of compatible type codes. |
| `nullable` | No | `false` | Allow `null` as an explicitly unassigned reference. |
| `allow_generic` | No | `false` | Permit a declared built-in ID with numeric portion `0`. |
| `allow_self` | No | `false` | Permit the record to reference itself. |
| `unique` | No | `false` | A non-generic target may occur only once within the owning record for this declaration or group. |
| `unique_group` | No | Declaration path | Shared group name for uniqueness across multiple declarations within the same owning record. |

The declared field rules determine whether reference fields are required or optional. Reference paths traverse values, not mapping keys; IDs that must be tracked should be stored as explicit reference values rather than encoded into dynamic object keys. Missing optional paths yield no reference. A scalar in an intermediate path is invalid.

For example, an illustrative schema declaration for an array of active RJ45 port assignments could be:

```json
{
  "path": ["assignments", "*", "port_id"],
  "category": "ethernet_ports",
  "types": ["rj45"],
  "allow_generic": true,
  "unique": true
}
```

The schema supplies the real component property names and compatible types. This declaration demonstrates the shared reference syntax, rather than introducing an independent component field definition.

## Reference behavior

- All referenced IDs must exist as custom or allowed built-in definitions.
- A target must match its declared category and type.
- Duplicate custom assignments in a uniqueness group are rejected; generic definitions are exempt.
- Changing a component type changes its canonical ID and rewrites all schema-declared references to the old ID, without altering plain text that happens to contain the same string.
- The final definition set is validated after rewrites, including schema rules for affected records.
- Deletion is blocked if a remaining definition still references the target.
- A failed dependency or compatibility check rejects the entire transaction.
- External YAML and other external references are not rewritten by the registry.

## Bulk import aliases

A create/import item may have a local `alias`. A reference field may contain the quoted string `"@alias"` to refer to a component allocated in the same batch. All IDs are allocated before aliases are resolved. Only declared reference values are resolved; names and descriptions remain plain text. References are stored as canonical IDs, never alias tokens.

## Python interface

`validate_references(state, schemas)` checks the complete working state. `rewrite(state, schemas, old_id, new_id)` replaces declared reference values; it is called inside the same storage transaction as the ID change. `resolve_aliases(record, rule, aliases)` resolves local import aliases. `locations(obj, path)` traverses the reference paths. The schema registry supplies each type's rules; component-specific validators may impose additional relationship requirements.

## Unit and Rack placement

Each Cluster has at most one owning Unit. Its `parent_unit_id` is derived from Unit placement. A Panel has at most one owning Cluster or Panel; cycles are rejected. Each Unit may be installed in at most one Rack. The entire working state is checked for component overlap, matching Cluster U size, Unit bounds, rack occupancy and capacity before commit. Detaching a child or Unit does not delete it.
