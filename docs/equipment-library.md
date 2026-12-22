# Equipment and component library

RackCardStudio ships only standardized graphics and generic predefined layouts. Shared equipment definitions are separate from the integration and may be developed, distributed and documented independently. Users should obtain only the components they actually need. This page is the [library index](https://github.com/LayAlejandro/ha-rack-card-studio/blob/main/docs/equipment-library.md); new community links can be added here without changing integration code. The downloadable community collection is not part of the integration.

Portable Panel, Cluster and Unit definitions can be shared with descriptive YAML filenames and a `manifest.txt` in a normal ZIP archive. Keep model-specific logos, images, styles and scripts together with that equipment's definition in a flat directory. The manifest can list dependencies (integrations, custom cards, icon libraries), included assets, appearance variants, authorship, license and instructions. Documentation can be as detailed as the contributor provides. The integration does not automatically install packages or dependencies. See [backup and portable export](technical/backup-export.md) and [contributing](../CONTRIBUTING.md). Review all files for private information and untrusted code.

## Package layout and installation

Use a descriptive model-specific flat package directory, with a portable definition YAML, `manifest.txt`, documentation and the assets it references. Use a lowercase ASCII package slug containing letters, numbers and hyphens. Store the package's runtime images, stylesheets and JavaScript files together in `/config/www/rackcardstudio/equipment/<package-slug>/` and reference them as `/local/rackcardstudio/equipment/<package-slug>/<filename>`. This is a library convention, not a required registry path. HA serves `/local/` from `/config/www/`; these files must remain available while the equipment is displayed. Never place user equipment assets in the integration's `custom_components` directory.

- Import the YAML through `rackcardstudio.import_component` (or `import_unit` for a Unit bundle). It creates registry definitions and allocates local IDs. The source YAML is not a permanent HA configuration file.
- Keep the runtime assets in their declared location. Read the manifest for dependencies, exact filenames and required setup; do not copy previews or documentation into the runtime directory.
- Assign local entity references, VLAN configuration, port descriptions and rack placement. The portable definition and local installation share the same physical geometry and assets. Conditional rule lists in indicators and Ethernet zones retain their logic, but the entity references must be supplied locally. A table's binding map must be restored locally. Optional source-integration-specific association instructions can be distributed separately; equipment is not required to create new sensors or poll the source.
- Back up the registry and runtime assets separately; the registry backup does not contain external asset bytes. When uninstalling an equipment package, remove unreferenced definitions and their associated files only after verifying no other definition references them. Review free text, card configurations and scripts before distributing.

## Library index

Community equipment and reusable component links can be added here independently of the integration. Integration-owned [examples](../README.md#visual-examples) document generic functionality, not specific manufacturer packages.
