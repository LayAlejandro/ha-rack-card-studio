# Installation

## Registry

1. Copy `custom_components/rackcardstudio/` into `/config/custom_components/rackcardstudio/`.
2. Add the following top-level entry to the existing `/config/configuration.yaml`:

   ```yaml
   rackcardstudio:
   ```

3. Restart Home Assistant to register the integration's actions. The persistent registry is `/config/rackcardstudio_registry.json`.
4. Open **Tools → Actions**. Use `rackcardstudio.create` or `rackcardstudio.import` to create Ethernet Port Definitions and clusters. See [registry operations](registry/operations.md).

## Dashboard resources

Copy these files into `/config/www/`. Add the first four as JavaScript module resources:

| Resource | Version |
|---|---|
| `/local/ethernet-port-translations.js?v=1.6` | 1.6 |
| `/local/ethernet-port-popup.js?v=1.6` | 1.6 |
| `/local/ethernet-port.js?v=2.2` | 2.2 |
| `/local/ethernet-network-cluster.js?v=1.5` | 1.5 |

The Cluster Card imports these three modules automatically; copy them alongside the resource files without adding separate resource entries:

- `rackcardstudio-icons.js` (0.2.0)
- `rackcardstudio-registry.js` (0.1.0)
- `rackcardstudio-cluster-config.js` (0.2.0)

Refresh the browser after adding or changing JavaScript resource URLs. Generic active and passive ports do not require hardware integrations. The SVG bundle supplies the project's `rackcardstudio:` namespace internally; no separate Custom Icon integration is needed.

## First cluster

Import the [four example cluster definitions](../examples/cluster-registry.yaml) through **Tools → Actions**. Use the returned `cluster_id` values in [the dashboard example](../examples/cluster-cards.yaml). To display active port data, create Ethernet Port Definitions using entity IDs from your own installation and assign them to cluster positions through YAML actions or the cluster configuration popup.

Registry actions and configuration changes require HA administrator access. Authenticated users can view individual cluster cards and their configured display metadata; entity-driven values and bindings respect HA entity read permissions. Registry changes through the actions or popup do not require a restart.
