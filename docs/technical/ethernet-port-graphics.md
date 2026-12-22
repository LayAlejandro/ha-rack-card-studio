# Ethernet Port graphics and behavior

The active renderer supports RJ45 and SFP above/below SVGs with integrated indicators or without integrated status and trunk indicators. A Cluster Card controls the displayed connector and its orientation. A definition contains sensor associations and optional behavior overrides, not graphical placement. The nine zones are independent and may be repurposed for any suitable entity-based behavior.

RJ45 integrated and status-free graphics render at 52 × 52 and 52 × 42 px. SFP integrated and status-free graphics render at 62 × 54 and 62 × 44 px. All use their native SVG dimensions. The status-free graphics retain the housing, jack and optional pill overlay. External indicators can display the existing port color zones and blinking behavior. See [dimensional standards](dimensions.md).

## Color zones

| Zone name | SVG variable | Base default | Predefined use |
|---|---|---|---|
| `outer-outline` | `--ethernet-outer-outline` | `currentColor` | Overall health in registry mode |
| `jack-outline` | `--ethernet-jack-outline` | `#666666` | Administrative status |
| `port-bg` | `--ethernet-port-bg` | `#CCCCCC` | VLAN/PVID |
| `jack-bg` | `--ethernet-jack-bg` | `#FFFFFF` | Default or flow-control color |
| `alternate-status` | `--ethernet-alternate-status` | `#999999` | Alternate indicator mode |
| `link-status` | `--ethernet-link-status` | `#999999` | Negotiated speed and utilization |
| `trunk-status` | `--ethernet-trunk-status` | Matches `port-bg` | Tagged membership |
| `pill-bg` | `--ethernet-pill-bg` | `#666666` when labels present, otherwise matches `jack-bg` | LAG/LACP or custom labels |
| `pill-text` | `--ethernet-pill-text` | `#FFFFFF` when labels present, otherwise matches `jack-bg` | LAG/LACP or custom labels |

The model uses the following presets. `default_colors` changes the initial palette values for its specified zones; it is not an unconditional override of derived colors. For unconditional or entity-driven behavior use `zone_overrides`. All user-supplied colors are six RGB hex digits with an optional leading `#`. Quote colors in YAML (an unquoted leading `#` starts a comment).

### Jack and alternate modes

| Parameter | Value | Behavior |
|---|---|---|
| `jack_mode` | `default` | Use the configured jack background baseline. Default for both port types. |
| `jack_mode` | `flow` | Set jack background from reported flow-control state. |
| `alternate_mode` | `default` | Use the alternate baseline, subject to port state gating. |
| `alternate_mode` | `flow` | Use flow-control state. |
| `alternate_mode` | `poe` | Use PoE delivery, class and utilization. Default for `rj45`. |
| `alternate_mode` | `optical` | Use reported optical module state, loss of signal, transmitter fault and alarms. Default for `sfp`. |

All four alternate values and both jack values are accepted for `rj45` and `sfp`. A mode is a predefined mapping, not a limit on user-defined uses of a color zone.

### Health, administration and flow

| State | Health color | Administrative color | Flow color |
|---|---|---|---|
| `unknown` / unavailable | `#999999` | `#999999` | `#CCCCCC` |
| `disabled` | `#666666` | `#666666` | `#FFFFFF` |
| `idle` | `#CCCC99` | — | — |
| `enabled` | — | `#00FF66` | `#99CCFF` |
| `healthy` | `#00FF66` | — | — |
| `warning` | `#FFCC00` | `#FFCC00` | — |
| `fault` / reported error | `#FF0000` | `#FF0000` | — |

### Link status and speed

The predefined model uses actual connection status and negotiated speed, not configured speed. When the port is administratively enabled and connected, known negotiated speeds use the following colors. The highest available finite RX or TX utilization controls activity blinking. If neither is available the speed color remains solid. Disabled ports use dark gray; enabled ports reporting `disconnected`, `not present`, `lower layer down` or `dormant` use sand; other unrecognized or unavailable states use neutral gray.

| Mbps | Color |
|---:|---|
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

### PoE

With `alternate_mode: poe`, disabled PoE uses `#666666`, `off` / `turning on` uses `#CCCC99`, unavailable or unrecognized information uses `#999999`, and reported PoE faults use `#FF0000`. When an enabled connected port reports PoE delivery (`on`), the reported class sets the color.

| Class | Color |
|---|---|
| `0` | `#FFFF99` |
| `1` | `#CCFFCC` |
| `2` | `#FFFF00` |
| `3` | `#CCFF33` |
| `4` | `#FFCC00` |
| `5` | `#FF9900` |
| `6` | `#FF6600` |
| `7` | `#FF0000` |
| `8` | `#CC0033` |

`poe_blink_percentage` takes precedence when finite. Otherwise, percentage is actual power divided by the positive capacity reference, multiplied by 100. The reference uses `poe_capacity`, falling back to a reported standard (`af`: 15.4 W; `at`: 30 W; `bt3`: 60 W; `bt4`: 90 W). When both capacity and a positive `poe_limit` are supplied, use the smaller reference. Percentages are clamped to 0–100. An unknown class or missing percentage does not generate a simulated delivery reading. Reported `overload`, `short`, `short circuit`, `nonstandard pd`, `high voltage`, `low voltage`, `hardware fault`, `overtemperature`, `budget denied`, `fault`, `error` are fault states. These preset behaviors do not restrict zone overrides.

