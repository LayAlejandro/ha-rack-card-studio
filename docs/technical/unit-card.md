# Unit Cards

A Unit is a front-facing physical representation, not an inventory record. Create a separate Unit if you want to represent the back of equipment. Configure Units using the registry YAML actions; the dashboard selects a `unit_id`. No separate Unit editor is required.

| Type | ID prefix | Size | Content |
|---|---|---|---|
| `equip` (default) | `unit_equip_` | 1–4U | Clusters |
| `shelf` | `unit_shelf_` | 1–4U | Clusters above a shelf |
| `blank` | `unit_blank_` | 1–4U | Vented or solid face |
| `cable` | `unit_cable_` | 1–2U | Brush, slot or D-Ring manager |
| `kvm` | `unit_kvm_` | 1U | Closed KVM drawer |
| `drawer` | `unit_drawer_` | 1–4U | Storage drawer |

## Common fields

| Field | Default | Values |
|---|---|---|
| `unit_name` | Required | Unique name, 3–32 characters |
| `unit_type` | `equip` | Derived from action type |
| `description` | Empty | 0–2048 characters; LF preserved |
| `unit_size` | 1 | Integer U count, by type |
| `bg_color` | `#E7E8E3` | Opaque six-digit hex; exposed background, holes and ridges |
| `rack_ears` | `auto` | `auto`, compatible visible ear pair, `none` where permitted, or `invisible` for Equipment Units |
| `screw_pairs` | All enabled | Boolean array matching the selected ear pair |

`unit_id` is allocated by the registry. The equipment body is 1632 px wide and 168 px per U. Visible mounting ears add 84 px on each side when displayed standalone; installed Units align within the 1824 px rack width. No screws are drawn on a standalone Unit. A rack supplies the installed background, screw type and steel color.

| Size | Ear options | Default | Screw pairs |
|---|---|---|---|
| 1U | `1u-2hole`, `1u-3hole` | `1u-2hole` | 2 or 3 |
| 2U | `2u-4hole` | `2u-4hole` | 4 |
| 3U | `3u-6hole` | `3u-6hole` | 6 |
| 4U | `4u-8hole` | `4u-8hole` | 8 |

`none` is allowed for Equipment and Shelf Units displayed independently, but does not permit rack placement. `invisible` is available only for Equipment Units and permits rack placement without drawing ears, mounting holes or screws on the equipment. The rack posts and their unused mounting holes remain visible. Suitable physical support must be provided underneath the equipment. RackCardStudio does not validate the presence or suitability of this support; equipment placement remains the user's responsibility.

Screw pairs run top to bottom, irrespective of rack numbering. Each true value draws a screw on both visible ears when mounted. An omitted or empty array defaults to all pairs enabled for visible ears; `none` and `invisible` have no screw pairs.

## Equipment

| Field | Default | Options |
|---|---|---|
| `face_color` | `#000000` | Six-digit hex |
| `ear_color` | `#000000` | Six-digit hex |
| `perimeter` | true | Boolean; false removes all perimeter allocation |
| `show_border` | true | Boolean |
| `border_color` | `#999999` | Six-digit hex |
| `border_width` | 1 | 0–2 px |
| `border_radius` | 2 | 0–4 px |
| `padding_inside` | 2 | 0–5 px |
| `padding_outside` | 2 | 0–5 px |

When enabled, the perimeter allocation is exactly 5 px per side, including border and padding. The usable body is 1622 × (168U − 10) px. A hidden border retains its allocated space. With visible mounting ears, the equipment face extends to the side edges and omits the side borders so the ears appear attached. Without visible ears, the configured side borders and padding remain visible. When `perimeter: false`, the usable body is 1632 × 168U; no border or padding is reserved.

Only Equipment `border_color` supports PST alternates. Faceplate, background and ear colors remain static; the Equipment ear color is independent of its faceplate. Other Unit types have no alternate properties. See [PST controls](pst-controls.md).

## Shelves

A Shelf Unit represents the shelf itself. It can contain Clusters, but cannot contain a separate Unit Card or a nested equipment Unit. Shelves have no border or padding. `shelf_thickness` defaults to 5 px and accepts integers 3–20. The shelf extends across the body and any ears, uses `ear_color` (default `#000000`) and is measured upward from the actual bottom. The exposed background is `bg_color`. The usable content width is 1632 px and height is 168U minus the shelf thickness.

## Component placement (equipment and shelf)

`clusters` is a list of up to 128 entries with `cluster_id`, `horizontal_offset` and `vertical_offset` (zero). Clusters occupy the full available Unit height and must match `unit_size`. Their total widths include any enabled Cluster perimeters. The Unit rejects overlapping or out-of-bounds placements. Panels belong inside Clusters or other Panels. Each Cluster has at most one owning Unit; placement derives `parent_unit_id`. Detaching does not delete the definition.

Optional `assign_vlan_colors` defaults to true; `vlans` defaults to an empty list. Each VLAN has an integer `id` (1–4094), optional `name` (up to 64 characters) and hex `color` (default `#CCCCCC`). Up to 30 unique IDs and colors are accepted; a nonempty list includes VLAN 1. No VLAN inventory or physical connection tracking is performed. These settings only color active port graphics.

