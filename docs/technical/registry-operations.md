# Registry operations

RackCardStudio uses one registry for definitions. YAML is an input and export format; no parallel component-definition YAML files are needed. All mutations follow the same rules whether submitted through YAML or a configuration popup.

## Actions in Home Assistant

The integration domain is `rackcardstudio`. The actions are accessible through **Settings → Tools → Actions**. Administrators can use these actions to manage definitions. A new successful mutation publishes a `rackcardstudio_registry_changed` event with the committed `revision`.

Activate RackCardStudio through Settings → Devices & services → Add integration after installing it. See [installation](../installation.md). The integration stores data at `/config/rackcardstudio_registry.json`. Ordinary registry operations require no restart.

| Action | Purpose | Response |
| --- | --- | --- |
| `rackcardstudio.create` | Allocate IDs and add definitions | Optional |
| `rackcardstudio.import` | Bulk creation; identical semantics to `create` | Optional |
| `rackcardstudio.update` | Modify supplied properties of existing definitions | Optional |
| `rackcardstudio.replace` | Replace full definitions and apply omitted optional defaults | Optional |
| `rackcardstudio.delete` | Delete definitions, subject to dependency checks | Optional |
| `rackcardstudio.query` | Read definitions with optional filters | Required |
| `rackcardstudio.export` | Export filtered definitions as YAML | Required |
| `rackcardstudio.export_unit` | Privacy-filtered portable Unit and dependencies | Required |
| `rackcardstudio.import_unit` | Create a complete portable Unit bundle atomically | Optional |
| `rackcardstudio.backup` | Full definition backup (optional ID) | Required |
| `rackcardstudio.restore_backup` | Restore a full backup with original IDs | Optional |
| `rackcardstudio.export_component` | Portable Panel, Cluster or Unit | Required |
| `rackcardstudio.import_component` | Import portable definition bundle | Optional |

Create and update operations accept the supported categories and type codes. Each component reference defines its own properties, defaults, options and dependencies. The registry does not accept arbitrary undocumented properties.

## Common mutation parameters

| Field | Required | Default | Accepted values |
| --- | --- | --- | --- |
| `request_id` | Yes | None | 1–128 ASCII letters (`A–Z`, `a–z`), digits (`0–9`), underscores (`_`) and hyphens (`-`). A fresh UUID or another unique token is suitable. |
| `items` | One of `items` or `yaml` | None | List containing 1–1000 operation items, except `restore_backup` (nonempty list within the size limit). |
| `yaml` | One of `items` or `yaml` | None | Raw YAML text containing the same list of operation items. |
| `expected_revision` | No | Omitted | Null or an integer from 0 upward; null or omission disables the revision check. A supplied integer must match the current revision for a new request. |

Maximum serialized request size is 1 MiB. The raw `yaml` input also has a 1 MiB limit. The parser accepts safe YAML values compatible with JSON and rejects duplicate mapping keys, aliases, non-string mapping keys and unsupported tags or nonfinite numbers. The ordinary `items` field accepts data already parsed by Home Assistant; duplicate keys discarded by an upstream parser cannot be recovered. Use raw `yaml` for strict duplicate-key checking.

Every batch runs atomically. If any item fails, the entire batch fails and no definitions, counters or successful request receipts are committed. New requests advance the registry revision once, even if an update supplies an unchanged value, because the request receipt is committed. Replaying a successful request does not advance the revision.

## Create and import

Each item has these fields:

| Field | Required | Default | Accepted values |
| --- | --- | --- | --- |
| `category` | Yes | None | `ethernet_ports`, `clusters`, `panels`, `units`, `racks` |
| `type` | Yes, except Units and Racks | `equip` for Units, `bottom` for Racks | See [identifiers](identifiers.md) for all type codes. |
| `record` | Yes | None | Mapping of properties defined by the component schema; exclude the registry-assigned ID. |
| `alias` | No | Omitted | Unique token within the batch, 1–64 lowercase ASCII letters, digits and underscores; must start with a lowercase letter. |

The registry assigns IDs. User-supplied identity fields such as `port_id` are rejected in `record`. A type property declared by the component schema must agree with the item's `type`. A repeated name (case-insensitive within the category) is rejected rather than overwritten.

Example action syntax for creating an Ethernet Port using its component schema:

```yaml
action: rackcardstudio.create
data:
  request_id: create-example-port-01
  items:
    - category: ethernet_ports
      type: rj45
      record:
        port_name: Example Port 01
```

A bulk `import` uses the same `items` format. The engine first allocates all IDs, then resolves `@alias` references in schema-declared reference fields. This permits a definition to reference another definition created later in the same batch. Alias names are local to the request; only canonical IDs are stored. Quote values beginning with `@` in YAML. Ordinary names, descriptions and sensor values are never treated as aliases.

## Update and replace

