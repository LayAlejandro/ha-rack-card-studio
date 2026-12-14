# Portable equipment definitions and community library

RackCardStudio is for residential networking and homelabs. The intended community library is a collection of reusable visual equipment representations, not a second operational registry or an enterprise equipment database. Contributors can share portable Unit YAML through an Equipment Library category in GitHub Discussions when community access is available. GitHub provides hosting, search and comments; maintainers can moderate submissions. No manufacturer database, external catalog or GitHub account connection is needed in Home Assistant.

## Export a Unit

Use the administrator action in Tools → Actions:

```yaml
action: rackcardstudio.export_unit
data:
  id: unit_equip_1
```

The response contains `yaml` (a list of component definitions) and the source registry `revision`. Copy only the YAML for sharing. The export includes exactly one Unit and its dependent Clusters, Panels and custom Ethernet Port Definitions; shared dependencies are included once. Generic Ethernet references retain their reserved IDs. Other references become portable aliases. Layout, sizes, static colors, numbering, orientations, external information-area geometry and mounting selections are retained. Generic names replace local names. Descriptions, VLAN names and assignments, entity and attribute bindings, labels containing user data, private URLs and local media sources are not copied. Arbitrary HTML/CSS, embedded HA card configuration and media sources are replaced with safe placeholders preserving their allocated rectangles; static custom content is not automatically deemed safe. The media placeholder is bundled as `/rackcardstudio/assets/rackcardstudio-placeholder.svg`.

Review the exported YAML and any manually added content or screenshots before posting. Do not publish private information, credentials, network identifiers, copyrighted images without permission or installation-specific bindings. Ordinary registry `export` is a separate operation and is not privacy filtered.

## Import a Unit

Copy the portable YAML list into the `yaml` field (or provide its parsed list as `items`):

```yaml
action: rackcardstudio.import_unit
data:
  request_id: import-shared-cover-01
  items:
    - category: units
      type: blank
      alias: unit_1
      record:
        unit_name: Shared Unit 1
        unit_size: 2
        blank_style: vented
```

See [portable equipment example](../examples/portable-unit.yaml) for a complete dependency bundle. The registry requires a closed bundle with one Unit and only its dependencies; aliases are resolved and new local IDs allocated in one transaction. Names are made unique automatically when imported again. A new request ID creates a new instance; an identical retry with the same ID returns the original receipt. No rack is created or modified. Review community YAML before import, particularly manually added HA card configs and media URLs; administrator import is not an execution sandbox for third-party HA cards. Restore your local entity bindings, descriptions and custom panel content afterward. Follow [associating your entities with imported equipment](entity-associations.md#6-associate-your-entities-with-imported-equipment) for the workflow, including querying the new local IDs, updating Ethernet Port Definitions and restoring Panel content.

## Community submission

Use manufacturer and model in the Discussion title. Hardware version, revision and comments are optional. A comment can identify a rear-facing representation; there is no front/rear relationship in the registry. Include the portable YAML and optionally a screenshot with private information removed. Other users can search for the model and import the definition. Contributions are community examples, not automatically verified hardware specifications.
