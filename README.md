# RackCardStudio

![RackCardStudio](custom_components/rackcardstudio/brand/logo.png#gh-light-mode-only)
![RackCardStudio](custom_components/rackcardstudio/brand/dark_logo.png#gh-dark-mode-only)

Interactive rack and equipment visualization for Home Assistant.

## Project scope

RackCardStudio is intended for home users and homelab operators. It focuses on standard 19-inch racks up to 42U and equipment from 1U to 4U. These limits are intentional: the project is a visual and interactive Home Assistant dashboard, not enterprise DCIM, IP address management, asset inventory or cable tracing.

Modular, hardware-independent visualization, monitoring and management of physical equipment. A central registry stores component definitions; YAML actions create and manage component definitions.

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

![Example rack](examples/media/rack-example.png)

- [Unit Card reference](docs/unit-card.md)
- [Rack Card reference](docs/rack-card.md)
- [Mounting, hardware and panel graphics](docs/rack-graphics.md)
- [Unit and Rack registry example](examples/unit-rack-registry.yaml) and [dashboard example](examples/unit-rack-cards.yaml)
- [Portable equipment sharing](docs/equipment-library.md) and [community contributions](CONTRIBUTING.md)

## License and funding

Software: [GNU GPLv3](LICENSE). Original SVG artwork: [CC BY 4.0](icons/LICENSE.md), including embedded copies. Contributions must be compatible with these licenses.

RackCardStudio is free software. Voluntary donations are welcome in principle; a funding link will be published when a funding account is available. There are no paid features or mandatory fees.

**Privacy:** Do not store credentials, passwords, tokens or other secrets in Card configurations, descriptions or embedded content. Such content can be visible to authenticated dashboard users; inclusion is at your own risk.
