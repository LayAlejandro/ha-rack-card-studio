# PST controls

PST means Primary, Secondary and Tertiary control identifiers. P/S identify a logical controller group and T identifies a display state. The recommended (not mandatory) convention is P = equipment model or logical group (e.g. `jetstreamts1600`), S = controller/function (`statuspoebutton`), T = state (`poe`). Each is one token of 1–64 lowercase ASCII letters and digits. Use distinct P/S groups for independent equipment, or deliberately share them. They are not rack positions or registry IDs. Users maintain their PST namespace throughout the rack.

Define a primary property normally, then optionally `alternate_state_P_S_T_property` on the same component definition. For example:

```yaml
entity: sensor.port_speed
alternate_state_jetstreamts1600_statuspoebutton_poe_entity: sensor.port_poe
```

A [Panel action](panel-actions.md) emits one P/S/T selection. Each action maintains its own independent sequence and cycles in list order. All sequences start before the first entry and all components use their primary definitions on rack load. There is no persistence. Reconfiguring a standalone Rack, Unit, Cluster or Panel to a different component identity starts a fresh PST context. A refresh of the same identity retains its context, and nested components use their containing context. Deleted or unavailable components require a fresh authorized view before they can render again. On activation the last relevant controller group takes precedence for the component: unrelated groups do not affect it. If its selected T has no matching alternate, the primary definition is used. The reserved T token `default` explicitly restores primary definitions and cannot be used to define an alternate property. Including `default` in a sequence is optional.

Example sequence: `[poe, default]` starts with the primary (speed) display, first press selects PoE, second restores speed. Multiple selectors sharing P/S can have different sequences and independent positions. Single-state sequences select that state directly.

Alternate properties may change supported entity bindings, colors, text and indicator/blink settings while preserving fixed allocations. Only image media in a Panel may replace its source; standardized graphics, indicators, connectors and ports keep their primary graphic identity. An Equipment Unit supports only `border_color`; `face_color`, `bg_color` and `ear_color` are static. Other Unit types and all Rack types reject alternate properties. A Rack still supplies a shared PST context for its contents. Geometry, placement, perimeter on/off, CSS, dimensions and border thickness are not alternate properties. Missing alternate properties retain primary values. Do not use alternate states to modify the layout. More advanced priorities, timed states and controller dependencies belong to user JavaScript. [Examples](../../examples/custom-layout.yaml).

## Alternate property validation

An alternate key is defined in the same mapping as its primary field. The key has the form `alternate_state_P_S_T_property`; P, S and T are lowercase ASCII alphanumeric tokens of 1–64 characters each. T must not be `default`. The alternate value follows the same type and validation as its primary field. A mapping must support the primary field at that location. A configured alternate may change only the behavior applicable to that field and component kind; do not supply irrelevant fields to a component.

| Location | Eligible property names |
|---|---|
| Ethernet definition and its nested settings | `entities`, `entity_units`, `default_colors`, `zone_overrides`, `pill_labels`, `blink_enabled`, `blink_timing`; nested `entity`, `color_entity`, `percentage_entity`, `background_entity`, `alternate_color_entity`, `color`, `text`, `percentage`, `background`, `steps`, `alternate_steps`, `cycles`, `alternate_cycles`, `rate`, `alternate_color`, `rules` where the primary field is defined. |
| Cluster definition | `background_color`, `border_color`; passive port record: `outline`, `bg`; indicator rows: `border_color`. |
| Panel definition and components | `background_color`; applicable component and binding fields `entity`, `text`, `color`, `colors`, `background_color`, `border_color`, `opacity`, `visible`, `fallback_color`, `rules`; `source` only for an image media component. |
| Equipment Unit | `border_color` only. |
| Other Units and Racks | None. |

Changes to geometry, identifier fields, action definitions and layout controls are not supported as alternate states. Whole graphical rule lists may be replaced; individual rule fields, conditions and percentage-source fields cannot contain alternate properties.

## Panel image alternates

Only `media_type: image` content in a Media Panel or a custom Panel `kind: media` component supports `alternate_state_P_S_T_source`. The source must satisfy the usual image URL and extension validation. The primary and alternate files must have identical intrinsic width and height; matching the allocated component rectangle alone is insufficient. The browser decodes both images before replacing the primary image. A different-sized or unloadable alternate leaves the primary image displayed and produces a browser console warning. If the primary image itself cannot load, the usual media error applies. The default state restores the primary image. Video sources, Cluster information-area image sources and every standardized `icon` reject alternate source or icon properties. Static graphics can still use their supported color properties.

```yaml
kind: media
width: 120
height: 30
source: /local/equipment-speed.png
alternate_state_demo_mode_poe_source: /local/equipment-poe.png
```

Both files in this example must have identical intrinsic dimensions.
