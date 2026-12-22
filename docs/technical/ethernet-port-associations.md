# Ethernet Port sensor associations

`entities` is a mapping of optional, case-sensitive RackCardStudio association keys to actual Home Assistant entity references. Every key defaults to omitted; there is no requirement to configure sensors your hardware does not provide. The same association catalog is available for `rj45` and `sfp`. PoE, cable diagnostics and optical groups are commonly used with the corresponding hardware, but associations are not restricted to a manufacturer or a medium.

## Binding syntax

Each binding is a nonempty string, at most 512 characters, matching `domain.object_id` or `domain.object_id:attribute`. Domain starts with a lowercase ASCII letter; domain and object ID use lowercase ASCII letters, digits and underscores. The optional attribute is nonempty and may not contain a colon or ASCII control character. An attribute reference reads that exact attribute; without an attribute, an entity’s `value` attribute takes precedence when present, otherwise its state is read. Named attributes are read independently of the parent state, even if it is `unknown` or `unavailable`. Missing entities/attributes and null values are unavailable; a supplied unknown/unavailable reading is displayed as such. No sensor is tested for correctness. The popup and negotiated-speed model use explicit `entity_units` first, then a unit suffix in the value, then the direct entity unit of measurement. Do not use an empty binding to disable a field: omit its key.

`entity_units` is an optional map keyed by the same 100 exact association names as `entities`; omit it to use normal source units. For `speed`, `configured_speed`, `rx_speed` and `tx_speed`, accepted values are `bps`, `kbps`, `Mbps`, `Gbps`, `Tbps`, `Pbps`, `Ebps`, `Zbps`, `Ybps`. Other roles accept a nonempty string of at most 32 characters without ASCII control characters. For example, `entity_units: {speed: bps}` interprets a bare `1000000000` speed attribute as 1 Gbps. This metadata applies to the popup and the predefined negotiated-speed model; other numeric model calculations use their documented conventional source units. Conditional rules compare raw source units. An unsupported supplied speed unit does not produce a known speed color; a numeric speed without any unit is interpreted as Mbps. The popup scales supported speed and data units and displays other assigned units with the value.

Configured readings appear in the information popup. Unconfigured rows are omitted. The display preserves source text and normalizes recognized numeric, speed and data values; arrays are displayed as comma-separated values. The color model normalizes interpreted state text for comparison (case-insensitive). `status_maps` optionally maps vendor values to those expected by the model without modifying the source entity. A viewer receives a status mapping whenever its corresponding primary or alternate entity role is readable. An unreadable entity identifier is omitted from the display view; a readable alternate remains usable independently of the primary. The units listed below describe the conventional reading, not an additional restriction on HA entity IDs.

## Association reference

### General

| Association | Display label | Typical unit | Interpretation |
|---|---|---|---|
| `alias` | Description/Alias | — | Provider-reported alias text, distinct from the cluster description. |
| `admin_status` | Administrative Status | — | Normalized `enabled`, `disabled`, `warning`, `fault`, `error`, `hardware fault`; other values use the unknown color. |
| `health` | Overall Health | — | `unknown`, `disabled`, `idle`, `healthy`, `warning`, `fault`. |
| `status` | Connection Status | — | `connected`, `disconnected`, `not present`, `lower layer down`, `dormant`; other reported states may display as unknown in the color model. |
| `speed` | Negotiated Speed | bps, kbps, Mbps, Gbps, Tbps; bare number treated as Mbps by the speed-color model | Reported negotiated speed. |
| `configured_speed` | Configured Speed | — | Reported configured speed. |
| `duplex` | Configured Duplex | — | Reported configured duplex. |
| `cable_status` | Cable Status | — | Reported cable status. |
| `faults` | Faults | — | Reported fault array (strings) or text; array supplies structured model faults. |

### VLANs

| Association | Display label | Typical unit | Interpretation |
|---|---|---|---|
| `pvid` | Default VLAN | — | VLAN ID; matches the parent unit VLAN definitions. |
| `tagged_vlans` | Tagged VLANs | — | Array of reported IDs or text containing numeric VLAN IDs; drives the tagged marker. |
| `untagged_vlans` | Untagged VLANs | — | Reported untagged VLAN IDs. |
| `acceptable_frames` | Acceptable Frames | — | Reported acceptable frames. |
| `ingress_filtering` | Ingress Filtering | — | Reported ingress filtering. |
| `vlan_priority` | VLAN Priority | — | Reported vlan priority. |
| `private_vlan_role` | Private VLAN Role | — | Reported private vlan role. |
| `primary_vlan` | Primary VLAN | — | Reported primary vlan. |
| `secondary_vlans` | Secondary VLANs | — | Reported secondary vlans. |

### PoE

