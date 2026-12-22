# Installation

Requires Home Assistant 2026.12 or later. RackCardStudio is one integration; no separate dashboard plugin, icon integration or translation installation is needed.

## Install and activate

1. Sign in to Home Assistant as an administrator and open **Settings → Marketplace**. Accept the Marketplace warning if prompted.
2. Search for **RackCardStudio**, open its catalog entry and select **Install**. Review the version and confirm installation.
3. Restart Home Assistant if requested. Complete the integration setup when it opens, or go to **Settings → Devices & services → Add integration** and select **RackCardStudio**.
4. Confirm the setup form. No additional settings or credentials are required. Only one configuration entry is supported.
5. Open **Settings → Tools → Actions** to create component definitions, then add RackCardStudio cards to a dashboard. Follow the [user guide](user-guide.md) for the available workflows.

RackCardStudio reads existing Home Assistant entity states and responds to registry actions and change events. It does not poll equipment. See [live data and graphical updates](technical/live-data.md) for the frontend update lifecycle and source responsibilities. The polling preference in System options is disabled when the configuration entry is created; changing it later does not enable an equipment polling mechanism. Reloading or restarting the integration does not overwrite a user's preference.

For manual installation, copy the supplied `custom_components/rackcardstudio/` folder into `/config/custom_components/`, restart HA, and add the integration as described above. Do not add `rackcardstudio:` to `configuration.yaml`.

## Dashboard resources

With storage-managed resources (the default), RackCardStudio automatically registers its versioned JavaScript module, including a matching `v` query parameter. YAML dashboards can also use storage-managed resources. Do not add duplicate module entries.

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

Install available updates under **Settings → Updates** (or replace the whole integration directory for a manual installation), restart HA, and refresh the browser or Companion App. The versioned resource URL changes on release; YAML-managed installations retain their stable loader URL. The registry remains at `/config/rackcardstudio_registry.json`, outside the integration directory. Back it up with your HA configuration.

To uninstall, remove the integration from **Settings → Devices & services**, then uninstall its repository from Marketplace and restart HA. Removing the config entry deactivates registry actions and removes RackCardStudio's storage-managed dashboard resource; YAML-managed installations must remove the resource entry manually. A restart clears previously registered static routes and loaded browser modules. User equipment definitions are retained. Removing the software does not delete your registry.

## Access and display

Do not put passwords, API tokens, credentials or other secrets in equipment names, descriptions, table markup, embedded cards, media URLs or other configurations. Such metadata can be visible to authenticated dashboard users; any inclusion is at your own risk. Use HA's permission and secret-management mechanisms instead. Ordinary registry exports are not sanitized; review portable exports before sharing.

RackCardStudio uses fixed equipment dimensions. The dashboard scrolls horizontally when needed and vertically for tall racks. This also applies in the HA Companion App; no automatic graphic scaling is performed. Embedded custom HA cards still need their own installed resources. See [language preferences](technical/translations.md) and [registry operations](technical/registry-operations.md).


Continue with the [user guide](user-guide.md) after activation.
