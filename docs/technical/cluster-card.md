# Cluster Card

A Cluster Card represents an independent physical group of ports or positioned Panels. Switch clusters display active RJ45 or SFP graphics driven by Ethernet Port Definitions. Patch panels display status-free passive RJ45 connectors. Console clusters display passive connectors, with an individual connector type at each occupied position. Clusters own their appearance, numbering, descriptions, port assignments and passive connector settings. They can be displayed independently or placed within a Unit Card.

## Create and display

Open Home Assistant **Settings → Tools → Actions**. Create a cluster using the registry action below, or import the four [example definitions](../../examples/cluster-registry.yaml).

```yaml
action: rackcardstudio.create
data:
  request_id: example-cluster-1
  items:
    - category: clusters
      type: swi
      record:
        cluster_name: Left RJ45 for Example Switch
        port_type: rj45
        rows: 2
        columns: 6
        show_port_numbers: true
```

The registry generates `cluster_id` and returns it in `results`. Use the returned identifier in the dashboard YAML:

```yaml
type: custom:rackcardstudio-cluster
cluster_id: cid_swi_1
language: auto
```

| Dashboard key | Default | Accepted values |
|---|---|---|
| `type` | Required | `custom:rackcardstudio-cluster` (the `custom:ethernet-network-cluster` tag is also registered for this renderer) |
| `cluster_id` | Required | Existing canonical cluster ID: `cid_swi_N`, `cid_pp_N`, `cid_con_N`, `cid_custom_N`, where `N` is a positive integer without leading zeros. |
| `language` | `auto` | Any BCP 47 language tag or `auto` |
| `reserve_number_rows` | `[]` | Console only: list containing `1`, `2`, or both, to reserve empty number-label space for visual alignment while `show_port_numbers` is `false`. Use only existing Console row numbers, without duplicates. If the extra space would exceed the fixed Cluster height or overlap a positioned Panel without custom CSS, the dashboard displays a configuration error instead of clipping content. |

The card uses the registry definition, not a separate persistent YAML file. Dashboard YAML only selects the definition and presentation language. See [registry operations](registry-operations.md) for create, import, update, replace, delete, query and export.

## Types and dimensions

`type` in the registry action selects the cluster category's type code. The registry stores the same code as `cluster_type`; supplying a conflicting `cluster_type` in `record` is invalid.

| Type code | Physical representation | Accepted `port_type` values | Default `port_type` | `rows` | `columns` |
|---|---|---|---|---|---|
| `swi` | Active RJ45 switch cluster | `rj45` | `rj45` | 1–2 | 1–16 |
| `swi` | Active SFP switch cluster | `sfp` | `rj45` | 1–2 | 1–8 |
| `pp` | Passive patch panel | `rj45` | `rj45` | 1–2 | 1–24 |
| `con` | Passive console | `rj45`, `sfp`, `db9`, `db9-with-screws`, `usb-a`, `usb-c`, `usb-mini-b`, `usb-micro-b` | `rj45` | 1–2 | 1–2 |

For a console, `port_type` is the default connector type for new occupied positions. Its individual positions may use different connector types. A switch cluster has one active port type throughout. A patch panel uses passive RJ45 only. Defaults for `rows` and `columns` are both `1` in predefined types; custom Clusters use zero columns. Both values are integers. Column limits refer to physical grid positions, not occupied positions.

## Cluster definition parameters