| Field | Required | Default | Accepted values |
| --- | --- | --- | --- |
| `id` | Yes | None | Existing canonical custom component ID. |
| `type` | No | Existing type | An allowed type within the same category. |
| `record` | Yes | None | Component properties, excluding the ID field. |
| `confirm_destructive` | No | `false` | `true`, `false`; `true` is accepted for cluster structural changes and panel, Unit and Rack type changes or component/placement removals requiring explicit confirmation. |

`update` preserves omitted top-level properties. When a Panel action list changes, an omitted default action ID is retained if still valid, otherwise selected from the first remaining action or removed when the list is empty. An explicitly supplied invalid default is rejected. A supplied mapping or list replaces that whole property's value; include every entry you intend to retain in that property. `replace` applies the supplied definition and schema defaults to omitted optional fields. Required properties must be supplied for replacement.

```yaml
action: rackcardstudio.update
data:
  request_id: rename-example-port-01
  items:
    - id: epc_rj45_1
      record:
        port_name: Example Router Port
```

```yaml
action: rackcardstudio.replace
data:
  request_id: replace-example-port-01
  items:
    - id: epc_rj45_1
      record:
        port_name: Example Router Port
```

IDs above are examples; use IDs returned by the registry. A type change retains the numeric identity, reconstructs the full ID and updates all schema-declared references atomically. Incompatible definitions or references cause rejection. For clusters, a confirmed structural `update` removes incompatible inherited port data and deleted positions automatically when `ports` is omitted. A full `replace` applies the supplied definition. See [Cluster Card](cluster-card.md#changing-dimensions-and-types). For panels, changing type requires explicit replacement components; removing components or changing type requires confirmation. See [Panel Cards](panel-card.md). External dashboard YAML references must be updated separately.

## Delete

Each item contains only `id`, an existing custom component ID. Built-in generic components cannot be deleted, updated or replaced. Deleting a referenced component is rejected if a reference remains at the end of the batch. Multiple related definitions can be deleted together; no automatic cascade is performed. Ordinary allocation never reuses deleted committed numbers; explicit `restore_backup` can recover an absent original identity.

```yaml
action: rackcardstudio.delete
data:
  request_id: delete-example-port-01
  items:
    - id: epc_rj45_1
```

## Duplicate requests and responses

Use a unique `request_id` for each new mutation. A retry must use the same token and identical operation, items and expected revision. A repeated identical request returns the original IDs and committed revision with `replayed: true`. Reusing a token with different input is rejected. Request receipts are retained permanently, including after deletion, so an old retry cannot recreate a deleted component.

Example response:

```yaml
revision: 1
results:
  - id: epc_rj45_1
replayed: false
```

A type change may also return `previous_id`. A creation with an alias returns `alias`. A deletion returns `deleted: true`. The revision in a replay is the original commit revision; query again for the latest snapshot. A failed request does not create a success receipt. If the storage layer reports a failure after publication, query or retry using the same token before submitting another mutation.

## Portable Unit sharing

`export_unit` accepts a Unit `id` and returns privacy-filtered YAML with its dependency bundle. `import_unit` accepts `request_id`, either `yaml` or `items`, and optional `expected_revision`. It requires exactly one Unit with a closed dependency set and allocates new local IDs, making names unique as necessary. See [portable equipment definitions](../equipment-library.md) for examples, privacy rules and community review.

See [backups and portable exports](backup-export.md) for the full backup and portable component workflows.

## Category and type filters

| `category` | `type` values |
| --- | --- |
| `ethernet_ports` | `rj45`, `sfp` |
| `clusters` | `swi`, `pp`, `con`, `custom` |
| `panels` | `table`, `card`, `media`, `custom` |
| `units` | `equip`, `shelf`, `blank`, `cable`, `kvm`, `drawer` |
| `racks` | `open`, `bottom`, `both`, `wall`, `wheels`, `feet` |

A type filter requires a category. All listed categories have type codes.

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

The export response contains `revision` and `yaml`. The YAML string contains the same filtered component snapshot, including assigned IDs. It is useful for documenting, sharing and generating subsequent create, update or replace requests. It is not a raw registry backup and is not directly a create request: counters and request receipts are not included. For creation, remove assigned ID properties and use the create/import item structure; for updating or replacing, supply existing IDs as item `id` values. Use `rackcardstudio.backup` for a definition backup that supports restoration.

## Built-in generic definitions

| `port_id` | `port_name` | `port_type` |
| --- | --- | --- |
| `epc_rj45_0` | Generic RJ45 | `rj45` |
| `epc_sfp_0` | Generic SFP | `sfp` |

These records are provided by the catalog, not stored as custom components, and cannot be modified or deleted. The generic names are reserved in their category.

## Permissions and display updates

Full registry queries, exports and mutations require a Home Assistant administrator. Authenticated users can display individual Rack, Unit, Cluster and Panel Cards. Configured display metadata is not private per user; entity bindings and readings respect Home Assistant permissions. Embedded Home Assistant cards use the viewing user's Home Assistant context. A successful new mutation updates subscribed cards without a restart. A repeated identical request does not publish another change event.
