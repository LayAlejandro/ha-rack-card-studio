# RackCardStudio

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/branding/dark_logo@2x.png">
  <img alt="RackCardStudio" src="docs/branding/logo@2x.png">
</picture>

RackCardStudio provides modular, hardware-independent visualization, monitoring and interaction with physical equipment in standard 19-inch racks for home users and homelab operators.

Create equipment representations with Ethernet Port graphics, Cluster Cards, Panel Cards and Unit Cards, then arrange them in a Rack Card. A central registry stores component definitions, and YAML actions create and manage them. Existing Home Assistant entities supply live information and interactive controls.

## Using your own Home Assistant entities

**Use the entities you already have in Home Assistant.** RackCardStudio is hardware-independent and integration-independent: the graphical layout of your equipment is separate from the source of its live information. No manufacturer-specific RackCardStudio integration is required.

- Associate your own entities and attributes with active Ethernet ports to show connection status, speed, PoE, VLANs, traffic and other available readings.
- Display live values from servers, NAS devices, UPS units, routers and other equipment in Table Panels, with configurable formatting and colors.
- Embed native Home Assistant cards or already-installed custom cards in Card Panels, including their normal interactive controls.
- Use template entities and helpers for calculated or normalized readings.
- Import a shared equipment layout and associate it with your own local entities.

All live associations are optional. Build static equipment representations first and add live readings whenever you have them. Units and Racks assemble the configured Clusters and Panels without duplicating their entity associations.

**[Using your own Home Assistant entities — step-by-step guide](docs/entity-associations.md)**: find your entity IDs, connect active ports, create live Table and Card Panels, and restore local associations after importing shared equipment.

## Components

- Active RJ45 and SFP port graphics with integrated or external indicators, and configurable status colors.
- Independent Cluster Cards for active RJ45 and SFP switch ports, patch panels and console connectors.
- Per-cluster and per-port configuration popups, passive connector colors and information, and localized labels.
- Registry-managed Ethernet Port Definitions and YAML action examples.
- Freely dimensioned Table, Card, Media and custom Panels with nested content and actions.
- Equipment, Shelf, Blank, Cable Management, KVM and Storage Drawer Units with configurable mounting ears.
- Six Rack styles with fixed U placement, mounting hardware and unified colors.
- Complete local backups and portable Panel, Cluster and Unit export/import for sharing equipment definitions.

## Icons

Original SVG sources belong in `media/`. The project-local `rackcardstudio:` SVG bundle preserves independent CSS color zones, including the status-free Ethernet graphics and generic indicators. No external Custom Icon integration is required. See [icon notes](docs/icons.md).

## JavaScript and color configuration

See [JavaScript components and color configuration](docs/javascript.md) for the active port zones, runtime palettes, VLAN configuration, passive connector colors and color configuration examples. 

## Visual examples

- [Ethernet Ports](examples/ethernet-ports.md) — integrated and status-free RJ45/SFP graphics, orientations, colors and activity.
- [Status Indicators](examples/status-indicators.md) — generic indicator shapes, sizes and borders.
- [Cluster Cards](examples/clusters.md) — switch, patch panel and console layouts, including external information areas.
- [Panel Cards](examples/panels.md) — tables, embedded cards and media.
- [Unit Cards](examples/units.md) — equipment, mounting ears, shelves, blank panels and other unit types.
- [Rack Cards](examples/racks.md) — rack configurations and mounting hardware.

## Getting started

Requires Home Assistant 2026.12 or later. See [installation](docs/installation.md) and [configuration](docs/configuration.md).

See [language preferences and contributing translations](docs/translations.md).

### Registry and Ethernet Ports

- [Registry architecture](docs/registry/architecture.md)
- [Registry operations and HA actions](docs/registry/operations.md)
- [Identifiers](docs/registry/identifiers.md) and [validation rules](docs/registry/validation.md)
- [Ethernet Port Definitions](docs/ethernet-port.md)
- [Sensor associations](docs/ethernet-port-associations.md)
- [Active port graphics and overrides](docs/ethernet-port-graphics.md)
- [YAML examples](examples/ethernet-ports.yaml) and [Generic switch associations](examples/generic-switch-example.yaml)

### Cluster Cards

Define independent switch, patch panel and console clusters with configurable numbering, orientation, descriptions, borders, spacing and external information areas. Long-press a port to edit its configuration. The same hardware Ethernet Port Definition can be displayed in different independent clusters, while each cluster retains its own layout and labels.

- [Cluster Card reference](docs/cluster-card.md)
- [Dimensional standards](docs/dimensions.md)
- [Four example cluster definitions](examples/cluster-registry.yaml)
- [Cluster Examples dashboard](examples/cluster-cards.yaml)

### Panel Cards

Define freely dimensioned, nestable Panels with HTML/CSS tables with live HA values, embedded HA cards or images and videos. Configure panels through YAML registry actions.

- [Panel Card reference](docs/panel-card.md)
- [Panel registry examples](examples/panel-registry.yaml)
- [Panel dashboard examples](examples/panel-cards.yaml)
- [Custom CSS](docs/custom-css.md), [Panel actions](docs/panel-actions.md), [PST controls](docs/pst-controls.md), [custom JavaScript](docs/custom-javascript.md)
- [Custom layout example](examples/custom-layout.yaml) and [backup/export](docs/backup-export.md)

### Unit and Rack Cards

This 6U preview illustrates what you can create with some of the existing RackCardStudio components once the integration is installed and configured. The entity readings and embedded Home Assistant card are simulated.

![Example 6U rack](examples/media/rack-example.png)

- [Unit Card reference](docs/unit-card.md)
- [Rack Card reference](docs/rack-card.md)
- [Mounting, hardware and panel graphics](docs/rack-graphics.md)
- [Unit and Rack registry example](examples/unit-rack-registry.yaml) and [dashboard example](examples/unit-rack-cards.yaml)
- [Portable equipment sharing](docs/equipment-library.md) and [community contributions](CONTRIBUTING.md)

## Roadmap

See the [Project Roadmap](docs/roadmap.md) for planned functionality and community feature recommendations.

## Scope and limitations

RackCardStudio is designed to create visually recognizable and reasonably proportioned representations of physical equipment within Home Assistant, rather than exact replicas of manufacturer hardware. Dimensions, graphics, colors and component placement are intended to provide a credible and functional visual interpretation of the equipment.

- Racks support 1–42U; equipment Units support 1–4U, subject to the limits of each [Unit type](docs/unit-card.md).
- RackCardStudio uses information and controls supplied by Home Assistant; it does not independently discover equipment or collect hardware telemetry.
- RackCardStudio is not a Data Center Infrastructure Management (DCIM), IP address management, asset inventory or cable tracing system.

## License and funding

Software: [GNU GPLv3](LICENSE). Original SVG artwork: [CC BY 4.0](media/LICENSE.md), including embedded copies. Contributions must be compatible with these licenses.

RackCardStudio is free software. If you would like to support development, [Buy Me a Coffee](https://buymeacoffee.com/thebigogre). Donations are entirely voluntary. There are no paid features or mandatory fees.

**Privacy:** Do not store credentials, passwords, tokens or other secrets in Card configurations, descriptions or embedded content. Such content can be visible to authenticated dashboard users; inclusion is at your own risk.

<sub>This integration is being developed with AI assistance.</sub>