| Key | Default | Accepted values and restrictions |
|---|---|---|
| `cluster_id` | Registry-generated | `cid_swi_N`, `cid_pp_N`, `cid_con_N`, `cid_custom_N`; exclude from creation and edit `record`. |
| `cluster_name` | Required | 3–32 Unicode characters; case-insensitive unique name in `clusters`, with no leading or trailing whitespace. See [validation](validation.md). |
| `cluster_type` | Action `type` | `swi`, `pp`, `con`, `custom`; must match the action type if supplied. |
| `port_type` | `rj45` | `swi`: `rj45`, `sfp`; `pp`: `rj45`; `con`: `rj45`, `sfp`, `db9`, `db9-with-screws`, `usb-a`, `usb-c`, `usb-mini-b`, `usb-micro-b`. |
| `rows` | `1` | Integer 1–2. |
| `columns` | `1` | Integer 1–16 for `swi`/`rj45`; 1–8 for `swi`/`sfp`; 1–24 for `pp`; 1–2 for `con`. |
| `staggering` | `none` | `swi`, `pp`: `none`, `staggered_use`, `staggered_skip`; `con`: `none`. |
| `empty_positions` | `[]` | `con` only; list of unique valid `R##C##` coordinates within the grid. Omit for `swi` and `pp`. At least one occupied position must remain. |
| `start_port` | `1` | Integer 1–999; the final occupied port number must not exceed 999. |
| `step` | `1` | One row: `1`, `2`; two rows: `1`. |
| `numbering` | `vertical` | `vertical`, `horizontal`. |
| `graphic_style` | `integrated` when omitted | Switch clusters: `integrated`, `status_free`. Passive Ethernet connectors always use status-free graphics. |
| `information_areas` | `[]` when omitted | Multiple images or tables per position: above, below and between. See below. |
| `top_graphic` | `above` | `above`, `below`; applies to row 1. |
| `bottom_graphic` | `below` | `above`, `below`; applies to row 2. |
| `show_port_numbers` | `false` | `true`, `false`. |
| `port_number_digits` | `2` | Integer `1`, `2`, `3`; minimum number of displayed digits, using leading zeros. Does not truncate larger numbers. |
| `show_description` | `false` | `true`, `false`. |
| `top_row_order` | `[number, description, graphic]` | Four exact arrays listed below. |
| `bottom_row_order` | `[graphic, description, number]` | Four exact arrays listed below. |
| `show_border` | `true` | `true`, `false`. |
| `border_color` | `#999999` | RGB hexadecimal string `#RRGGBB`, stored uppercase. Quote in YAML. |
| `border_width` | `1` | Integer 0–2 px. |
| `border_radius` | `2` | Integer 0–4 px. |
| `padding_inside` | `2` | Integer 0–5 px between the border and contents. |
| `padding_outside` | `2` | Integer 0–5 px outside the cluster grid. |
| `horizontal_padding_between_ports`, `vertical_padding_between_ports` | `2` each | Independent integer 0–4 px gaps. |
| `unit_size` | `1` | Integer 1–4, matching parent Unit. |
| `perimeter` | `true` | Optional five-pixel perimeter. |
| `panels` | `[]` | Panel placements with `panel_id`, `x`, `y`. |
| `css`, `css_file` | Empty | Optional scoped custom CSS. |
| `background_color` | `#000000` | Six-digit hex or `transparent`; mounted transparent backgrounds inherit Rack BG. |
| `parent_unit_id` | `null` | `null` or an existing compatible Unit ID, `unit_<type>_<number>`. Parent placement is managed by the Unit. |
| `ports` | `{}` on input | Mapping of occupied `R##C##` positions to type-specific port records. Omitted positions receive their defaults. The registry stores every occupied position. |

With `perimeter: true`, the sum of `border_width`, `padding_inside` and `padding_outside` must equal exactly 5 px per side. Predefined Clusters require the stored border and padding values to total 5 px even with `perimeter: false`; disabled perimeters consume no space. When `show_border` is `false`, the renderer adds the configured border width to the effective inside padding; stored values remain unchanged. See [dimensional standards](dimensions.md).

### Row arrangements

Both `top_row_order` and `bottom_row_order` accept these exact arrays:

```yaml
- [number, description, graphic]
- [description, number, graphic]
- [graphic, number, description]
- [graphic, description, number]
```

The order is top to bottom within the port stack. A graphic is always first or last. Hidden numbers or descriptions are omitted when rendering. The editor shows distinct arrangements for the visible elements and retains the stored full order when a field is hidden. In a one-row cluster, only the upper row's orientation and arrangement are used.