## Blank panels

`blank_style`: `vented` (default), `small_vent`, `solid`. `face_color` (default black) also controls the ears. `bg_color` controls perforations, ear holes and solid ridges. `ridge_thickness` is 1–4 px, default 2, applied symmetrically to the top and bottom of solid panels only. Vented panels repeat the original 96 × 168 px tile 17 times across and once per U vertically. No scaling, perimeter or child components. Ears are mandatory.

![Blank and shelf graphics](../../examples/media/blank-panel-graphics.png)

## Cable management

`cable_manager_style`: `brush` (default), `slot_simple`, `slot_dense`, `dring_4`, `dring_4_solid`, `dring_5`, `dring_5_solid`. D-Ring styles use `strap_color` (default `#262A2E`), shared face/ear `face_color`, and `bg_color` for perforations (Rack BG when mounted). Solid versions have no perforations. D-Ring ears are fixed to `1u-2hole` or `2u-4hole` by size; `auto` selects the correct pair. `face_color` defaults to black and controls both the faceplate and ears. `highlight_color` defaults to `#93999F` and `notch_color` to `#C7C9CB`; they apply to slot managers. Brush bristles have fixed artwork. Ears are mandatory; the original full-size SVG is used without perimeter or child components.

![Cable managers](../../examples/media/cable-management-graphics.png)

## KVM and storage drawers

Both use the original full-size SVG, without borders, padding or child components. `face_color` (default `#000000`) also sets ear metal; `bg_color` controls ear holes and is overridden by Rack BG when mounted. Ears are mandatory; screws are drawn only by the rack.

| Type | Field | Default | Allowed |
|---|---|---|---|
| KVM | `unit_size` | 1 | 1 only |
| KVM | `rack_ears` | `auto` | `auto`, `1u-2hole` |
| KVM | `handle_color` | `#963B40` | Six-digit hex |
| KVM | `eject_color` | `#5B5D61` | Six-digit hex |
| Drawer | `unit_size` | 1 | 1–4 |
| Drawer | `rack_ears` | `auto` | Compatible ear pair, no `none` |
| Drawer | `lock_color` | `#AEB8C2` | Six-digit hex |

KVM controls and drawer locks are graphical only. Original highlights remain fixed. Drawer lock color is independent of Rack steel color.

![KVM and storage drawers](../../examples/media/kvm-drawer-graphics.png)

## Create and display

```yaml
action: rackcardstudio.create
data:
  request_id: create-blank-01
  items:
    - category: units
      type: blank
      record:
        unit_name: Vented Cover
        unit_size: 2
        blank_style: small_vent
```

Use the returned ID:

```yaml
type: custom:rackcardstudio-unit
unit_id: unit_blank_1
language: auto
```

Language is optional (a BCP 47 language tag or `auto`). See the [complete registry example](../../examples/unit-rack-registry.yaml), [dashboard example](../../examples/unit-rack-cards.yaml), [dimensions](dimensions.md), [rack reference](rack-card.md) and [portable equipment sharing](../equipment-library.md). Registry updates, replacements and type changes revalidate all affected layouts; detaching existing placements or changing Unit type requires destructive confirmation where applicable. No automatic cascade deletion.

See [KVM, drawer and D-Ring registry examples](../../examples/special-unit-registry.yaml) for an additional batch.

See [language preferences and translation contributions](translations.md) for automatic selection, optional user helpers and regional fallback.

## Exact record field specifications

Common fields apply to all types unless overridden below. Required refers to a full definition after the action supplies the type. Conditional requirements and effective defaults are explained above. Derived values are registry-managed. Length means characters or collection entries as applicable. Bounds are inclusive. Patterns require a full match.

### Common record properties