| Association | Display label | Typical unit | Interpretation |
|---|---|---|---|
| `poe_enabled` | PoE Enabled | — | Normalized `disabled` disables PoE indication. |
| `poe_class` | PoE Class | — | Reported class `0` through `8`; determines delivering PoE color. |
| `poe_status` | PoE Power Status | — | `on`, `off`, `turning on`, or reported fault text. |
| `poe_limit` | PoE Limit | W | Reported positive limit in watts; combined with capacity for percentage reference. |
| `poe_priority` | PoE Priority | — | Reported poe priority. |
| `poe_power` | PoE Power | W | Reported poe power. |
| `poe_current` | PoE Current | mA | Reported poe current. |
| `poe_voltage` | PoE Voltage | V | Reported poe voltage. |
| `poe_faults` | PoE Faults | — | Reported poe faults. |
| `poe_blink_percentage` | PoE Blink Percentage | % | Explicit utilization percentage; takes precedence over derived percentage. |
| `poe_capacity` | PoE Capacity | W | Reported positive PSE capacity in watts. |
| `poe_standard` | PoE Standard | — | `af`, `at`, `bt3`, `bt4`, `802.3af`, `802.3at`, `802.3bt type 3`, `802.3bt type 4` supply fallback capacity. |

### Traffic

| Association | Display label | Typical unit | Interpretation |
|---|---|---|---|
| `rx_speed` | RX Speed | bps through Ybps | Reported rx speed. |
| `tx_speed` | TX Speed | bps through Ybps | Reported tx speed. |
| `rx_utilization_calculated` | RX Utilization | % | RX utilization, numeric percentage; higher of RX and TX controls activity. |
| `tx_utilization_calculated` | TX Utilization | % | TX utilization, numeric percentage; higher of RX and TX controls activity. |

### Statistics

| Association | Display label | Typical unit | Interpretation |
|---|---|---|---|
| `rx_bytes` | RX Total Data | B | Reported rx total data. |
| `tx_bytes` | TX Total Data | B | Reported tx total data. |
| `rx_total_packets` | RX Total Packets | packets | Reported rx total packets. |
| `tx_total_packets` | TX Total Packets | packets | Reported tx total packets. |
| `rx_errors` | RX Errors | count | Reported rx errors. |
| `tx_errors` | TX Errors | count | Reported tx errors. |
| `rx_discards` | RX Discards | count | Reported rx discards. |
| `tx_discards` | TX Discards | count | Reported tx discards. |

### Advanced

| Association | Display label | Typical unit | Interpretation |
|---|---|---|---|
| `mac_address` | MAC Address | — | Reported mac address. |
| `mtu` | MTU | B | Reported mtu. |
| `flow_control` | Flow Control | — | `enabled`, `disabled`; other values use the unknown color. |
| `last_connection_change` | Last Connection Change | s | Reported last connection change. |
| `port_isolation` | Port Isolation | — | Reported port isolation. |
| `eee` | Energy Efficiency (EEE) | — | Reported energy efficiency (eee). |
| `igmp_snooping` | IGMP Snooping | — | Reported igmp snooping. |
| `mld_snooping` | MLD Snooping | — | Reported mld snooping. |
| `loopback_state` | Loopback Detection | — | Reported loopback detection. |
| `dldp_protocol` | DLDP Status | — | Reported dldp status. |
| `stp_state` | STP State | — | Reported stp state. |
| `stp_role` | STP Role | — | Reported stp role. |
| `lag_membership` | LAG | — | Positive one- or two-digit group number, optionally prefixed with `LAG`; model also accepts no membership. |
| `lag_type` | LAG Type | — | `static`, `dynamic`, `lacp` determine the LAG pill. |
| `lacp_priority` | LACP Priority | — | Reported lacp priority. |
| `cable_distance` | Cable Distance | provider text or distance | Reported cable distance. |
| `lacp_status` | LACP Status | — | Reported lacp status. |
| `cable_a_distance` | Cable A Distance | distance; use source unit | Reported cable a distance. |
| `cable_a_status` | Cable A Status | — | Reported cable a status. |
| `cable_b_distance` | Cable B Distance | distance; use source unit | Reported cable b distance. |
| `cable_b_status` | Cable B Status | — | Reported cable b status. |
| `cable_c_distance` | Cable C Distance | distance; use source unit | Reported cable c distance. |
| `cable_c_status` | Cable C Status | — | Reported cable c status. |
| `cable_d_distance` | Cable D Distance | distance; use source unit | Reported cable d distance. |
| `cable_d_status` | Cable D Status | — | Reported cable d status. |

### Optical — Readings

