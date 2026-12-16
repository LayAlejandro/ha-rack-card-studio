# JavaScript components and color configuration

All frontend modules ship within `custom_components/rackcardstudio/frontend/`. The manifest is the release authority; the versioned HTTP path scopes every relative import to the same release. `rackcardstudio.js` is the only storage-managed dashboard resource. `loader.js` is the stable entry point for YAML-managed resources.

| File | Version | Responsibility |
|---|---|---|
| `ethernet-port.js` | Current | Active RJ45/SFP SVG renderer, runtime state model, CSS zones, speed/activity and PoE animation, Registry definition adapter and independent zone overrides. |
| `ethernet-port-popup.js` | Current | Port information dialogs, groups/tabs and shared popup rendering. |
| `rackcardstudio-translations.js` | Current | Shared BCP 47 language resolution and translation catalogs. |
| `ethernet-network-cluster.js` | Current | Independent active and passive cluster layout, port rendering, numbering, descriptions and interactions. |
| `rackcardstudio-cluster-config.js` | Current | Shared compact Per Cluster and Per Port configuration popup. |
| `rackcardstudio-registry.js` | Current | Shared registry actions, scoped component views and revision subscriptions. |
| `rackcardstudio-icons.js` | Current | All 78 native SVGs, project-local rackcardstudio: lookup; full SVG markup preserves CSS variables. |
| `rackcardstudio-panel.js` | Current | Free-size table, HA card, media and custom panels with fixed component rectangles and live registry updates. |
| `rackcardstudio-unit.js` | Current | Fixed equipment composition, ears, shelf, blank, cable, KVM and drawer graphics. |
| `rackcardstudio-rack.js` | Current | Rack frame, posts, placements, mounting hardware and inherited BG. |

See [Rack and Unit graphics](rack-graphics.md) for the physical graphics color mapping. Cluster and Panel backgrounds default to black; explicit transparency inherits the rack BG when mounted.

## Active port graphics and color zones

Active graphics are rendered by `ethernet-port.js` using the eight embedded Ethernet SVGs. A registry-backed card supplies actual sensor bindings, VLAN definitions, orientation and medium. The default palette is embedded in the module; the older helper-based mode can instead use the optional `examples/ethernet_port_graphics.yaml` sensor palette. Do not treat that optional YAML as a required registry-mode dependency.

| CSS variable | Meaning | Unused / inactive behavior |
|---|---|---|
| `--ethernet-outer-outline` | Overall health in registry mode | Neutral gray when unknown |
| `--ethernet-jack-outline` | Administrative state | Unknown gray; disabled dark gray |
| `--ethernet-port-bg` | VLAN/PVID | Default #CCCCCC if no assigned color |
| `--ethernet-jack-bg` | Flow control when configured | White if disabled, light gray if unknown |
| `--ethernet-alternate-status` | RJ45 PoE class/delivery; SFP optical state | Gray/idle/disabled depending on readings |
| `--ethernet-link-status` | Link speed/activity | Gray/idle/disabled depending on readings |
| `--ethernet-trunk-status` | Tagged VLAN symbol | Matches port-bg when not tagged |
| `--ethernet-pill-bg` | LAG/LACP badge | Matches jack-bg with no membership |
| `--ethernet-pill-text` | LAG/LACP text | Matches jack-bg with no membership |

“Unused” is a graphical description, not a single operational state. An unbound, disabled or enabled-but-disconnected port can have different colors. The outer outline and status lights follow the actual runtime model; the trunk symbol and empty LAG badge blend into their matching background. The visual examples isolate individual zones for comparison. The pill background and pill text are isolated separately; the text example keeps a dark badge in both columns. Demo colors are illustrative, not additional runtime palette definitions.

### Current embedded runtime palette

#### Health

| Value | Color |
|---|---|
| unknown | `#999999` |
| disabled | `#666666` |
| idle | `#CCCC99` |
| healthy | `#00FF66` |
| warning | `#FFCC00` |
| fault | `#FF0000` |

#### Administrative status

| Value | Color |
|---|---|
| unknown | `#999999` |
| disabled | `#666666` |
| enabled | `#00FF66` |
| warning | `#FFCC00` |
| fault | `#FF0000` |

#### Flow control

| Value | Color |
|---|---|
| unknown | `#CCCCCC` |
| disabled | `#FFFFFF` |
| enabled | `#99CCFF` |

#### Link speed (Mbps)

| Value | Color |
|---|---|
| 10 | `#FFFFFF` |
| 100 | `#FF9900` |
| 1000 | `#00FF66` |
| 2500 | `#0033FF` |
| 5000 | `#9900FF` |
| 10000 | `#00CCCC` |
| 25000 | `#FFFF00` |
| 40000 | `#FF3399` |
| 100000 | `#00FFFF` |
| 400000 | `#3333CC` |

#### PoE class (registry mode)

| Value | Color |
|---|---|
| 0 | `#FFFF99` |
| 1 | `#CCFFCC` |
| 2 | `#FFFF00` |
| 3 | `#CCFF33` |
| 4 | `#FFCC00` |
| 5 | `#FF9900` |
| 6 | `#FF6600` |
| 7 | `#FF0000` |
| 8 | `#CC0033` |

#### PoE standard/status (legacy mode)

| Value | Color |
|---|---|
| unknown | `#999999` |
| disabled | `#666666` |
| idle | `#CCCC99` |
| af | `#FFCC00` |
| at | `#FF9900` |
| bt3 | `#FF6600` |
| bt4 | `#FF3300` |
| fault | `#FF0000` |

Tagged VLAN marker: `#003366`. In registry mode, connected copper PoE delivery uses the reported PoE class, rather than the legacy standard palette. SFP optical status uses health colors and reported alarms/loss/faults. The runtime suppresses link/alternate animations when appropriate for disabled/disconnected ports; animation timing uses available utilization or PoE percentage data. VLAN colors come from the device registry. See the schema for the available assigned-color palette.

## Passive connectors

The full SVG markup in `rackcardstudio-icons.js` is looked up by the project-local `rackcardstudio:` namespace. The cluster renderer sets `--connector-outline` (default `#666666`) and `--connector-bg` (default `#FFFFFF`) independently. The configuration popup changes these properties and the optional plain-text information for each existing passive port, stored in its cluster registry record. USB-C uses the same symmetrical SVG for either orientation. The namespace is internal to RackCardStudio, not registered as a native HA icon provider.

See [Ethernet Port Definitions](ethernet-port.md) and [zone overrides](ethernet-port-graphics.md) for the registry-based configuration API.

See [language preferences and translation contributions](translations.md) for automatic selection, optional user helpers and regional fallback.
