# Registry architecture

RackCardStudio uses one authoritative registry for component definitions. YAML is an input and export format; dashboard YAML selects the definitions to render. Definitions are not maintained in a second permanent YAML catalog.

## Component hierarchy

| Component | Collection | ID prefix | Purpose |
| --- | --- | --- | --- |
| Ethernet Port | `ethernet_ports` | `epc` | Hardware data bindings and configurable active-zone behavior |
| Cluster Card | `clusters` | `cid` | Independent physical group of ports, including its port assignments and display settings |
| Panel Card | `panels` | `panel` | Text, lights, sensor values, tables, graphs, graphics and controls within a unit |
| Unit Card | `units` | `unit` | Physical equipment, including cluster and panel placement and unit-wide settings |
| Rack Card | `racks` | `rack` | Vertical capacity in rack units (U) and placement of units |

Clusters own their own layout, numbering, descriptions, connector colors and extended information. They do not share a mutable reusable cluster definition. Ethernet ports provide active hardware associations; they do not own cluster graphics or interactions. Unit definitions own unit-wide VLAN settings and placement of their clusters and panels. A cluster or unit can stand alone. A rack owns unit placement.

## Common modules

| Path relative to `custom_components/rackcardstudio/` | Responsibility |
| --- | --- |
| `schemas/common.json` | Shared name and description constraints, category prefixes, approved type codes and reserved generic identities |
| `registry/identifiers.py` | Canonical ID construction, parsing, allocation and reconstruction on a type change |
| `registry/validation.py` | Common text and schema-driven field validation |
| `registry/storage.py` | Registry envelope, persistent counters, isolated snapshots and transactions |
| `registry/__init__.py` | Registry package boundary |

Component-specific schemas extend the shared rules. Component operations use the same validation and storage mechanisms, whether initiated by YAML or a graphical interface. The common schema lists the known categories and their approved type codes; a category with an empty type list accepts no IDs until its type codes are defined. Component-specific property schemas are separate from the common schema.

## Registry operation contract

- Create allocates a new identity and rejects duplicate names.
- Update modifies supplied properties, preserving omitted properties.
- Replace supplies a complete definition, applying defaults to omitted optional properties and retaining numeric identity.
- Delete validates dependencies before removing a definition.
- Query returns definitions filtered by category, type or ID.
- Export produces selected definitions or the entire registry in YAML.

These operation semantics are the shared contract for the application layer. The storage transaction interface is an internal Python primitive; it is not a Home Assistant action. Type changes, relationship checks, authorization and request deduplication belong to the operation layer, not the storage engine. See [Identifiers](identifiers.md), [Validation](validation.md) and [Storage](storage.md) for the foundation API.
