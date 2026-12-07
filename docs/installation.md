# Installation

## Registry and Ethernet Port Definitions

1. Copy the complete `custom_components/rackcardstudio/` directory into `/config/custom_components/rackcardstudio/`.
2. Add this top-level entry to the existing `/config/configuration.yaml`:

   ```yaml
   rackcardstudio:
   ```

3. Restart Home Assistant to register the integration's actions. The registry is stored at `/config/rackcardstudio_registry.json`; there is no separate component-definition YAML file.
4. Open **Tools → Actions** and run `rackcardstudio.query` with `category: ethernet_ports`. Use `rackcardstudio.create` or `rackcardstudio.import` to define hardware ports; see [operations](registry/operations.md) and [Ethernet Port Definitions](ethernet-port.md).
5. Copy the renderer, popup and translation modules into `/config/www/`. Set their dashboard JavaScript module resource versions to `2.1`, `1.6` and `1.4` respectively; refresh the browser after changing the URLs.

## Existing network cluster configurations

The `ethernet_registry` integration supports the original cluster configuration format. Its installation and resource list are below.

1. Copy `custom_components/ethernet_registry/` into `/config/custom_components/ethernet_registry/` and the completed frontend JS modules into `/config/www/`. Copy `rackcardstudio-icons.js` alongside the Cluster Card; it is imported automatically and does not need a separate resource entry.
2. For a fresh registry only, copy `examples/ethernet_registry_example.yaml` to `/config/ethernet_registry_example.yaml` and merge this configuration into the existing `configuration.yaml` (do not replace the file):

   ```yaml
   ethernet_registry:
     seed_file: ethernet_registry_example.yaml
   ```

3. Restart HA for the Python integration. Existing installations with a registry JSON do not automatically import a replacement seed file. Do not delete their registry.
4. Register the following JavaScript module resources (existing higher cache versions should not be decreased):

   - `/local/ethernet-port-translations.js?v=1.4`
   - `/local/ethernet-port-popup.js?v=1.6`
   - `/local/ethernet-port.js?v=2.1`
   - `/local/ethernet-network-cluster.js?v=1.3`
   - `/local/ethernet-passive-port-config.js?v=0.2`
   - `/local/ethernet-vlan-setup.js?v=2.1` (optional VLAN configuration)

5. Use the dashboard example in a YAML dashboard. Active ports render without actual bindings but have unavailable data. Passive icons use the bundled project-local `rackcardstudio:` namespace; the external Custom Icon provider is not required.

The optional graphics palette YAML is supplied unchanged as a reference for the older helper-based configuration. Registry mode uses the embedded default palette. Do not install legacy hardware-specific helpers or backend services simply to display registry-based clusters.
