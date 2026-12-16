# PST controls

PST means Primary, Secondary and Tertiary control identifiers. P/S identify a logical controller group and T identifies a display state. The recommended (not mandatory) convention is P = equipment model or logical group (e.g. `jetstreamts1600`), S = controller/function (`statuspoebutton`), T = state (`poe`). Each is one token of lowercase ASCII letters and digits. Use distinct P/S groups for independent equipment, or deliberately share them. They are not rack positions or registry IDs. Users maintain their PST namespace throughout the rack.

Define a primary property normally, then optionally `alternate_state_P_S_T_property` on the same component definition. For example:

```yaml
entity: sensor.port_speed
alternate_state_jetstreamts1600_statuspoebutton_poe_entity: sensor.port_poe
```

A [Panel action](panel-actions.md) emits one P/S/T selection. Each action maintains its own independent sequence and cycles in list order. All sequences start before the first entry and all components use their primary definitions on rack load. There is no persistence. On activation the last relevant controller group takes precedence for the component: unrelated groups do not affect it. If its selected T has no matching alternate, the primary definition is used. The reserved T token `default` explicitly restores primary definitions and cannot be used to define an alternate property. Including `default` in a sequence is optional.

Example sequence: `[poe, default]` starts with the primary (speed) display, first press selects PoE, second restores speed. Multiple selectors sharing P/S can have different sequences and independent positions. Single-state sequences select that state directly.

Alternate properties may change supported entity bindings, colors (including perimeter border color), text, indicator/blink settings and images while preserving fixed allocations. Alternate standardized icons must have identical dimensions. Alternate sources must fit the same area; actual external source dimensions need user verification. Geometry, placement, perimeter on/off, CSS, dimensions and border thickness are not alternate properties. Missing alternate properties retain primary values. Do not use alternate states to modify the layout. More advanced priorities, timed states and controller dependencies belong to user JavaScript. [Examples](../examples/custom-layout.yaml).
