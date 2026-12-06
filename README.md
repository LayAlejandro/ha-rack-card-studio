# RackCardStudio for Home Assistant

Network & infrastructure management cards for Home Assistant.

Modular, hardware-independent visualization, monitoring and management of physical equipment. Current development uses YAML and a persistent registry. The graphical creation interface is deferred until the component designs are complete.

## Initial development snapshot

- Active RJ45 and SFP port graphics and configurable status colors.
- Network Cluster Card for active switch ports, patch panels and console connectors.
- Passive port color and information configuration, bilingual labels, and registry dependencies.
- Generic YAML examples with no real entity bindings.

The parent Network Switch Card and Switch Indicators Card are intentionally excluded while their designs remain in development. The shared backend retains its current capabilities for compatibility.

## Icons

All 17 original SVG sources belong in `icons/`. `www/rackcardstudio-icons.js` provides the project-local `rackcardstudio:` namespace and full SVG markup. The cluster and passive preview use this bundle directly, preserving independent outline and background colors without the external Custom Icon integration. Active ports retain their existing embedded graphics. USB-C uses one symmetrical asset. This is not a native `ha-icon` provider. See [icon notes](docs/icons.md).

## Getting started

See [installation](docs/installation.md) and [configuration](docs/configuration.md). This is an initial private development snapshot, not a finished installable Marketplace release. Reference HA version: 2026.12. No live test of this repository snapshot has been performed.