### Optical, VLAN and aggregation

With `alternate_mode: optical`, reported alarm or transmitter/module fault uses `#FF0000`, warning uses `#FFCC00`, loss of signal uses `#CCCC99`, ready/normal uses `#00FF66`, and unknown uses `#999999`. The connected/enabled state gates the predefined optical and PoE modes. No thresholds or hardware readings are inferred from absence of data.

`port-bg` uses the parent unit's assigned VLAN color, falling back to VLAN 1 and then `#CCCCCC`. Tagged membership uses `#003366`. An untagged marker matches the final port background, including its animation, unless `trunk-status` has an explicit zone override. LAG membership sets a pill: static `G` and group number; dynamic/LACP `C`, `P` and group number. If all pill labels are empty, the pill is hidden.

## Independent zone overrides

`zone_overrides` is an optional mapping keyed by the exact zone names in the first table. Each zone entry is a mapping with the following optional parameters. No particular zone is limited to a predefined meaning.

| Parameter | Default when omitted | Options / range |
|---|---|---|
| `color` | Predefined current zone color | Six RGB hex digits, optional `#` |
| `color_entity` | Omitted | Entity reference yielding RGB hex text |
| `percentage` | Current predefined animation percentage, or `0` | Number 0–100 |
| `percentage_entity` | Omitted | Entity reference yielding a finite number or number with `%`; clamped to 0–100 |
| `background` | Existing animation background, then configured/default zone color; non-hex fallback `#666666` | Six RGB hex digits, optional `#` |
| `background_entity` | Omitted | Entity reference yielding RGB hex text |
| `alternate_color` | Current predefined alternate color, or omitted | Six RGB hex digits, optional `#` |
| `alternate_color_entity` | Omitted | Entity reference yielding RGB hex text |
| `steps` | Existing timing or `1` | Integer 1–5 |
| `alternate_steps` | Existing timing or `0` | Integer 0–5 |
| `cycles` | Existing timing or `1` | Integer 1–5 |
| `alternate_cycles` | Existing timing or `0` | Integer 0–5 |
| `rate` | Existing timing or `2500` | Integer 2500–10000 milliseconds |

Each zone also accepts an optional `rules` list (up to 64 ordered [conditional graphical rules](visual-rules.md)). A matching rule overrides its color and animation; otherwise the ordinary override applies.

Entity references follow the [association syntax](ethernet-port-associations.md#binding-syntax) but may point to any suitable HA entity or attribute, independently of the standardized association catalog. A valid entity reading takes precedence over the fixed value; an unavailable or invalid reading falls back to the supplied fixed value, then the predefined model. `percentage: 0` explicitly requests a solid color. Colors and animations are evaluated from current HA states. `blink_enabled: false` disables every animation, including overrides. Reduced-motion preference also suppresses animation in the renderer.

Example of repurposing the jack outline to display a static color and blink independently of administrative status:

```yaml
zone_overrides:
  jack-outline:
    color: '#0066CC'
    background: '#666666'
    percentage: 40
    steps: 2
    cycles: 2
    rate: 3000
```

An entity-driven example using a configured switch utilization sensor as the percentage source for the same zone:

```yaml
zone_overrides:
  jack-outline:
    color: '#0066CC'
    background: '#666666'
    percentage_entity: sensor.example_switch_port_47_rx_utilization
    percentage: 0
```

Use the actual entity in your installation. A color source can be any entity whose reading is a valid six-digit RGB hex string. Independent overrides run after the predefined model and fault rules, so they may also intentionally replace predefined fault and disconnected indications. No user-provided script is executed by the renderer.

## Blink timing

`blink_timing` accepts a mapping from the nine zone names to the timing fields below. It modifies a predefined animation; use `zone_overrides` to introduce a custom animation when no predefined animation exists.

| Field | Default | Range |
|---|---|---|
| `steps` | `1` | Integer 1–5 |
| `cycles` | `1` | Integer 1–5 |
| `alternate_color` | Omitted | Six RGB hex digits, optional `#` |
| `alternate_steps` | `0` | Integer 0–5 |
| `alternate_cycles` | `0` | Integer 0–5 |
| `rate` | `2500` | Integer 2500–10000 ms |

For positive percentages, the renderer divides activity into ten bands. The step duration is `rate × (11 − ceil(percentage / 10)) / 10`; the renderer enforces a minimum 250 ms visible interval. Each cycle contains the selected number of primary color steps followed by a background step. The alternate sequence is enabled only when its color is valid and both alternate counts are positive. `0` uses a steady primary color. Timing changes preserve the phase when the sequence is unchanged.

## Pill labels

`pill_labels` optionally overrides the three existing LAG pill text positions so the pill colors can be used independently of reported aggregation. Each entry has an optional `text` and `entity` property. When present, a valid entity reading takes precedence; unavailable or unknown readings use `text` (default empty). An omitted position retains its predefined LAG value.

| Position | `text` length | `entity` |
|---|---|---|
| `top` | 0–1 Unicode code points | Optional entity reference |
| `bottom` | 0–1 Unicode code points | Optional entity reference |
| `number` | 0–2 Unicode code points | Optional entity reference |

Static labels use the shared description text rules; entity readings are rendered as text and truncated to the position length. At least one nonempty label is necessary for the pill to be visible. When custom labels make a previously empty pill visible, its baseline colors are `#666666` and `#FFFFFF` unless `default_colors` or `zone_overrides` specify different values.