| Association | Display label | Typical unit | Interpretation |
|---|---|---|---|
| `optical_module_status` | Module Status | — | `ready`, `data ready`, `normal`; `not ready`, `data not ready`, `fault`, `error` recognized. |
| `optical_loss_signal` | Loss of Signal | — | Asserted: `yes`, `true`, `loss`, `los`, `1`, `asserted`, `loss of signal`. |
| `optical_tx_fault` | Transmitter Fault | — | Asserted: `yes`, `true`, `fault`, `tx fault`, `1`, `asserted`. |
| `optical_temperature` | Temperature | °C | Reported temperature. |
| `optical_voltage` | Voltage | V | Reported voltage. |
| `optical_bias_current` | Bias Current | mA | Reported bias current. |
| `optical_rx_power` | RX Optical Power | dBm | Reported rx optical power. |
| `optical_tx_power` | TX Optical Power | dBm | Reported tx optical power. |

### Optical — Thresholds

| Association | Display label | Typical unit | Interpretation |
|---|---|---|---|
| `optical_temperature_low_alarm` | Temperature — Low Alarm | °C | Reported temperature — low alarm. |
| `optical_temperature_low_warning` | Temperature — Low Warning | °C | Reported temperature — low warning. |
| `optical_temperature_high_warning` | Temperature — High Warning | °C | Reported temperature — high warning. |
| `optical_temperature_high_alarm` | Temperature — High Alarm | °C | Reported temperature — high alarm. |
| `optical_voltage_low_alarm` | Voltage — Low Alarm | V | Reported voltage — low alarm. |
| `optical_voltage_low_warning` | Voltage — Low Warning | V | Reported voltage — low warning. |
| `optical_voltage_high_warning` | Voltage — High Warning | V | Reported voltage — high warning. |
| `optical_voltage_high_alarm` | Voltage — High Alarm | V | Reported voltage — high alarm. |
| `optical_bias_current_low_alarm` | Bias Current — Low Alarm | mA | Reported bias current — low alarm. |
| `optical_bias_current_low_warning` | Bias Current — Low Warning | mA | Reported bias current — low warning. |
| `optical_bias_current_high_warning` | Bias Current — High Warning | mA | Reported bias current — high warning. |
| `optical_bias_current_high_alarm` | Bias Current — High Alarm | mA | Reported bias current — high alarm. |
| `optical_rx_power_low_alarm` | RX Optical Power — Low Alarm | dBm | Reported rx optical power — low alarm. |
| `optical_rx_power_low_warning` | RX Optical Power — Low Warning | dBm | Reported rx optical power — low warning. |
| `optical_rx_power_high_warning` | RX Optical Power — High Warning | dBm | Reported rx optical power — high warning. |
| `optical_rx_power_high_alarm` | RX Optical Power — High Alarm | dBm | Reported rx optical power — high alarm. |
| `optical_tx_power_low_alarm` | TX Optical Power — Low Alarm | dBm | Reported tx optical power — low alarm. |
| `optical_tx_power_low_warning` | TX Optical Power — Low Warning | dBm | Reported tx optical power — low warning. |
| `optical_tx_power_high_warning` | TX Optical Power — High Warning | dBm | Reported tx optical power — high warning. |
| `optical_tx_power_high_alarm` | TX Optical Power — High Alarm | dBm | Reported tx optical power — high alarm. |

### Optical — Alarms

| Association | Display label | Typical unit | Interpretation |
|---|---|---|---|
| `optical_temperature_alarm` | Temperature | — | Reported state ending in `alarm` or `warning` drives optical indication. |
| `optical_voltage_alarm` | Voltage | — | Reported state ending in `alarm` or `warning` drives optical indication. |
| `optical_bias_current_alarm` | Bias Current | — | Reported state ending in `alarm` or `warning` drives optical indication. |
| `optical_rx_power_alarm` | RX Optical Power | — | Reported state ending in `alarm` or `warning` drives optical indication. |
| `optical_tx_power_alarm` | TX Optical Power | — | Reported state ending in `alarm` or `warning` drives optical indication. |

## Formatting and state interpretation

- `speed`, `configured_speed`, `rx_speed` and `tx_speed` are displayed using decimal scaling from recognized source units `bps`, `kbps`, `Mbps`, `Gbps`, `Tbps`, `Pbps`, `Ebps`, `Zbps`, `Ybps`. The link-speed color model recognizes the negotiated speed from `speed`; a bare numeric value is interpreted as Mbps.
- `rx_bytes` and `tx_bytes` use decimal data units `B`, `KB`, `MB`, `GB`, `TB`, `PB`, `EB`, `ZB`, `YB`.
- Numeric presentation uses up to three decimals, no trailing zeros and comma thousands separators. Packet totals may be scaled by powers of 1,000. Text and unknown/unavailable readings are not converted to invented numbers.
- Utilization uses percentages; link blinking uses the maximum of the available finite RX and TX utilization values. PoE blinking uses an explicit percentage when present or derives it from power and capacity. The display clamps model percentages to 0–100.
- Optical threshold values are displayed as supplied. The predefined optical indication uses reported alarms and module/LOS/TX-fault status; it does not infer threshold alarms from raw measurements.

See [Ethernet Port Definitions](ethernet-port.md) and [graphics behavior](ethernet-port-graphics.md).
