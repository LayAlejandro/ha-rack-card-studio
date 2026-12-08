# Registry catalog

The registry provides component lists by category, type or ID. Components do not discover definitions by searching other dashboard cards. Each consumer requests its compatible catalog and applies position-specific assignment restrictions; the backend validates those restrictions when saving.

## Category and type filters

| `category` | `type` values |
| --- | --- |
| `ethernet_ports` | `rj45`, `sfp` |
| `clusters` | `swi`, `pp`, `con` |
| `panels` | `table`, `card`, `media` |
| `units` | Defined by the Unit schema |
| `racks` | Defined by the Rack schema |

The common schema lists the registered type codes. A category without a type code accepts no type filter.

## Query and export actions

| Field | Required | Query default | Export default | Accepted values |
| --- | --- | --- | --- | --- |
| `category` | No | All | All | Category from the table above. |
| `type` | No | All | All | Type belonging to the selected category; requires `category`. |
| `id` | No | All | All | One canonical component ID; must agree with other supplied filters. |
| `include_generic` | No | `true` | `false` | `true`, `false` |

Example: return the available RJ45 Ethernet Port Definitions.

```yaml
action: rackcardstudio.query
data:
  category: ethernet_ports
  type: rj45
```

Example: obtain one built-in definition.

```yaml
action: rackcardstudio.query
data:
  id: epc_sfp_0
```

Example: export the Ethernet Port Definitions as YAML.

```yaml
action: rackcardstudio.export
data:
  category: ethernet_ports
```

The query response contains `revision` and `components`, a mapping from category to a list of matching definitions. Matching records are sorted by numeric identity and then ID. An unknown ID or conflicting filter is rejected; a valid category/type with no matching definitions returns an empty list. Returned values are isolated snapshots, not writable references into the registry.

The export response contains `revision` and `yaml`. The YAML string contains the same filtered component snapshot, including assigned IDs. It is useful for documenting, sharing and generating subsequent create, update or replace requests. It is not a raw registry backup and is not directly a create request: counters and request receipts are not included. For creation, remove assigned ID properties and use the create/import item structure; for updating or replacing, supply existing IDs as item `id` values. A raw registry backup must preserve the entire JSON document.

## Built-in generic definitions

| `port_id` | `port_name` | `port_type` |
| --- | --- | --- |
| `epc_rj45_0` | Generic RJ45 | `rj45` |
| `epc_sfp_0` | Generic SFP | `sfp` |

These records are provided by the catalog, not stored as custom components, and cannot be modified or deleted. The generic names are reserved in their category.

## Python interface

`query(state, schema, category=None, type_code=None, identifier=None, include_generic=True)` creates a filtered snapshot. `lookup(state, schema, identifier)` resolves a custom or built-in definition for internal validation. `generic_records(schema, category)` constructs immutable-in-practice built-in definitions on demand. `RegistryOperations.query()` reads through the locked store; `RegistryOperations.export()` serializes the resulting snapshot using safe YAML output.

## Dashboard views

Authenticated dashboard clients can request one component through the WebSocket command `rackcardstudio/view` with `component_id`. The cluster projection returns the requested cluster, the Ethernet Port Definitions assigned to its positions, and its parent Unit VLAN display settings. It omits unassigned definitions and entity bindings for which the current HA user lacks read permission. The panel projection returns one requested panel, omitting table bindings the HA user cannot read. Embedded HA cards use the viewing user’s HA state and service permissions. Static display metadata, including descriptions, passive information and panel content/configuration, is available to authenticated HA users; it is not a separate component-level access-control system. The `rackcardstudio/subscribe` WebSocket command publishes revision notifications. Full catalog queries, exports and mutations remain administrator-only.