### Coordinates, staggering and numbering

Coordinates identify physical grid positions, independent of displayed numbers. `R01C04` is row 1, column 4. `R02C04` is row 2, column 4. Both parts use two digits, including leading zeros.

| `staggering` | Occupied grid positions |
|---|---|
| `none` | All positions except console `empty_positions`. |
| `staggered_use` | Positions where row plus column is even: `R01C01`, `R02C02`, `R01C03`, etc. |
| `staggered_skip` | Positions where row plus column is odd: `R01C02`, `R02C01`, `R01C04`, etc. |

A 2×10 staggered cluster contains 10 occupied ports within 20 physical positions. Empty positions reserve graphical space and receive no number or port record. `vertical` visits columns left to right, upper position before lower position; `horizontal` visits the upper row left to right, then the lower row. Only occupied positions receive successive numbers. One-row `step: 2` skips every second number. For example, starting at `1` with six positions gives `1, 3, 5, 7, 9, 11`. Numbering never determines the registry position or the identity of an Ethernet Port Definition.

### Description display

Port descriptions are plain multiline text. They accept 0–512 Unicode characters, with no leading or trailing whitespace unless empty. LF line breaks are stored as text, not HTML markup. CRLF and CR input is normalized to LF. See [validation](validation.md) for the complete text rules. The cluster label displays the first line only in a native-width column with centered 9 px text, 9 px line height, no wrapping and width-based ellipsis. Each visible label occupies 9 px, with a 1 px gap between adjacent labels or a label and the graphic. The full stored description, including hard line breaks, remains available in the configuration interface and the label tooltip. Extended information is a separate field displayed as multiline plain text in its popup.

### External information areas

Use `information_areas` in a cluster's YAML registry record to place information outside the physical port stacks. Each position accepts multiple tables or images: `above` the upper row, `below` the last row, or `between` two rows. One-row clusters cannot use `between`. Existing row arrangements remain available for any labels not placed in a table. Set `information_areas: []` to remove the areas.

A table spans the cluster's port columns. One-row clusters use one cell per native-width column; two-row clusters use two half-column cells per column in upper/lower order. Empty port positions leave their corresponding cells blank. Table rows are rendered in the supplied order:

| `kind` | Height | Content |
|---|---:|---|
| `number` | 10 px | Calculated port number with the cluster's digit format. |
| `description` | 10 px | First line of the stored port description. |
| `indicator` | Native indicator height | Live SVG status indicator; switch clusters only. |
| `direction` | 10 px | Up arrow for upper-row ports, down arrow for lower-row ports. |

Number and description rows display their information even when the corresponding ordinary stack label is hidden, and replace that label inside the stacks. An indicator row requires `icon` (a `generic-status-*` SVG basename without `.svg`) and `zone` (one of the nine [Ethernet color zones](ethernet-port-graphics.md)). Bordered circles accept an optional six-digit `border_color`; the default is `#666666`. Each indicator uses its port definition's existing colors and blink timing, including reduced-motion preferences. No additional sensor association is required. A table accepts 1–12 rows.

```yaml
port_type: rj45
rows: 2
columns: 8
graphic_style: status_free
numbering: vertical
port_number_digits: 1
information_areas:
  - position: above
    type: table
    rows:
      - kind: number
      - kind: indicator
        icon: generic-status-rectangle-standard
        zone: link-status
      - kind: direction
```

An image area uses `type: image`, an absolute HA media path or HTTP(S) image URL in `source`, and `height` (1–672 px, subject to the containing Cluster’s available height). The image is contained and centered without stretching. Store local media in `/config/www/` and reference it as `/local/...`. Portable exports retain image source references and dimensions; review them before sharing. The information-area options are configured through YAML actions; Per Cluster configuration also exposes the integrated/status-free graphic selection. See [external information examples](../../examples/clusters.md) and [dimensions](dimensions.md).


