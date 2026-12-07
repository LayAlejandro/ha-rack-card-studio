# RackCardStudio for Home Assistant

Network & infrastructure management cards for Home Assistant.

Modular, hardware-independent visualization, monitoring and management of physical equipment. A central registry stores component definitions; YAML actions create and manage Ethernet Port Definitions.

## Components

- Active RJ45 and SFP port graphics and configurable status colors.
- Network Cluster Card for active switch ports, patch panels and console connectors.
- Passive port color and information configuration, bilingual labels, and registry dependencies.
- Registry-managed Ethernet Port Definitions and YAML action examples.

## Icons

All 17 original SVG sources belong in `icons/`. `www/rackcardstudio-icons.js` provides the project-local `rackcardstudio:` namespace and full SVG markup. The cluster and passive preview use this bundle directly, preserving independent outline and background colors without the external Custom Icon integration. Active ports retain their existing embedded graphics. USB-C uses one symmetrical asset. This is not a native `ha-icon` provider. See [icon notes](docs/icons.md).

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

See [installation](docs/installation.md) and [configuration](docs/configuration.md).

### Registry and Ethernet Ports

- [Registry architecture](docs/registry/architecture.md)
- [Registry operations and HA actions](docs/registry/operations.md)
- [Identifiers](docs/registry/identifiers.md) and [validation rules](docs/registry/validation.md)
- [Ethernet Port Definitions](docs/ethernet-port.md)
- [Sensor associations](docs/ethernet-port-associations.md)
- [Active port graphics and overrides](docs/ethernet-port-graphics.md)
- [YAML examples](examples/ethernet-ports.yaml) and [JetStream associations](examples/jetstream-ports.yaml)
