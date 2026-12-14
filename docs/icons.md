# Icon assets

All 78 individual SVG files belong directly in `icons/`. These files are the authoritative artwork. `custom_components/rackcardstudio/frontend/rackcardstudio-icons.js` v0.9.3 embeds their complete original markup under the project-local `rackcardstudio:` namespace.

- RJ45 and SFP: four integrated-indicator SVGs and four status-free SVGs, above/below.
- Passive connector artwork: twelve original SVGs for RJ45, SFP, DB9, USB-A, USB Mini-B and USB Micro-B, above/below. The passive RJ45 and SFP renderer uses the status-free Ethernet graphics.
- USB-C: one symmetrical `connector-usb-c.svg` for both orientations.
- Generic status indicators: sixteen SVGs in four sizes (small, standard, large and xlarge), with rectangular, circular and 1 px or 2 px bordered circular forms.

The Cluster Card imports the bundle directly. Active and passive Ethernet ports use `ethernet-port-{above,below}` or `ethernet-sfp-{above,below}` with the `-no-status` suffix for status-free rendering. Passive RJ45/SFP map the configured `outline` to the housing and jack outlines and `bg` to the jack background. Other passive connectors use `--connector-outline` and `--connector-bg`. Generic indicators use `--generic-status-color` and `--generic-status-border-color` (bordered circles only). The Cluster Card associates an external indicator with an existing port color zone and its blink behavior. See [indicator examples](../examples/status-indicators.md).

The namespace belongs to RackCardStudio's renderer, not HA's native `ha-icon` registry. These names cannot be used as native HA icon attributes in unrelated cards. The full SVG rendering avoids dropping multi-color zones, transforms or overlay elements. No external Custom Icon provider is needed for the bundled passive graphics. No separate resource registration is required for the bundle because the Cluster Card imports it directly.

The remaining 41 SVGs cover rack posts, mounting ears, screws, lag bolts, cabinet supports, brush/slot cable managers and vented panel tiles, KVM, storage drawers and D-Ring managers. See [Rack and Unit graphics](rack-graphics.md) for actual previews and CSS zones.

When changing artwork, preserve the original SVG source and rebuild the bundle from the entire `icons/` directory. Use the shared release version defined by the integration manifest and versioned frontend resource.
