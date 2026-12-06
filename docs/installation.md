# Development installation

This is source for initial repository review, not an upgrade archive for an existing installation. Use a fresh test environment or back up the existing registry and configuration. Never replace a live registry JSON with an example.

1. Copy `custom_components/ethernet_registry/` into `/config/custom_components/ethernet_registry/` and the completed frontend JS modules into `/config/www/`. Copy `rackcardstudio-icons.js` alongside the Cluster Card; it is imported automatically and does not need a separate resource entry.
2. For a fresh registry only, copy `examples/ethernet_registry_example.yaml` to `/config/ethernet_registry_example.yaml` and merge this configuration into the existing `configuration.yaml` (do not replace the file):

   ```yaml
   ethernet_registry:
     seed_file: ethernet_registry_example.yaml
   ```

3. Restart HA for the Python integration. Existing installations with a registry JSON do not automatically import a replacement seed file. Do not delete their registry.
4. Register the following JavaScript module resources (existing higher cache versions should not be decreased):

   - `/local/ethernet-port-translations.js?v=1.3`
   - `/local/ethernet-port-popup.js?v=1.5`
   - `/local/ethernet-port.js?v=2.0.1`
   - `/local/ethernet-network-cluster.js?v=1.3`
   - `/local/ethernet-passive-port-config.js?v=0.2`
   - `/local/ethernet-vlan-setup.js?v=2.1` (optional VLAN configuration)

5. Use the dashboard example in a YAML dashboard. Active ports render without actual bindings but have unavailable data. Passive icons use the bundled project-local `rackcardstudio:` namespace; the external Custom Icon provider is not required.

The optional graphics palette YAML is supplied unchanged as a reference for the older helper-based configuration. Registry mode uses the embedded default palette. Do not install legacy hardware-specific helpers or backend services simply to display registry-based clusters.
