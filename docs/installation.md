# Installation

Requires Home Assistant 2026.12 or later.

## Registry

1. Copy `custom_components/rackcardstudio/` into `/config/custom_components/rackcardstudio/`.
2. Add the following top-level entry to the existing `/config/configuration.yaml`:

   ```yaml
   rackcardstudio:
   ```

3. Restart Home Assistant to register the integration's actions. The persistent registry is `/config/rackcardstudio_registry.json`.
4. Open **Tools → Actions**. Use `rackcardstudio.create` or `rackcardstudio.import` to create Ethernet Port Definitions, clusters, panels, Units and Racks. See [registry operations](registry/operations.md).

## Dashboard resources

Copy these files into `/config/www/`. Add the following seven as JavaScript module resources:

| Resource | Version |
|---|---|
| `/local/rackcardstudio-translations.js?v=2.0.0` | 2.0.0 |
| `/local/ethernet-port-popup.js?v=1.7` | 1.7 |
| `/local/ethernet-port.js?v=2.4` | 2.4 |
| `/local/ethernet-network-cluster.js?v=1.9` | 1.9 |
| `/local/rackcardstudio-panel.js?v=0.3.0` | 0.3.0 |
| `/local/rackcardstudio-unit.js?v=0.3.0` | 0.3.0 |
| `/local/rackcardstudio-rack.js?v=0.3.0` | 0.3.0 |

The cards import their required shared modules automatically; copy them alongside the resource files without adding separate resource entries:

- `rackcardstudio-icons.js` (0.4.0)
- `rackcardstudio-registry.js` (0.3.0)
- `rackcardstudio-cluster-config.js` (0.4.0)

Copy the entire `www/translations/` directory into `/config/www/translations/` so the shared module can load its JSON catalogs. See [language preferences](translations.md).

Copy `rackcardstudio-placeholder.svg` to `/config/www/` for portable media placeholders.

Refresh the browser after adding or changing JavaScript resource URLs. Generic active and passive ports do not require hardware integrations. The SVG bundle supplies the project's `rackcardstudio:` namespace internally; no separate Custom Icon integration is needed.

## First cluster

Import the [four example cluster definitions](../examples/cluster-registry.yaml) through **Tools → Actions**. Use the returned `cluster_id` values in [the dashboard example](../examples/cluster-cards.yaml). To display active port data, create Ethernet Port Definitions using entity IDs from your own installation and assign them to cluster positions through YAML actions or the cluster configuration popup.

Registry actions and configuration changes require HA administrator access. Authenticated users can view individual cluster, panel, Unit and Rack cards and their configured display metadata; entity-driven values and bindings respect HA entity read permissions. Registry changes through the actions or popup do not require a restart.

## First panel

Import the [three panel definitions](../examples/panel-registry.yaml) through **Tools → Actions**. Use the returned `panel_id` values in the [dashboard example](../examples/panel-cards.yaml). Copy the existing `examples/media/active-port-activity.gif` to `/config/www/rackcardstudio-example.gif` if using the example media source. For custom HA cards, install their own dashboard resources as usual. See [Panel Cards](panel-card.md) for content and geometry.

## First Unit and Rack

Import [the Unit and Rack registry example](../examples/unit-rack-registry.yaml) using Tools → Actions. Substitute the returned IDs in [the dashboard example](../examples/unit-rack-cards.yaml). See [Unit Cards](unit-card.md), [Rack Cards](rack-card.md) and [portable sharing](equipment-library.md).
