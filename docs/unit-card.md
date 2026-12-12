# Unit Cards

A Unit is a front-facing physical representation, not an inventory record. Create a separate Unit if you want to represent the back of equipment. Configure Units using the registry YAML actions; the dashboard selects a `unit_id`. No separate Unit editor is required.

| Type | ID prefix | Size | Content |
|---|---|---|---|
| `equip` (default) | `unit_equip_` | 1–4U | Clusters and Panels |
| `shelf` | `unit_shelf_` | 1–4U | Clusters and Panels above a shelf |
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
| `show_border` | true | Boolean |
| `border_color` | `#999999` | Six-digit hex |
| `border_width` | 1 | 0–2 px |
| `border_radius` | 2 | 0–4 px |
| `padding_inside` | 2 | 0–5 px |
| `padding_outside` | 2 | 0–5 px |

The perimeter allocation is exactly 5 px per side, including border and padding. The usable body is 1622 × (168U − 10) px. A hidden border retains its allocated space. With visible mounting ears, the equipment face extends to the side edges and omits the side borders so the ears appear attached. Without visible ears, the configured side borders and padding remain visible. The content area is unchanged.

## Shelves

A Shelf Unit represents the shelf itself. It can contain Clusters and Panels, but cannot contain a separate Unit Card or a nested equipment Unit. Shelves have no border or padding. `shelf_thickness` defaults to 5 px and accepts integers 3–20. The shelf extends across the body and any ears, uses `ear_color` (default `#000000`) and is measured upward from the actual bottom. The exposed background is `bg_color`. The usable content width is 1632 px and height is 168U minus the shelf thickness.

## Component placement (equipment and shelf)

`clusters` and `panels` are lists, default empty, up to 128 entries each. Every entry contains the appropriate `cluster_id` or `panel_id`, `horizontal_offset` and `vertical_offset` (both default 0, integer pixels from the content origin). Child dimensions include their own perimeter. Components must fit and cannot overlap. Panels must match the Unit U size and have zero vertical offset; their fixed total height is 168U − 10, so a shelf thicker than 10 px cannot hold a full-height Panel. Each child has at most one owning Unit; placement determines its `parent_unit_id`. Detaching a child does not delete its definition. A standalone child may be displayed independently in dashboard YAML.

Optional `assign_vlan_colors` defaults to true; `vlans` defaults to an empty list. Each VLAN has an integer `id` (1–4094), optional `name` (up to 64 characters) and hex `color` (default `#CCCCCC`). Up to 30 unique IDs and colors are accepted; a nonempty list includes VLAN 1. No VLAN inventory or physical connection tracking is performed. These settings only color active port graphics.

## Blank panels

`blank_style`: `vented` (default), `small_vent`, `solid`. `face_color` (default black) also controls the ears. `bg_color` controls perforations, ear holes and solid ridges. `ridge_thickness` is 1–4 px, default 2, applied symmetrically to the top and bottom of solid panels only. Vented panels repeat the original 96 × 168 px tile 17 times across and once per U vertically. No scaling, perimeter or child components. Ears are mandatory.

![Blank and shelf graphics](../examples/media/blank-panel-graphics.png)

## Cable management

`cable_manager_style`: `brush` (default), `slot_simple`, `slot_dense`, `dring_4`, `dring_4_solid`, `dring_5`, `dring_5_solid`. D-Ring styles use `strap_color` (default `#262A2E`), shared face/ear `face_color`, and `bg_color` for perforations (Rack BG when mounted). Solid versions have no perforations. D-Ring ears are fixed to `1u-2hole` or `2u-4hole` by size; `auto` selects the correct pair. `face_color` defaults to black and controls both the faceplate and ears. `highlight_color` defaults to `#93999F` and `notch_color` to `#C7C9CB`; they apply to slot managers. Brush bristles have fixed artwork. Ears are mandatory; the original full-size SVG is used without perimeter or child components.

![Cable managers](../examples/media/cable-management-graphics.png)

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

![KVM and storage drawers](../examples/media/kvm-drawer-graphics.png)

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

Language is optional (a BCP 47 language tag or `auto`). See the [complete registry example](../examples/unit-rack-registry.yaml), [dashboard example](../examples/unit-rack-cards.yaml), [dimensions](dimensions.md), [rack reference](rack-card.md) and [portable equipment sharing](equipment-library.md). Registry updates, replacements and type changes revalidate all affected layouts; detaching existing placements or changing Unit type requires destructive confirmation where applicable. No automatic cascade deletion.

See [KVM, drawer and D-Ring registry examples](../examples/special-unit-registry.yaml) for an additional batch.

See [language preferences and translation contributions](translations.md) for automatic selection, optional user helpers and regional fallback.
