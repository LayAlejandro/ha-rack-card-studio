# User guide

Applicable version: RackCardStudio 0.10.0.

RackCardStudio separates equipment appearance from the source of its live information. Define components once in the registry, then display them in a Home Assistant dashboard using their assigned IDs. A Rack contains Units, a Unit contains Clusters, and Clusters can contain Panels, including nested Panels. Ethernet Port Definitions supply the data and behavior for active ports.

### How live information reaches the rack

The source integration supplies entity states and attributes to Home Assistant. Home Assistant delivers changes to the dashboard, and RackCardStudio updates its graphics, text and open popups from those values. Editing registry definitions and selecting a PST display mode also update the presentation; local blink timers animate it without requesting more equipment data. RackCardStudio neither polls the hardware nor checks whether a sensor is working. A named attribute is read independently of its parent entity's state. See [live data and graphical updates](technical/live-data.md) and [conditional graphical rules](technical/visual-rules.md).

## 1. Prepare Home Assistant

Install and activate RackCardStudio following [installation](installation.md). Use an administrator account to manage definitions. Open **Settings → Tools → Actions** and use YAML mode to run the examples. Enable the response option where offered to obtain the IDs of created components.

Use a new `request_id` for each new mutation. To retry an identical operation, reuse its original token. See [registry operations](technical/registry-operations.md).

## 2. Build a first equipment representation

The following action creates a passive patch panel Cluster, an Equipment Unit containing it, and a Rack containing that Unit. Aliases allow the definitions to reference each other in the same action without knowing their assigned IDs in advance.

```yaml
action: rackcardstudio.import
data:
  request_id: first-equipment-01
  items:
    - category: clusters
      type: pp
      alias: ports
      record:
        cluster_name: Example Patch Ports
        rows: 2
        columns: 12
        show_port_numbers: true
    - category: units
      type: equip
      alias: equipment
      record:
        unit_name: Example Patch Panel
        clusters:
          - cluster_id: '@ports'
    - category: racks
      type: bottom
      record:
        rack_name: Example Rack
        rack_size: 6
        units:
          - unit_id: '@equipment'
            start_u: 1
```

Find the Rack ID in the action response. Add a manual card to a dashboard using that ID:

```yaml
type: custom:rackcardstudio-rack
rack_id: rack_bottom_1
language: auto
```

The ID shown is illustrative; use the returned ID. The rack displays the patch panel in slot 1, with its remaining slots empty. A panel dashboard view gives the fixed-width rack more display space; scroll horizontally as needed.

To display a single component instead, use the matching card type and ID:

| Component | Dashboard `type` | ID field |
|---|---|---|
| Cluster | `custom:rackcardstudio-cluster` | `cluster_id` |
| Panel | `custom:rackcardstudio-panel` | `panel_id` |
| Unit | `custom:rackcardstudio-unit` | `unit_id` |
| Rack | `custom:rackcardstudio-rack` | `rack_id` |

## 3. Configure ports and live readings

Long-press a port in a predefined Cluster as an administrator to open its configuration. Use Per Port mode to assign an active Ethernet Port Definition or configure a passive connector. Use Per Cluster mode to change the grid and appearance. Save changes before closing. The [Cluster Card specification](technical/cluster-card.md) describes the options and destructive-change rules.

For live port readings, create Ethernet Port Definitions using your existing Home Assistant entity IDs. Static generic active ports require no live bindings. Passive patch panels and console connectors support labels, colors and optional information popups without sensor associations.

Follow [using your own Home Assistant entities](entity-associations.md) for detailed instructions and examples of live Ethernet ports, tables and embedded cards.

## 4. Create a custom equipment face

Start with the Unit size and the [dimensional standards](technical/dimensions.md). Arrange one or more Clusters side by side in its usable area. Use predefined Clusters for port groups and custom Clusters for graphics, logos, information, indicators and interactive Panels. Panels may be positioned inside Clusters or other Panels; they do not require a U height.

Import the [custom layout example](../examples/custom-layout.yaml) to explore a composed equipment face. Inspect the returned Panel, Cluster, Unit and Rack IDs. Create a standalone card for any component to review it before assembling the complete rack. For layout customization, consult the [Panel](technical/panel-card.md), [Cluster](technical/cluster-card.md), [Unit](technical/unit-card.md), [graphics](technical/icons.md) and [custom CSS](technical/custom-css.md) specifications.

A Panel can act as an interactive selector. Configure an action and a PST sequence to change supported display properties without changing geometry. Indicators keep their shape and size while their supported colors change. Only Panel images may change source, and both images must have identical intrinsic dimensions. A Panel with both tap and double-tap actions waits up to 500 ms to distinguish the gestures; a recognized double-tap or hold does not also execute the tap action. See [Panel actions](technical/panel-actions.md) and [PST controls](technical/pst-controls.md).

## 5. Find and edit definitions

If you no longer have the IDs, query the registry:

```yaml
action: rackcardstudio.query
data:
  category: racks
  include_generic: false
```

The response lists the matching definitions and their IDs. Change the category or use other supported filters to find other components. Use `update` for selected properties, `replace` for a complete replacement, and `delete` for an unreferenced component. When updating a list or mapping, supply its complete intended value. See [registry operations](technical/registry-operations.md) before editing placement or changing types.

## 6. Back up and share equipment

Save a definition backup using `rackcardstudio.backup`; keep the returned YAML private and back up local images, styles and scripts separately. To recover deleted definitions, submit the saved YAML to `rackcardstudio.restore_backup`; original IDs are restored when no conflicting definitions exist. To share a Unit, Cluster or Panel, use `rackcardstudio.export_component` and review the portable YAML and any associated assets before distribution. Recipients import the bundle and attach their own Home Assistant entities. See [backup and export](technical/backup-export.md) and [equipment packages](equipment-library.md).

## Additional examples

- [Predefined Cluster definitions](../examples/cluster-registry.yaml) and [dashboard](../examples/cluster-cards.yaml).
- [Panel definitions](../examples/panel-registry.yaml) and [dashboard](../examples/panel-cards.yaml).
- [Unit and Rack definitions](../examples/unit-rack-registry.yaml) and [dashboard](../examples/unit-rack-cards.yaml).
- [Special Unit definitions](../examples/special-unit-registry.yaml).

See the [technical reference](technical-reference.md) for full parameter details and [language preferences](technical/translations.md) for personal display settings.
