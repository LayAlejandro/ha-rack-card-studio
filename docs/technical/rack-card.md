# Rack Cards

Rack Cards render a standard 19-inch rack as a fixed 1824 px wide front elevation, with 96 px left and right posts and a 1632 px equipment body area. Capacity is 1–42U. Side post SVGs repeat only within the usable U positions; horizontal frames are solid color. Rack types change the appearance, not the usable capacity.

| Type | ID prefix | Top | Bottom | Support |
|---|---|---:|---:|---|
| `open` | `rack_open_` | 0 | 0 | None |
| `bottom` (default) | `rack_bottom_` | 0 | 192 | None |
| `both` | `rack_both_` | 96 | 192 | None |
| `wall` | `rack_wall_` | 96 | 96 | Four lag bolts on each horizontal frame |
| `wheels` | `rack_wheels_` | 96 | 96 | Two 192 × 96 px casters below frame |
| `feet` | `rack_feet_` | 96 | 96 | Two 192 × 96 px leveling feet below frame |

All dimensions are CSS pixels. Opening height is 168 × rack_size; total height adds the listed frames and 96 px for wheels or feet.

![Rack types](../../examples/media/rack-types.png)

## Fields

| Field | Default | Values |
|---|---|---|
| `rack_name` | Required | Unique, 3–32 characters |
| `rack_type` | `bottom` | Derived from action type |
| `description` | Empty | 0–2048 characters |
| `rack_size` | 6 | 1–42 integer U |
| `numbering_direction` | `top_to_bottom` | `top_to_bottom`, `bottom_to_top` |
| `show_u_numbers` | true | Boolean |
| `frame_color` | `#70757A` | Frame, post background and post metal |
| `steel_color` | `#BFC5CA` | All screws, lag bolts and metallic wheel/foot hardware |
| `bg_color` | `#E7E8E3` | Empty positions, exposed Unit background, post/ear/vent holes and ridges |
| `screw_type` | `phillips` | `hex`, `phillips`, `flat` |
| `wall_bolt_type` | `washer` | `hex`, `washer`, `phillips`; wall only |
| `caster_wheel_color` | `#262A2E` | Wheels only |
| `leveling_pad_color` | `#262A2E` | Feet only |
| `units` | [] | Unit placements, up to 42 |

Rack appearance is static; PST alternate properties are rejected. A displayed Rack provides a shared PST context for the contained components. All colors are opaque six-digit hex; transparency is not a Rack or Unit color option. Rack BG replaces only transparent Cluster and Panel backgrounds; explicit component colors remain. Unit face and ear metal colors remain independent. Ethernet graphic transparency naturally shows its component background. A single frame control colors the horizontal frames and post SVGs. The single steel control colors all metallic fasteners and support hardware.

## Placement

When enabled, U numbers appear on both posts, vertically centered within every 168 px U. The bold 16 px numbers occupy the unobstructed outer portion of the 84 px ear area, mirrored left/right, with automatic black/white contrast against the ear metal (or rack frame for an empty slot or a Unit with invisible ears). They do not add to the rack width or cover holes and screws.

Each `units` entry contains `unit_id` and `start_u`. `start_u` is the lowest numeric slot occupied, independent of visual numbering direction. A 2U Unit with `start_u: 2` occupies slots 2 and 3; top-to-bottom places slot 2 above 3, bottom-to-top places 3 above 2. Screws follow the physical top-to-bottom pair order of the Unit, not the numbering direction. Occupancy is derived from Unit size and prevents overlaps or overflow. Rack placement requires visible mounting ears or the Equipment Unit option `invisible`. See [Unit mounting options](unit-card.md#common-fields) for physical support requirements. One Unit definition can be installed in at most one Rack. Removing a placement does not delete the Unit.

```yaml
action: rackcardstudio.create
data:
  request_id: create-home-rack-01
  items:
    - category: racks
      type: bottom
      record:
        rack_name: Home Rack
        rack_size: 6
        units:
          - unit_id: unit_equip_1
            start_u: 1
```

Use actual registry IDs. The entire batch is checked for layout and reference validity before commit. A Unit change that would invalidate an existing Rack is rejected. Removing placements or changing rack type requires confirmation where applicable.

```yaml
type: custom:rackcardstudio-rack
rack_id: rack_bottom_1
language: auto
```

Use a panel dashboard view to maximize available width; the fixed-size card scrolls horizontally when needed, and the dashboard scrolls vertically. See [complete example](../../examples/unit-rack-registry.yaml), [dashboard](../../examples/unit-rack-cards.yaml), [Unit Cards](unit-card.md), and [graphics](rack-graphics.md).

The 6U preview illustrates the linked registry example. Entity readings and the embedded Home Assistant card are simulated.

![Example 6U rack](../../examples/media/rack-example.png)

See [language preferences and translation contributions](translations.md) for automatic selection, optional user helpers and regional fallback.

## Exact record field specifications

Common fields apply to all types unless overridden below. Required refers to a full definition after the action supplies the type. Conditional requirements and effective defaults are explained above. Derived values are registry-managed. Length means characters or collection entries as applicable. Bounds are inclusive. Patterns require a full match.

### Common record properties

| Field / nested location | Specification |
|---|---|
| `rack_name` | Type: string; Required: Yes; Format: `"name"` |
| `rack_type` | Type: string; Required: Yes; Accepted values: `"open"`, `"bottom"`, `"both"`, `"wall"`, `"wheels"`, `"feet"`; Location: Selected by the create item type; record type, if supplied, must agree |
| `description` | Type: string; Required: No; conditional rules may apply; Default: `""`; Format: `"long_description"` |
| `rack_size` | Type: integer; Required: No; conditional rules may apply; Default: `6`; Minimum: 1; Maximum: 42 |
| `numbering_direction` | Type: string; Required: No; conditional rules may apply; Default: `"top_to_bottom"`; Accepted values: `"top_to_bottom"`, `"bottom_to_top"` |
| `show_u_numbers` | Type: boolean; Required: No; conditional rules may apply; Default: `true` |
| `frame_color` | Type: string; Required: No; conditional rules may apply; Default: `"#70757A"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `steel_color` | Type: string; Required: No; conditional rules may apply; Default: `"#BFC5CA"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `bg_color` | Type: string; Required: No; conditional rules may apply; Default: `"#E7E8E3"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `screw_type` | Type: string; Required: No; conditional rules may apply; Default: `"phillips"`; Accepted values: `"hex"`, `"phillips"`, `"flat"` |
| `units` | Type: array; Required: No; conditional rules may apply; Default: `[]`; Maximum length: 42 |
| `units` → Array item | Type: object; Other keys: Rejected |
| `units` → Array item → `start_u` | Type: integer; Required: Yes; Minimum: 1; Maximum: 42 |
| `units` → Array item → `unit_id` | Type: string; Required: Yes |
| `wall_bolt_type` | Type: string; Required: No; conditional rules may apply; Default: `"washer"`; Accepted values: `"hex"`, `"washer"`, `"phillips"` |
| `caster_wheel_color`, `leveling_pad_color` | Type: string; Required: No; conditional rules may apply; Default: `"#262A2E"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
