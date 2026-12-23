# RackCardStudio

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/branding/dark_logo@2x.png">
  <img alt="RackCardStudio" src="docs/branding/logo@2x.png">
</picture>

RackCardStudio provides modular, hardware-independent visualization, monitoring and interaction with physical equipment in standard 19-inch racks for home users and homelab operators. Build recognizable equipment representations using Ethernet Port Definitions, Cluster Cards, Panel Cards and Unit Cards, then arrange them in a Rack Card. Use existing Home Assistant entities for live information and controls, or create static equipment layouts without entity associations.

## Capabilities

- Active RJ45 and SFP graphics with independent color zones, indicators and live readings.
- Switch, patch panel, console and custom Cluster Cards.
- Freely dimensioned, nestable Panels for tables, media, embedded Home Assistant cards and custom layouts.
- Interactive Panel actions and PST display-state selection.
- Equipment, shelf, blank, cable management, KVM and storage drawer Units with fixed physical proportions.
- Six Rack styles with mounting hardware and 1–42U capacity.
- Local definition backups and portable Panel, Cluster and Unit packages for sharing equipment representations.

![Example 6U rack](examples/media/rack-example.png)

The entity readings and embedded Home Assistant card in this example are simulated.

## Getting started

Requires Home Assistant 2026.12 or later.

- [Installation](docs/installation.md): prerequisites, setup and removal.
- [User guide](docs/user-guide.md): create and arrange components, connect live readings and share equipment.
- [Technical reference](docs/technical-reference.md): complete functional specifications, organized by component and interface.
- [Equipment library](docs/equipment-library.md): portable component packages and contributions.
- [Limitations and considerations](docs/limitations.md): requirements for correct display, privacy and supported usage.

## AI-assisted usage

The [AI reference](docs/ai-reference.md) provides a structured, self-contained description of the supported configuration and behavior for AI-assisted RackCardStudio usage. It is independent of AI provider or model; the [AI documentation index](llms.txt) links to the relevant usage resources.

## Visual examples

- [Ethernet Ports](examples/ethernet-ports.md)
- [Status Indicators](examples/status-indicators.md)
- [Cluster Cards](examples/clusters.md)
- [Panel Cards](examples/panels.md)
- [Unit Cards](examples/units.md)
- [Rack Cards](examples/racks.md)

## Developer utilities

Optional [developer tools, help and support](tools/README.md) guide equipment discovery, Home Assistant entity development and controlled polling. The [SNMP Equipment Walkthrough](tools/snmp-walkthrough/README.md) provides type-specific resumable read-only discovery and local MIB analysis; the [JSON-to-text converter](tools/snmp-json-to-text/README.md) creates readable reports. The resources include [equipment reference examples](tools/examples/README.md). They are independent of the Home Assistant integration, process results locally and do not upload anything. Sharing results with GitHub is optional.

For AI-assisted use of the standalone tools, see the [SNMP walkthrough AI reference](tools/snmp-walkthrough/ai-reference.md) and [JSON-to-text AI reference](tools/snmp-json-to-text/ai-reference.md).

## Community

See [contributing](CONTRIBUTING.md) for sharing equipment representations and [the project roadmap](docs/roadmap.md) for planned functionality and community recommendations.

## License and funding

Software: [GNU GPLv3](LICENSE). Original SVG artwork: [CC BY 4.0](media/LICENSE.md), including embedded copies. Contributions must be compatible with these licenses.

RackCardStudio is free software. If you would like to support development, [Buy Me a Coffee](https://buymeacoffee.com/thebigogre). Donations are entirely voluntary. There are no paid features or mandatory fees.

<sub>This integration is being developed with AI assistance.</sub>