## Per-port configuration

Every occupied position accepts `description`, default `""`, with the description rules above. Additional fields are defined by the cluster type.

### Active switch (`swi`)

| Key | Default | Accepted values |
|---|---|---|
| `port_id` | `epc_rj45_0` for `rj45`; `epc_sfp_0` for `sfp` | Existing compatible Ethernet Port Definition ID, or the corresponding built-in generic ID. |
| `description` | `""` | Plain multiline text, 0–512 Unicode characters. |

Active clusters use the regular active RJ45/SFP graphics for generic and configured ports. Row orientation controls the above/below graphic. The two generic definitions can be assigned to any number of positions; they require no separate YAML definition. A custom Ethernet Port Definition may appear only once within the same cluster.

**Cross-cluster port reuse is a supported feature.** The same custom Ethernet Port Definition may be assigned to different independent clusters to represent the same physical hardware in multiple dashboard layouts. Each cluster retains its own descriptions, numbering, orientation and appearance. The association and graphics behavior remain defined once in the Ethernet Port Definition. Deleting or changing the type of a referenced Ethernet Port Definition requires first resolving incompatible cluster references.

To use hardware data, create the [Ethernet Port Definition](ethernet-port.md) with actual Home Assistant entity associations through registry YAML actions. Assign its returned ID to an occupied position. The active information popup shows configured associations and reads the current HA entity values. A generic port or a definition without configured information has no active information popup. The renderer uses the parent Unit's VLAN colors when supplied, otherwise the default VLAN background `#CCCCCC`. The cluster does not duplicate or edit hardware associations.

```yaml
ports:
  R01C01:
    port_id: epc_rj45_1
    description: Router
  R02C01:
    port_id: epc_rj45_0
    description: Spare
```

Use an existing port ID or a quoted `@alias` in a bulk import. Port assignments are validated when saving or importing; incompatible media and repeated custom IDs in a single cluster are rejected.

### Patch panel (`pp`)

| Key | Default | Accepted values |
|---|---|---|
| `description` | `""` | Plain multiline text, 0–512 characters. |
| `outline` | `#666666` | RGB hex string `#RRGGBB`, stored uppercase. |
| `bg` | `#FFFFFF` | RGB hex string `#RRGGBB`, stored uppercase. |
| `information` | `""` | Plain multiline text, 0–512 characters, using the same text validation rules. |

Every occupied position uses a status-free passive RJ45 graphic. The row's orientation determines its graphic. `outline` colors the housing and jack outlines, and `bg` colors the jack background. A nonempty `information` value opens an informational popup when tapped, with left-aligned text and preserved line breaks. An empty value does not open a popup. No Ethernet Port Definition is required.

### Console (`con`)

All four patch-panel port fields are available, plus:

| Key | Default | Accepted values |
|---|---|---|
| `connector` | Cluster `port_type` | `rj45`, `sfp`, `db9`, `db9-with-screws`, `usb-a`, `usb-c`, `usb-mini-b`, `usb-micro-b`. |
| `orientation` | Omitted; inherits `top_graphic` or `bottom_graphic` | `above`, `below`; omit to inherit the corresponding row. |

USB-C uses one symmetrical SVG for both orientations. RJ45 and SFP use status-free graphics at 42 and 44 px high respectively. All other passive connectors use the corresponding above/below SVG. Setting a console position to empty removes its record, including connector selection, colors, description and extended information. Reoccupying it creates a new default record. At least one occupied position is required. Empty positions can be selected in the configuration popup using their coordinates.

## Graphical configuration

Administrators can long-press an occupied position to open Cluster Configuration in **Per Port** mode with that coordinate selected. A keyboard user can press Shift+Enter on a focused port. The position selector stays available at the top of Per Port mode. Switch to **Per Cluster** to edit layout and appearance. The popup shows the current cluster ID above the mode selector, and does not display port graphics or hardware sensor association fields.

