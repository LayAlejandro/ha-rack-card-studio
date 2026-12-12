# RackCardStudio

![RackCardStudio](docs/branding/readme-logo.png)

**v0.9.2 (Rocío) — preview release**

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

- Active RJ45 and SFP port graphics and configurable status colors.
- Independent Cluster Cards for active RJ45 and SFP switch ports, patch panels and console connectors.
- Per-cluster and per-port configuration popups, passive connector colors and information, and localized labels.
- Registry-managed Ethernet Port Definitions and YAML action examples.
- Full-height Table, Card and Media Panels with independently positioned components.
- Equipment, Shelf, Blank, Cable Management, KVM and Storage Drawer Units with configurable mounting ears.
- Six Rack styles with fixed U placement, mounting hardware and unified colors.
- Portable privacy-filtered Unit export/import for sharing equipment definitions.

## Icons

All 58 SVG sources belong in `icons/`. `custom_components/rackcardstudio/frontend/rackcardstudio-icons.js` provides the project-local `rackcardstudio:` namespace and full SVG markup. The cluster and passive preview use this bundle directly, preserving independent outline and background colors without the external Custom Icon integration. Active ports retain their existing embedded graphics. USB-C uses one symmetrical asset. This is not a native `ha-icon` provider. See [icon notes](docs/icons.md).

## JavaScript and color configuration

See [JavaScript components and color configuration](docs/javascript.md) for the active port zones, runtime palettes, VLAN configuration, passive connector colors and color configuration examples. 

## Visual examples

### Active RJ45 and SFP color zones

Each graphic provides nine independently configurable color zones. The examples show used and unused zones in both above and below orientations.

<table>
  <tr>
    <th>RJ45</th>
    <th>SFP</th>
  </tr>
  <tr>
    <td><img src="examples/media/active-rj45.png" alt="RJ45 active port color zones" width="400"></td>
    <td><img src="examples/media/active-sfp.png" alt="SFP active port color zones" width="400"></td>
  </tr>
</table>

### Passive connectors

Seven connector types with independent outline and background colors: RJ45, SFP, DB9, USB-A, USB Mini-B, USB Micro-B and symmetrical USB-C. The examples compare default and custom colors in both orientations.

![Passive connector colors and orientations](examples/media/passive-connectors.png)

### Active port activity

The animation demonstrates independently blinking status indicators for RJ45 and SFP ports in both orientations. It is a visual demonstration, not live network telemetry.

![Animated RJ45 and SFP port activity](examples/media/active-port-activity.gif)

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

Define independent switch, patch panel and console clusters with configurable numbering, orientation, descriptions, borders and spacing. Long-press a port to edit its configuration. The same hardware Ethernet Port Definition can be displayed in different independent clusters, while each cluster retains its own layout and labels.

- [Cluster Card reference](docs/cluster-card.md)
- [Dimensional standards](docs/dimensions.md)
- [Four example cluster definitions](examples/cluster-registry.yaml)
- [Cluster Examples dashboard](examples/cluster-cards.yaml)

### Panel Cards

Define 1U–4U panels with fixed total widths, HTML/CSS tables with live HA values, embedded HA cards or images and videos. Configure panels through YAML registry actions.

- [Panel Card reference](docs/panel-card.md)
- [Panel registry examples](examples/panel-registry.yaml)
- [Panel dashboard examples](examples/panel-cards.yaml)

### Unit and Rack Cards

This 16U preview illustrates what you can create with some of the existing RackCardStudio components once the integration is installed and configured. The entity readings and embedded Home Assistant card are simulated.

![Example 16U rack](examples/media/rack-example.png)

- [Unit Card reference](docs/unit-card.md)
- [Rack Card reference](docs/rack-card.md)
- [Mounting, hardware and panel graphics](docs/rack-graphics.md)
- [Unit and Rack registry example](examples/unit-rack-registry.yaml) and [dashboard example](examples/unit-rack-cards.yaml)
- [Portable equipment sharing](docs/equipment-library.md) and [community contributions](CONTRIBUTING.md)

## Roadmap

See the [Project Roadmap](docs/roadmap.md) for planned functionality and community feature recommendations.

## Scope and limitations

- Racks support 1–42U; equipment Units support 1–4U, subject to the limits of each [Unit type](docs/unit-card.md).
- RackCardStudio uses information and controls supplied by Home Assistant; it does not independently discover equipment or collect hardware telemetry.
- RackCardStudio is not a Data Center Infrastructure Management (DCIM), IP address management, asset inventory or cable tracing system.

## License and funding

Software: [GNU GPLv3](LICENSE). Original SVG artwork: [CC BY 4.0](icons/LICENSE.md), including embedded copies. Contributions must be compatible with these licenses.

RackCardStudio is free software. If you would like to support development, [Buy Me a Coffee](https://buymeacoffee.com/thebigogre). Donations are entirely voluntary. There are no paid features or mandatory fees.

**Privacy:** Do not store credentials, passwords, tokens or other secrets in Card configurations, descriptions or embedded content. Such content can be visible to authenticated dashboard users; inclusion is at your own risk.

<sub>This integration is being developed with AI assistance.</sub>
