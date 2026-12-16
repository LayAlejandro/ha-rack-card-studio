# Configuration

RackCardStudio stores component definitions in one persistent registry. Use YAML actions in Home Assistant **Tools → Actions** to create, query, update, replace, delete, import or export definitions. Dashboard YAML references their generated IDs.

- [Using your own Home Assistant entities — step-by-step guide](entity-associations.md)
- [Registry operations](registry/operations.md)
- [Ethernet Port Definitions](ethernet-port.md)
- [Cluster Card parameters and configuration](cluster-card.md)
- [Panel Card parameters and configuration](panel-card.md)
- [Dimensional standards](dimensions.md)
- [Registry validation rules](registry/validation.md)

Example dashboard card:

```yaml
type: custom:rackcardstudio-cluster
cluster_id: cid_swi_1
language: auto
```

Use the ID returned when the cluster was created. Cluster appearance, position assignments, descriptions and passive connector properties belong to the cluster record. Active hardware associations belong to the Ethernet Port Definition, which is managed through YAML actions. Long-press an occupied cluster position to edit its configuration.

The [cluster registry examples](../examples/cluster-registry.yaml) and [dashboard examples](../examples/cluster-cards.yaml) provide four standalone layouts. No hardware entity associations are needed for generic active ports or passive connectors.

## Retrieving component IDs

The registry retains generated component IDs. Use `rackcardstudio.query` in **Tools → Actions** to retrieve them at any time. You do not need to retain the original creation response.

```yaml
action: rackcardstudio.query
data:
  category: racks
  include_generic: false
```

The response includes the matching definitions and their IDs. Omit `category` to list all custom definitions, or select `ethernet_ports`, `clusters`, `panels`, `units` or `racks`. See [registry operations](registry/operations.md) for additional filters.

## Panel Cards

Use YAML actions to register freely dimensioned Table, Card, Media and custom panels. Reference a generated ID using `type: custom:rackcardstudio-panel` and `panel_id: panel_table_1`. See [Panel Cards](panel-card.md) and the [panel registry examples](../examples/panel-registry.yaml).

## Units and Racks

Use registry YAML actions to create Units and place them in Racks. The dashboard selects `type: custom:rackcardstudio-unit` with `unit_id`, or `type: custom:rackcardstudio-rack` with `rack_id`. See [Unit Cards](unit-card.md), [Rack Cards](rack-card.md), [registry example](../examples/unit-rack-registry.yaml) and [portable sharing](equipment-library.md).

See [language preferences and translation contributions](translations.md) for automatic selection, optional user helpers and regional fallback.
