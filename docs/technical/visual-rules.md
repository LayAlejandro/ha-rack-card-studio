# Conditional graphical rules

Rules interpret existing entity values for a particular graphical property. They do not create entities, poll a device, run user code or validate the source's accuracy. Use them when a manufacturer-specific display differs from RackCardStudio's predefined Ethernet graphics model, or when a standalone indicator needs a numeric condition.

## Supported locations and precedence

| Location | Field | Behavior |
|---|---|---|
| Ethernet Port Definition, `zone_overrides` → any of the nine zones | `rules` | First matching rule overrides that zone's color and animation after the preset and fault rules. No match retains ordinary zone override behavior. Integrated and external Cluster indicators using that zone share the same interpretation. |
| Custom Panel `kind: indicator` | `rules` | First matching rule supplies its color and animation. No match uses the component's exact raw-state `colors` map, then `color`, then `#999999`. |
| Table or custom table component `bindings` → named binding | `rules` | First matching rule supplies foreground/background color for `data-color` or `data-background`. No match uses its exact raw-value `colors` map, then `fallback_color`. Only color rules are accepted; text is unaffected. |

The `rules` field is optional; an omitted or empty list has no effect. The list contains at most 64 rules in priority order. A rule matches only when **all** of its 1–16 conditions match. The first matching rule wins, with no merging of subsequent rules. Rule comparisons read raw entity states or the exact specified attributes; they do not use Ethernet `status_maps` or translate values.

## Rule fields

| Field | Required | Accepted value / default |
|---|---|---|
| `conditions` | Yes | Array of 1–16 condition objects. |
| `color` | Yes | String, `#` followed by six RGB hexadecimal digits. Quote in YAML. |
| `percentage` | No | Finite number 0–100. Default 0 (solid) when no usable percentage source exists. |
| `percentage_sources` | No | Array of 0–16 objects, each with optional `entity` (same binding syntax as below). Default empty. |
| `background` | No | `#RRGGBB`; Ethernet: ordinary zone background fallback; Panel indicator: `#303538`. |
| `rate` | No | Integer 2500–10000 ms; Ethernet: zone/preset timing or 2500; Panel indicator: 2500. |

Only `conditions` and `color` are accepted in Table Panel binding rules. Other fields are rejected. No fields beyond those listed are accepted in any rule or percentage source object.

## Conditions

| Field | Required | Accepted value |
|---|---|---|
| `entity` | No | Nonempty reference, max 512 characters; `domain.object_id` or `domain.object_id:attribute` (exact [binding syntax](ethernet-port-associations.md#binding-syntax)). Omit for an unbound rule in a portable definition. |
| `operator` | Yes | `eq`, `ne`, `number`, `lt`, `lte`, `gt`, `gte`, `between`. |
| `value` | Required only for `eq`, `ne` | String of 0–512 characters. Quote numeric/boolean-looking YAML strings. |
| `threshold` | Required only for `lt`, `lte`, `gt`, `gte`, `between` | Finite number. |
| `upper` | Required only for `between` | Finite number, greater than or equal to `threshold`. |

| Operator | Match |
|---|---|
| `eq` | Raw scalar string value equals `value`, ignoring case and surrounding whitespace. |
| `ne` | Raw scalar string value differs from `value`, ignoring case and surrounding whitespace. |
| `number` | A finite number or a string representing a finite decimal or scientific-notation number. |
| `lt`, `lte`, `gt`, `gte` | Strictly less, less or equal, strictly greater, greater or equal to `threshold`, respectively. |
| `between` | Numeric value is within the inclusive range `[threshold, upper]`. |

Numeric rules do not match booleans, empty strings, arrays, objects, nonnumeric strings, or readings containing unit suffixes. Numeric thresholds compare the raw supplied numbers in their source units; `entity_units` does not convert conditions. Use the same units as the source in the threshold. A missing entity, missing/null attribute or omitted reference never matches any operator, including `ne`. A supplied string `unknown` or `unavailable` may be matched explicitly by `eq` or `ne`. Inapplicable operands, invalid ranges and unknown operators are rejected at definition validation; no runtime telemetry validation occurs.

## Animation

When a rule matches, valid numeric readings from `percentage_sources` (including a string ending in `%`) are collected; the maximum available reading determines the percentage. If no source yields a number, use `percentage` or 0. Values are clamped to 0–100. A missing RX or TX reading does not suppress another available reading. A nonzero percentage animates the primary and background colors using the [existing blink timing](ethernet-port-graphics.md#blink-timing). A matching rule with a resolved percentage of zero uses a solid color. Zone overrides retain the configured primary/alternate step and cycle parameters. Panel indicators use one primary step and one background step, without an alternate color sequence. `blink_enabled: false` for Ethernet and the browser's reduced-motion preference suppress animation. The renderer does not infer real packet timing or PoE consumption from a blink.

## Examples

A power indicator treats a reported nonnegative uptime as a powered-on indication. It does not guarantee that the source is current. In a custom Panel's `components` list:

```yaml
- kind: indicator
  icon: generic-status-circle-standard-border-1px
  x: 0
  y: 0
  color: '#999999'
  rules:
    - conditions:
        - entity: sensor.example_equipment_uptime
          operator: gte
          threshold: 0
      color: '#00FF66'
```

A customized Ethernet zone uses two independent attributes for its color and the maximum available RX/TX utilization for activity blinking. This fragment is part of an Ethernet Port Definition:

```yaml
entities:
  status: sensor.example_port:link
  speed: sensor.example_port:speed
entity_units:
  speed: bps
zone_overrides:
  link-status:
    color: '#303538'
    percentage: 0
    rules:
      - conditions:
          - entity: sensor.example_port:link
            operator: eq
            value: Connected
          - entity: sensor.example_port:speed
            operator: gte
            threshold: 1000000000
        color: '#00FF66'
        background: '#303538'
        percentage_sources:
          - entity: sensor.example_port:rx_utilization
          - entity: sensor.example_port:tx_utilization
      - conditions:
          - entity: sensor.example_port:link
            operator: eq
            value: Connected
          - entity: sensor.example_port:speed
            operator: between
            threshold: 10000000
            upper: 100000000
        color: '#FFCC00'
```

For a numeric low-budget light, use `lte` with a threshold in the units of the remaining-budget sensor. Choose the threshold based on the equipment's specification or your intended display; it is not a universal RackCardStudio setting.

## PST, permissions and sharing

A whole rule list can be selected by `alternate_state_P_S_T_rules` at each supported location. Entire `zone_overrides` or `entity_units` maps may also be replaced by a supported alternate. Individual condition operands, rule fields and percentage-source fields do not accept PST alternate keys. The primary list is restored when the applicable PST state returns to `default`.

Authorization removes unreadable references independently, including references nested within alternate rule lists. An omitted condition reference makes the condition nonmatching; a missing percentage reference contributes no value. Portable exports preserve rules for indicators and Ethernet zones but remove their structured entity references, preserving condition and color logic for local binding. Table binding maps are removed as part of portable export; restore or supply them locally. Review all authored text and media before sharing. See [backup and export](backup-export.md).