| Field / nested location | Specification |
|---|---|
| `unit_name` | Type: string; Required: Yes; Format: `"name"` |
| `unit_type` | Type: string; Required: Yes; Accepted values: `"equip"`, `"shelf"`, `"blank"`, `"cable"`, `"kvm"`, `"drawer"`; Location: Selected by the create item type; record type, if supplied, must agree |
| `description` | Type: string; Required: No; conditional rules may apply; Default: `""`; Format: `"long_description"` |
| `unit_size` | Type: integer; Required: No; conditional rules may apply; Default: `1`; Minimum: 1; Maximum: 4 |
| `bg_color` | Type: string; Required: No; conditional rules may apply; Default: `"#E7E8E3"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `rack_ears` | Type: string; Required: No; conditional rules may apply; Default: `"auto"`; Accepted values: `"auto"`, `"none"`, `"invisible"`, `"1u-2hole"`, `"1u-3hole"`, `"2u-4hole"`, `"3u-6hole"`, `"4u-8hole"` |
| `screw_pairs` | Type: array; Required: No; conditional rules may apply; Default: `[]`; Maximum length: 8 |
| `screw_pairs` → Array item | Type: boolean |

### Type `equip`

| Field / nested location | Specification |
|---|---|
| `assign_vlan_colors`, `perimeter`, `show_border` | Type: boolean; Required: No; conditional rules may apply; Default: `true` |
| `border_color` | Type: string; Required: No; conditional rules may apply; Default: `"#999999"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `border_radius` | Type: integer; Required: No; conditional rules may apply; Default: `2`; Minimum: 0; Maximum: 4 |
| `border_width` | Type: integer; Required: No; conditional rules may apply; Default: `1`; Minimum: 0; Maximum: 2 |
| `clusters` | Type: array; Required: No; conditional rules may apply; Default: `[]`; Maximum length: 128 |
| `clusters` → Array item | Type: object; Other keys: Rejected |
| `clusters` → Array item → `cluster_id` | Type: string; Required: Yes |
| `clusters` → Array item → `horizontal_offset` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 1631 |
| `clusters` → Array item → `vertical_offset` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 671 |
| `ear_color`, `face_color` | Type: string; Required: No; conditional rules may apply; Default: `"#000000"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `padding_inside`, `padding_outside` | Type: integer; Required: No; conditional rules may apply; Default: `2`; Minimum: 0; Maximum: 5 |
| `vlans` | Type: array; Required: No; conditional rules may apply; Default: `[]`; Maximum length: 30 |
| `vlans` → Array item | Type: object; Other keys: Rejected |
| `vlans` → Array item → `color` | Type: string; Required: No; conditional rules may apply; Default: `"#CCCCCC"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `vlans` → Array item → `id` | Type: integer; Required: Yes; Minimum: 1; Maximum: 4094 |
| `vlans` → Array item → `name` | Type: string; Required: No; conditional rules may apply; Default: `""`; Maximum length: 64; Format: `"description"` |

### Type `shelf`

| Field / nested location | Specification |
|---|---|
| `assign_vlan_colors` | Type: boolean; Required: No; conditional rules may apply; Default: `true` |
| `clusters` | Type: array; Required: No; conditional rules may apply; Default: `[]`; Maximum length: 128 |
| `clusters` → Array item | Type: object; Other keys: Rejected |
| `clusters` → Array item → `cluster_id` | Type: string; Required: Yes |
| `clusters` → Array item → `horizontal_offset` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 1631 |
| `clusters` → Array item → `vertical_offset` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 671 |
| `ear_color` | Type: string; Required: No; conditional rules may apply; Default: `"#000000"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `shelf_thickness` | Type: integer; Required: No; conditional rules may apply; Default: `5`; Minimum: 3; Maximum: 20 |
| `vlans` | Type: array; Required: No; conditional rules may apply; Default: `[]`; Maximum length: 30 |
| `vlans` → Array item | Type: object; Other keys: Rejected |
| `vlans` → Array item → `color` | Type: string; Required: No; conditional rules may apply; Default: `"#CCCCCC"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `vlans` → Array item → `id` | Type: integer; Required: Yes; Minimum: 1; Maximum: 4094 |
| `vlans` → Array item → `name` | Type: string; Required: No; conditional rules may apply; Default: `""`; Maximum length: 64; Format: `"description"` |

### Type `blank`

| Field / nested location | Specification |
|---|---|
| `blank_style` | Type: string; Required: No; conditional rules may apply; Default: `"vented"`; Accepted values: `"vented"`, `"small_vent"`, `"solid"` |
| `face_color` | Type: string; Required: No; conditional rules may apply; Default: `"#000000"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `ridge_thickness` | Type: integer; Required: No; conditional rules may apply; Default: `2`; Minimum: 1; Maximum: 4 |

### Type `cable`

| Field / nested location | Specification |
|---|---|
| `cable_manager_style` | Type: string; Required: No; conditional rules may apply; Default: `"brush"`; Accepted values: `"brush"`, `"slot_simple"`, `"slot_dense"`, `"dring_4"`, `"dring_4_solid"`, `"dring_5"`, `"dring_5_solid"` |
| `face_color` | Type: string; Required: No; conditional rules may apply; Default: `"#000000"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `highlight_color` | Type: string; Required: No; conditional rules may apply; Default: `"#93999F"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `notch_color` | Type: string; Required: No; conditional rules may apply; Default: `"#C7C9CB"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `strap_color` | Type: string; Required: No; conditional rules may apply; Default: `"#262A2E"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `unit_size` | Type: integer; Required: No; conditional rules may apply; Default: `1`; Minimum: 1; Maximum: 2 |

### Type `kvm`

| Field / nested location | Specification |
|---|---|
| `eject_color` | Type: string; Required: No; conditional rules may apply; Default: `"#5B5D61"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `face_color` | Type: string; Required: No; conditional rules may apply; Default: `"#000000"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `handle_color` | Type: string; Required: No; conditional rules may apply; Default: `"#963B40"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `unit_size` | Type: integer; Required: No; conditional rules may apply; Default: `1`; Minimum: 1; Maximum: 1 |

### Type `drawer`

| Field / nested location | Specification |
|---|---|
| `face_color` | Type: string; Required: No; conditional rules may apply; Default: `"#000000"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `lock_color` | Type: string; Required: No; conditional rules may apply; Default: `"#AEB8C2"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
