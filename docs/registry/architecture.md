# Registry architecture

RackCardStudio uses one authoritative registry for component definitions. YAML is an input and export format; dashboard YAML selects the definitions to render. Definitions are not maintained in a second permanent YAML catalog.

## Component hierarchy

| Component | Collection | ID prefix | Purpose |
| --- | --- | --- | --- |
| Ethernet Port | `ethernet_ports` | `epc` | Hardware data bindings and configurable active-zone behavior |
| Cluster Card | `clusters` | `cid` | Independent physical group of ports, including its port assignments and display settings |
| Panel Card | `panels` | `panel` | Full-height HTML/CSS table, embedded HA card or image/video section within a unit |
| Unit Card | `units` | `unit` | Physical equipment, including cluster and panel placement and unit-wide settings |
| Rack Card | `racks` | `rack` | Vertical capacity in rack units (U) and placement of units |

Clusters own their own layout, numbering, descriptions, connector colors and extended information. They do not share a mutable reusable cluster definition. Ethernet ports provide active hardware associations; they do not own cluster graphics or interactions. Unit definitions own unit-wide VLAN settings and placement of their clusters and panels. A cluster, panel or unit can stand alone. Panels have one content type per definition and independently positioned components. A rack owns unit placement.

## Common modules

| Path relative to `custom_components/rackcardstudio/` | Responsibility |
| --- | --- |
| `schemas/common.json` | Shared name and description constraints, category prefixes, approved type codes and reserved generic identities |
| `registry/identifiers.py` | Canonical ID construction, parsing, allocation and reconstruction on a type change |
| `registry/validation.py` | Common text and schema-driven field validation |
| `registry/storage.py` | Registry envelope, persistent counters, isolated snapshots and transactions |
| `registry/schemas.py` | Discover installed component schemas and apply generic and specialized validation |
| `registry/operations.py` | Atomic mutations, persistent request receipts and YAML export |
| `registry/references.py` | Schema-declared references, type-change rewrites and dependency checks |
| `registry/catalog.py` | Filtered component snapshots and built-in definitions |
| `registry/views.py` | Schema-dispatched read-only projections for dashboard cards |
| `registry/cluster_rules.py` | Cluster layout constraints, per-position normalization, destructive edits and scoped cluster views |
| `registry/panel_rules.py` | Panel content and geometry validation |
| `registry/unit_rules.py` | Unit types, mounting, ownership and child placement validation |
| `registry/rack_rules.py` | Rack occupancy and scoped rack views |
| `registry/portable.py` | Privacy-filtered closed Unit bundles and portable import validation |
| `registry/yaml_input.py` | Strict safe YAML input parsing |
| `registry/__init__.py` | Registry package boundary |
| `__init__.py` | Home Assistant adapter and administrator-only actions |
| `services.yaml` | Home Assistant Tools action descriptions |
| `manifest.json` | Integration metadata |

Component-specific schemas extend the shared rules. Component operations use the same validation and storage mechanisms, whether initiated by YAML or a graphical interface. The common schema lists the known categories and their approved type codes; a category with an empty type list accepts no IDs until its type codes are defined. Component-specific property schemas are separate from the common schema. The engine discovers `schemas/<category>.json` files for declared categories. Each file has a `types` mapping from the approved type code to its complete field rule (`properties`, `required`, `additional_properties` and optional `references`). An optional root `type_field` identifies a type property if the common schema does not already declare it. Generic validation uses the shared field vocabulary; specialized validators can be supplied to `ComponentSchemas` by category. The registry assigns the ID field itself. Unrecognized fields and unavailable component schemas are rejected.

## Registry operation contract

- Create allocates a new identity and rejects duplicate names.
- Update modifies supplied properties, preserving omitted properties.
- Replace supplies a complete definition, applying defaults to omitted optional properties and retaining numeric identity.
- Delete validates dependencies before removing a definition.
- Query returns definitions filtered by category, type or ID.
- Export produces selected definitions or the entire registry in YAML.
- Portable Unit export/import gathers dependencies, removes installation-specific content and creates independent local identities.

These operation semantics are the shared contract for the application layer. The storage transaction interface is an internal Python primitive; it is not a Home Assistant action. Type changes, relationship checks, authorization and request deduplication belong to the operation layer, not the storage engine. See [Identifiers](identifiers.md), [Validation](validation.md), [Storage](storage.md), [Operations](operations.md), [References](references.md) and [Catalog](catalog.md) for the complete shared registry interface.

## Shared component schema fields

A category schema may declare a `shared` type rule and a `types` mapping. Each type overlays the shared rule at the top level; its `properties` entries replace the corresponding shared property rules by key. This allows the association catalog and common parameters for multiple types to be defined once, with individual type constraints and defaults declared only where they differ.

## Specialized component hooks

A component schema may declare an `implementation` module within the registry package. Its `normalize` function validates cross-field relationships and canonicalizes records. An optional `prepare_edit` hook handles destructive structural changes before the replacement record is validated. An optional `view` hook projects the display data for one component and its necessary dependencies, respecting entity-read access. Shared operation, ID, storage and catalog functions dispatch through these hooks.

Unit placement lists are authoritative for child ownership. Rack placement lists are authoritative for occupied U positions. The operation layer checks all affected layouts before committing a transaction, including changes to dimensions or child ownership. The community library is separate from local operational data; see [portable sharing](../equipment-library.md).