The active-port selector lists compatible Ethernet Port Definitions by name and ID and excludes custom definitions already assigned elsewhere in the same cluster. Generic definitions remain selectable. For a patch panel, Per Port mode exposes description, outline, background and extended information. For a console, it additionally exposes the empty-position toggle, connector type and orientation.

The popup hides irrelevant fields: border color, width and radius when the border is off; numbering controls when numbers are hidden; lower-row controls for one-row clusters; staggering for consoles; and unavailable arrangement choices. Padding remains available even without a border. Set the independent `perimeter` option through a registry action; it is not a separate toggle in this popup. Hidden valid settings are retained. When both Save and Discard are displayed they share the available width equally; when clean, Save occupies the full width. Navigation with unsaved edits asks whether to Discard or Save, and continues only after the chosen operation succeeds. Clicking X or outside the popup discards unsaved edits. Save writes only the selected configuration screen to the registry.

## Changing dimensions and types

Reducing rows or columns, changing the cluster type or default port type, or removing occupied positions requires confirmation. In YAML actions, put `confirm_destructive: true` on the update or replace item (not inside `record`). The graphical editor asks for confirmation before performing the operation.

```yaml
action: rackcardstudio.update
data:
  request_id: reduce-cluster-1
  items:
    - id: cid_swi_1
      confirm_destructive: true
      record:
        columns: 4
```

With confirmation, removed position records are deleted from the registry, not retained for future expansion. Compatible fields at remaining positions, including per-port PST alternate properties, survive when `ports` is omitted from an update. Incompatible active assignments reset to the corresponding generic port. Passive fields are deleted when converting to an active switch cluster; active assignments are deleted when converting to a passive cluster. Console-only connector and orientation overrides are removed when converting to another cluster type. Reducing a two-row cluster to one row retains the upper row's data. Expanding again creates default records for newly occupied positions. Hidden display settings are not removed merely because a toggle is off. On confirmed conversion to a passive cluster, inherited indicator rows are removed; on confirmed reduction to one row, an inherited between area is removed. Explicit incompatible areas are rejected.

A type change retains the numeric identity, generates the new prefix and updates registry references atomically. For example, `cid_swi_1` becomes `cid_pp_1`. References written in external dashboard YAML must be updated to the returned ID. A conflicting reference blocks the entire change. Use a new `request_id` for each new operation. A supplied `ports` mapping replaces the entire mapping; only occupied positions may be supplied. If a structural update omits `ports`, the registry performs the compatible-data cleanup automatically. `replace` applies defaults to omitted fields and replaces the complete definition. Destructive confirmation is required for both operations.

## Examples

- [Four cluster definitions](../../examples/cluster-registry.yaml): 2×8 RJ45 with vertical numbering and custom border; 1×6 SFP below graphics with skipped numbers; 2×10 staggered patch panel with three-digit numbers and descriptions; bordered vertical console with USB-C above RJ45.
- [Full-width Cluster Examples dashboard](../../examples/cluster-cards.yaml): displays the four imported definitions. Use the actual IDs returned by the import.

The default background is black, with automatic contrasting label text. Explicit colors remain unchanged in a Rack; transparent backgrounds inherit the Rack BG. Parent ownership is derived from Unit placements.

See [language preferences](translations.md) for automatic selection, optional user helpers and regional fallback.

## Custom clusters

A `custom` Cluster (`cid_custom_N`) contains Panels without a predefined port grid. Its width is derived from Panel positions and sizes; its height fills the Unit interior. Custom Clusters have `columns: 0`, empty `ports`, and no information areas. They require nonempty positioned Panel content. All Cluster widths are limited to 1632 px; actual placement must fit the containing Unit. Predefined Clusters can also include positioned Panels. Set `unit_size` (1–4), optional `perimeter`, and `panels`. Use [custom CSS](custom-css.md) to arrange the contents. The Unit accepts Clusters only, not direct Panels. See [example](../../examples/custom-layout.yaml).

