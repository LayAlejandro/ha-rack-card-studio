# Installation

Requires Home Assistant 2026.12 or later. RackCardStudio is one integration; no separate dashboard plugin, icon integration or translation installation is needed.

## Install and activate

Install RackCardStudio through **Settings → Marketplace**. If RackCardStudio is not listed in the catalog, use **Add from link** with `https://github.com/LayAlejandro/ha-rack-card-studio` while the repository is public. Restart if HA requests it, then add **RackCardStudio** under **Settings → Devices & services → Add integration**. Confirm the setup form. One instance per HA installation is supported; no credentials, external account or language setting is needed.

For preview releases, enable the disabled **Pre-release** entity on RackCardStudio's Marketplace device page under **Settings → Devices & services → Marketplace**, then turn on its switch. Without an eligible regular release, Marketplace may show a commit identifier instead of a version. Select the published tag using **Install another version** if needed. The integration's packaged light and dark brand images are available after installation; the pre-installation catalog icon depends on catalog inclusion.

For manual installation, copy the supplied `custom_components/rackcardstudio/` folder into `/config/custom_components/`, restart HA, and add the integration as described above. Do not add `rackcardstudio:` to `configuration.yaml`.

## Dashboard resources

With storage-managed resources (the default), RackCardStudio automatically registers its versioned JavaScript module. YAML dashboards can also use storage-managed resources. Do not add duplicate module entries.

If you explicitly set `lovelace.resource_mode: yaml`, add the following single entry to your existing `lovelace.resources` list (merge with your other resources; do not replace them):

```yaml
lovelace:
  resource_mode: yaml
  resources:
    - url: /rackcardstudio/loader.js
      type: module
```

Reload dashboard resources and refresh the dashboard. The stable loader points to the current versioned module directory. YAML resources are never rewritten by the integration. The integration serves only its shipped frontend assets, not your registry or configuration directory. All modules and catalogs are installed together.

## Updates and removal

Update the integration through Marketplace (or replace its whole integration directory for a manual installation), restart HA, and refresh the browser or Companion App. The versioned resource URL changes on release; YAML-managed installations retain their stable loader URL. The registry remains at `/config/rackcardstudio_registry.json`, outside the integration directory. Back it up with your HA configuration.

Removing the config entry deactivates registry actions and removes RackCardStudio's storage-managed dashboard resource; YAML-managed installations must remove the resource entry manually. A restart clears previously registered static routes and loaded browser modules. User equipment definitions are retained. Removing the software does not delete your registry.

## Privacy and display

Do not put passwords, API tokens, credentials or other secrets in equipment names, descriptions, table markup, embedded cards, media URLs or other configurations. Such metadata can be visible to authenticated dashboard users; any inclusion is at your own risk. Use HA's permission and secret-management mechanisms instead. Ordinary registry exports are not sanitized; review portable exports before sharing.

RackCardStudio uses fixed equipment dimensions. The dashboard scrolls horizontally when needed and vertically for tall racks. This also applies in the HA Companion App; no automatic graphic scaling is performed. Embedded custom HA cards still need their own installed resources. See [language preferences](translations.md) and [registry operations](registry/operations.md).

## First cluster

Import the [four example cluster definitions](../examples/cluster-registry.yaml) through **Tools → Actions**. Use the returned `cluster_id` values in [the dashboard example](../examples/cluster-cards.yaml). To display active port data, create Ethernet Port Definitions using entity IDs from your own installation and assign them to cluster positions through YAML actions or the cluster configuration popup.

Registry actions and configuration changes require HA administrator access. Authenticated users can view individual cluster, panel, Unit and Rack cards and their configured display metadata; entity-driven values and bindings respect HA entity read permissions. Registry changes through the actions or popup do not require a restart.

## First panel

Import the [three panel definitions](../examples/panel-registry.yaml) through **Tools → Actions**. Use the returned `panel_id` values in the [dashboard example](../examples/panel-cards.yaml). The example media is bundled and served automatically. For custom HA cards, install their own dashboard resources as usual. See [Panel Cards](panel-card.md) for content and geometry.

## First Unit and Rack

Import [the Unit and Rack registry example](../examples/unit-rack-registry.yaml) using Tools → Actions. Substitute the returned IDs in [the dashboard example](../examples/unit-rack-cards.yaml). See [Unit Cards](unit-card.md), [Rack Cards](rack-card.md) and [portable sharing](equipment-library.md).
