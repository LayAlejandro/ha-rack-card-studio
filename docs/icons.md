# Icon assets

All 58 individual SVG files belong directly in `icons/`. These files are the authoritative artwork. `custom_components/rackcardstudio/frontend/rackcardstudio-icons.js` v0.9.0 embeds their complete original markup under the project-local `rackcardstudio:` namespace.

- Active RJ45 and SFP: four SVGs, above/below.
- Passive RJ45, SFP, DB9, USB-A, USB Mini-B and USB Micro-B: twelve SVGs, above/below.
- USB-C: one symmetrical `connector-usb-c.svg` for both orientations.

The Cluster Card imports the bundle as a relative JavaScript module. Its passive renderer and the shared configuration preview look up names such as `rackcardstudio:connector-rj45-above` and `rackcardstudio:connector-usb-c`. The SVGs render inline in the card, preserving the independent `--connector-outline` and `--connector-bg` CSS variables. Active ports retain their existing embedded rendering unchanged.

The namespace belongs to RackCardStudio's renderer, not HA's native `ha-icon` registry. These names cannot yet be used as native HA icon attributes in unrelated cards. The full SVG rendering avoids dropping multi-color zones, transforms or overlay elements. No external Custom Icon provider is needed for the bundled passive graphics. No separate resource registration is required for the bundle because the Cluster Card imports it directly.

The remaining 41 SVGs cover rack posts, mounting ears, screws, lag bolts, cabinet supports, brush/slot cable managers and vented panel tiles, KVM, storage drawers and D-Ring managers. See [Rack and Unit graphics](rack-graphics.md) for actual previews and CSS zones.

When changing artwork, preserve the original SVG source and rebuild the bundle from the entire `icons/` directory. Increment the bundle version and the version in every importing module, and increment the Cluster Card resource version.
