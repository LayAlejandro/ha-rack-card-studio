# Registry references

References connect component definitions without duplicating their data. An Ethernet port may be selected by a cluster, a Cluster may be selected by a Unit, a Panel by a Cluster or another Panel, and units may be selected by a rack. The component schemas determine which fields hold references, valid target categories and type codes, and assignment restrictions. A generic port may be repeated; custom Ethernet port assignments must not be repeated within one cluster.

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

## Unit and Rack placement

Each Cluster has at most one owning Unit. Its `parent_unit_id` is derived from Unit placement. A Panel has at most one owning Cluster or Panel; cycles are rejected. Each Unit may be installed in at most one Rack. The entire working state is checked for applicable component overlap, matching Cluster U size, Unit bounds, rack occupancy and capacity before commit. Within a Panel or Cluster, overlapping components and nested Panels are rejected unless the containing definition declares custom CSS. Touching edges are allowed. A predefined Cluster’s grid and information areas occupy one declared content rectangle. Detaching a child or Unit does not delete it.