## Exact record field specifications

Common fields apply to all types unless overridden below. Required refers to a full definition after the action supplies the type. Conditional requirements and effective defaults are explained above. Derived values are registry-managed. Length means characters or collection entries as applicable. Bounds are inclusive. Patterns require a full match.

### Common record properties

| Field / nested location | Specification |
|---|---|
| `cluster_name` | Type: string; Required: Yes; Format: `"name"` |
| `rows` | Type: integer; Required: No; conditional rules may apply; Default: `1`; Minimum: 1; Maximum: 2 |
| `start_port` | Type: integer; Required: No; conditional rules may apply; Default: `1`; Minimum: 1; Maximum: 999 |
| `step` | Type: integer; Required: No; conditional rules may apply; Default: `1`; Accepted values: `1`, `2` |
| `numbering` | Type: string; Required: No; conditional rules may apply; Default: `"vertical"`; Accepted values: `"horizontal"`, `"vertical"` |
| `top_graphic` | Type: string; Required: No; conditional rules may apply; Default: `"above"`; Accepted values: `"above"`, `"below"` |
| `bottom_graphic` | Type: string; Required: No; conditional rules may apply; Default: `"below"`; Accepted values: `"above"`, `"below"` |
| `show_port_numbers`, `show_description` | Type: boolean; Required: No; conditional rules may apply; Default: `false` |
| `port_number_digits` | Type: integer; Required: No; conditional rules may apply; Default: `2`; Minimum: 1; Maximum: 3 |
| `top_row_order` | Type: array; Required: No; conditional rules may apply; Default: `["number", "description", "graphic"]`; Accepted values: `["number", "description", "graphic"]`, `["description", "number", "graphic"]`, `["graphic", "number", "description"]`, `["graphic", "description", "number"]` |
| `bottom_row_order` | Type: array; Required: No; conditional rules may apply; Default: `["graphic", "description", "number"]`; Accepted values: `["number", "description", "graphic"]`, `["description", "number", "graphic"]`, `["graphic", "number", "description"]`, `["graphic", "description", "number"]` |
| `show_border`, `perimeter` | Type: boolean; Required: No; conditional rules may apply; Default: `true` |
| `border_color` | Type: string; Required: No; conditional rules may apply; Default: `"#999999"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `border_width` | Type: integer; Required: No; conditional rules may apply; Default: `1`; Minimum: 0; Maximum: 2 |
| `border_radius`, `horizontal_padding_between_ports`, `vertical_padding_between_ports` | Type: integer; Required: No; conditional rules may apply; Default: `2`; Minimum: 0; Maximum: 4 |
| `padding_inside`, `padding_outside` | Type: integer; Required: No; conditional rules may apply; Default: `2`; Minimum: 0; Maximum: 5 |
| `parent_unit_id` | Default: `null`; Input: Registry-managed; omit when authoring a definition |
| `background_color` | Type: string; Required: No; conditional rules may apply; Default: `"#000000"`; Full-match pattern: `"(?:transparent\|#[0-9A-Fa-f]{6})"` |
| `graphic_style` | Type: string; Required: No; conditional rules may apply; Accepted values: `"integrated"`, `"status_free"` |
| `information_areas` | Type: array; Required: No; conditional rules may apply; Maximum length: 64 |
| `information_areas` → Array item | Type: object; Other keys: Rejected |
| `information_areas` → Array item → `height` | Type: integer; Required: No; conditional rules may apply; Minimum: 1; Maximum: 672 |
| `information_areas` → Array item → `position` | Type: string; Required: Yes; Accepted values: `"above"`, `"below"`, `"between"` |
| `information_areas` → Array item → `rows` | Type: array; Required: No; conditional rules may apply; Minimum length: 1; Maximum length: 12 |
| `information_areas` → Array item → `rows` → Array item | Type: object; Other keys: Rejected |
| `information_areas` → Array item → `rows` → Array item → `border_color` | Type: string; Required: No; conditional rules may apply; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `information_areas` → Array item → `rows` → Array item → `icon` | Type: string; Required: No; conditional rules may apply; Accepted values: `"generic-status-circle-large-border-1px"`, `"generic-status-circle-large-border-2px"`, `"generic-status-circle-large"`, `"generic-status-circle-small-border-1px"`, `"generic-status-circle-small-border-2px"`, `"generic-status-circle-small"`, `"generic-status-circle-standard-border-1px"`, `"generic-status-circle-standard-border-2px"`, `"generic-status-circle-standard"`, `"generic-status-circle-xlarge-border-1px"`, `"generic-status-circle-xlarge-border-2px"`, `"generic-status-circle-xlarge"`, `"generic-status-rectangle-large"`, `"generic-status-rectangle-small"`, `"generic-status-rectangle-standard"`, `"generic-status-rectangle-xlarge"`, `"generic-status-rectangle-xxs"`, `"generic-status-rectangle-xs"` |
| `information_areas` → Array item → `rows` → Array item → `kind` | Type: string; Required: Yes; Accepted values: `"number"`, `"description"`, `"indicator"`, `"direction"` |
| `information_areas` → Array item → `rows` → Array item → `zone` | Type: string; Required: No; conditional rules may apply; Accepted values: `"link-status"`, `"alternate-status"`, `"trunk-status"`, `"outer-outline"`, `"jack-outline"`, `"port-bg"`, `"jack-bg"`, `"pill-bg"`, `"pill-text"` |
| `information_areas` → Array item → `source` | Type: string; Required: No; conditional rules may apply; Minimum length: 1; Maximum length: 2048 |
| `information_areas` → Array item → `type` | Type: string; Required: Yes; Accepted values: `"image"`, `"table"` |
| `css` | Type: string; Required: No; conditional rules may apply; Default: `""`; Maximum length: 65536 |
| `css_file` | Type: string; Required: No; conditional rules may apply; Default: `""`; Maximum length: 2048 |
| `unit_size` | Type: integer; Required: No; conditional rules may apply; Default: `1`; Minimum: 1; Maximum: 4 |
| `panels` | Type: array; Required: No; conditional rules may apply; Default: `[]`; Maximum length: 128 |
| `panels` → Array item | Type: object; Other keys: Rejected |
| `panels` → Array item → `panel_id` | Type: string; Required: Yes; Maximum length: 128 |
| `panels` → Array item → `x` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 1631 |
| `panels` → Array item → `y` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 671 |
| `layout_width` | Type: integer; Default: `0`; Minimum: 0; Maximum: 1632; Input: Registry-managed; omit when authoring a definition |
| `layout_height` | Type: integer; Default: `0`; Minimum: 0; Maximum: 672; Input: Registry-managed; omit when authoring a definition |

### Type `swi`

| Field / nested location | Specification |
|---|---|
| `cluster_type` | Type: string; Required: Yes; Accepted values: `"swi"`; Location: Selected by the create item type; record type, if supplied, must agree |
| `columns` | Type: integer; Required: No; conditional rules may apply; Default: `1`; Minimum: 1; Maximum: 16 |
| `port_type` | Type: string; Required: No; conditional rules may apply; Default: `"rj45"`; Accepted values: `"rj45"`, `"sfp"` |
| `ports` | Type: object; Required: No; conditional rules may apply; Default: `{}`; Other keys: Allowed, with the value specification below |
| `ports` → Additional mapping value | Type: object; Other keys: Rejected |
| `ports` → Additional mapping value → `description` | Type: string; Required: No; conditional rules may apply; Default: `""`; Format: `"description"` |
| `ports` → Additional mapping value → `port_id` | Type: string; Required: No; conditional rules may apply |
| `staggering` | Type: string; Required: No; conditional rules may apply; Default: `"none"`; Accepted values: `"none"`, `"staggered_use"`, `"staggered_skip"` |

### Type `pp`

| Field / nested location | Specification |
|---|---|
| `cluster_type` | Type: string; Required: Yes; Accepted values: `"pp"`; Location: Selected by the create item type; record type, if supplied, must agree |
| `columns` | Type: integer; Required: No; conditional rules may apply; Default: `1`; Minimum: 1; Maximum: 24 |
| `port_type` | Type: string; Required: No; conditional rules may apply; Default: `"rj45"`; Accepted values: `"rj45"` |
| `ports` | Type: object; Required: No; conditional rules may apply; Default: `{}`; Other keys: Allowed, with the value specification below |
| `ports` → Additional mapping value | Type: object; Other keys: Rejected |
| `ports` → Additional mapping value → `bg` | Type: string; Required: No; conditional rules may apply; Default: `"#FFFFFF"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `ports` → Additional mapping value → `description`, `information` | Type: string; Required: No; conditional rules may apply; Default: `""`; Format: `"description"` |
| `ports` → Additional mapping value → `outline` | Type: string; Required: No; conditional rules may apply; Default: `"#666666"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `staggering` | Type: string; Required: No; conditional rules may apply; Default: `"none"`; Accepted values: `"none"`, `"staggered_use"`, `"staggered_skip"` |

### Type `con`

| Field / nested location | Specification |
|---|---|
| `cluster_type` | Type: string; Required: Yes; Accepted values: `"con"`; Location: Selected by the create item type; record type, if supplied, must agree |
| `columns` | Type: integer; Required: No; conditional rules may apply; Default: `1`; Minimum: 1; Maximum: 2 |
| `empty_positions` | Type: array; Required: No; conditional rules may apply; Default: `[]` |
| `empty_positions` → Array item | Type: string; Full-match pattern: `"R[0-9]{2}C[0-9]{2}"` |
| `port_type` | Type: string; Required: No; conditional rules may apply; Default: `"rj45"`; Accepted values: `"rj45"`, `"sfp"`, `"db9"`, `"usb-a"`, `"usb-c"`, `"usb-mini-b"`, `"usb-micro-b"`, `"db9-with-screws"` |
| `ports` | Type: object; Required: No; conditional rules may apply; Default: `{}`; Other keys: Allowed, with the value specification below |
| `ports` → Additional mapping value | Type: object; Other keys: Rejected |
| `ports` → Additional mapping value → `bg` | Type: string; Required: No; conditional rules may apply; Default: `"#FFFFFF"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `ports` → Additional mapping value → `connector` | Type: string; Required: No; conditional rules may apply; Accepted values: `"rj45"`, `"sfp"`, `"db9"`, `"usb-a"`, `"usb-c"`, `"usb-mini-b"`, `"usb-micro-b"`, `"db9-with-screws"` |
| `ports` → Additional mapping value → `description`, `information` | Type: string; Required: No; conditional rules may apply; Default: `""`; Format: `"description"` |
| `ports` → Additional mapping value → `orientation` | Type: string; Required: No; conditional rules may apply; Accepted values: `"above"`, `"below"` |
| `ports` → Additional mapping value → `outline` | Type: string; Required: No; conditional rules may apply; Default: `"#666666"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `staggering` | Type: string; Required: No; conditional rules may apply; Default: `"none"`; Accepted values: `"none"` |

### Type `custom`

| Field / nested location | Specification |
|---|---|
| `cluster_type` | Type: string; Required: Yes; Accepted values: `"custom"`; Location: Selected by the create item type; record type, if supplied, must agree |
| `columns` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 0 |
| `port_type` | Type: string; Required: No; conditional rules may apply; Default: `"rj45"`; Accepted values: `"rj45"` |
| `ports` | Type: object; Required: No; conditional rules may apply; Default: `{}`; Other keys: Rejected |
| `staggering` | Type: string; Required: No; conditional rules may apply; Default: `"none"`; Accepted values: `"none"` |
