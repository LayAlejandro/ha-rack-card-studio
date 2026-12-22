# Ethernet Port Definitions

An Ethernet Port Definition identifies an active RJ45 or SFP hardware port and associates it with Home Assistant entities. Definitions are stored in the RackCardStudio registry, independently of the clusters that display them. A Cluster Card owns its graphical positions, numbering, orientation, descriptions, placement and interactions. A port definition does not require a separate dashboard card or a permanent YAML file.

## Configuration parameters

All parameter names and enumerated values are case-sensitive.

| Parameter | Required | Default | Accepted values / range |
|---|---|---|---|
| `port_id` | Generated | Next committed Ethernet Port identity | `epc_rj45_N` or `epc_sfp_N`, where `N` is a positive integer without leading zeros. `0` is reserved for built-ins. Do not include this field in a create, update or replace record. |
| `port_name` | Yes | None | 3–32 characters; shared name rules and case-insensitive uniqueness within `ethernet_ports`. |
| `port_type` | Yes, in stored definition | Set from the action item's `type` | `rj45`, `sfp`. If explicitly included in `record`, it must match `type`. |
| `jack_mode` | No | `default` | `default`, `flow`. Controls the jack background, not the jack outline. |
| `alternate_mode` | No | RJ45: `poe`; SFP: `optical` | `default`, `flow`, `poe`, `optical` for either port type. |
| `entities` | No | `{}` | Mapping of the 100 exact [association keys](ethernet-port-associations.md) to entity references. All associations are optional; omit unconfigured fields. |
| `entity_units` | No | Omitted | Optional unit metadata for the same association keys; see [binding syntax](ethernet-port-associations.md#binding-syntax). |
| `default_colors` | No | `{}` | Mapping of any of the nine [zone names](ethernet-port-graphics.md#color-zones) to six-digit RGB hex strings, with or without `#`. |
| `blink_enabled` | No | `true` | `true`, `false`. Controls animation for all zones. |
| `blink_timing` | No | `{}` | Mapping of zone names to timing settings. See [timing](ethernet-port-graphics.md#blink-timing). |
| `zone_overrides` | No | `{}` | Mapping of zone names to fixed or entity-driven colors and blinking settings. See [overrides](ethernet-port-graphics.md#independent-zone-overrides). |
| `status_maps` | No | `{}` | Mapping of association keys to mappings of raw state text to replacement state text. Replacement strings: 0–512 characters. Matching ignores surrounding whitespace and case; first matching entry wins. |
| `fault_rules` | No | `[]` | Ordered list of entity-driven fault rules. See below. |
| `pill_labels` | No | `{}` | Optional independent label sources for `top`, `bottom`, `number`. See [pill labels](ethernet-port-graphics.md#pill-labels). |

Names, IDs, transaction limits and component operations use [shared validation](validation.md), [identifiers](identifiers.md) and [registry operations](registry-operations.md). Unrecognized parameters and association keys are rejected. Port descriptions belong to the cluster, not to Ethernet Port Definitions.

## Built-in definitions

| `port_id` | `port_name` | `port_type` |
|---|---|---|
| `epc_rj45_0` | Generic RJ45 | `rj45` |
| `epc_sfp_0` | Generic SFP | `sfp` |

The two built-ins are read-only definitions and have no sensor associations or custom behavior. Their names and IDs are reserved. A compatible generic definition can be reused at any position. Active generic positions use the standard active renderer with no bound readings. Passive patch panel and console connectors use their own connector definitions, not Ethernet Port Definitions.

## Create and query

Enable the integration following [installation](../installation.md). Open **Settings → Tools → Actions**, use the YAML input, and run:

```yaml
action: rackcardstudio.create
data:
  request_id: create-example-port-01
  items:
    - category: ethernet_ports
      type: rj45
      record:
        port_name: Example RJ45 Port
```

The response supplies the assigned ID. Use a different request token for a new operation; retry the identical request with its original token. The registry rejects duplicate names. Ordinary creation does not reuse committed numeric IDs after deletion; explicit backup restoration can recover an absent original ID.

```yaml
action: rackcardstudio.query
data:
  category: ethernet_ports
  type: rj45
```

The type filter accepts `rj45` or `sfp`. Omit it to query both. The response contains a registry revision and the compatible definitions, including the generic port unless `include_generic: false` is supplied.

Use `rackcardstudio.update` with the existing ID to replace supplied top-level properties, `rackcardstudio.replace` to replace a complete definition, and `rackcardstudio.delete` to remove an unreferenced definition. `rackcardstudio.import` creates multiple definitions atomically; `rackcardstudio.export` returns YAML. See the [complete operation syntax](registry-operations.md) and [catalog](registry-operations.md).

A type change retains the numeric identity and reconstructs the ID. In an update, omitted properties retain their existing values, including any mode; a replace applies the new type's defaults to omitted optional properties. A conflicting stored reference causes the entire operation to be rejected.

## Associations and custom behavior

Each entry in `entities` refers to a user's actual HA entity or attribute. Entity bindings may come from any integration. The predefined graphics model interprets normalized values; `status_maps` can translate provider-specific values without changing the raw values displayed in the information popup. For example, map a provider's `up` state to `connected` under `status`, or `on` to `enabled` under `admin_status`.

All nine color zones can be overridden regardless of the preset modes. A zone can use a static RGB hex value or a reading from an arbitrary entity and can blink using a static or entity-supplied percentage. The [graphics reference](ethernet-port-graphics.md) lists every option and explains precedence and fallbacks. [Conditional graphical rules](visual-rules.md) support direct numeric comparisons, exact values and activity percentages without extra sensors.

### Fault rules

Each item in `fault_rules` is a mapping:

| Field | Required | Default | Accepted values |
|---|---|---|---|
| `entity` | Yes | None | Entity or attribute reference, as defined in the association reference. |
| `values` | Yes | None | Nonempty list of strings, each 0–512 characters; compare normalized state text. Quote YAML values that would otherwise be parsed as numbers or booleans. |
| `name` | No | Entity reference | Plain text, 0–512 characters, shared description rules. |
| `zone` | No | Omitted | Any of the nine zone names. A matching rule sets that zone to solid red in the predefined model. |

Matching rules add a model fault message. Explicit `zone_overrides` are applied after the predefined model, so a user-defined color or animation can supersede a preset indication, including a fault color. These settings affect visualization, not hardware commands.

## Information popups

Information popups use configured associations only. Missing entities or missing/null attributes are displayed as unavailable; a supplied unknown state is shown as unknown. Named attributes are not suppressed by the parent state. Unconfigured fields are omitted. Names, values and labels are rendered as text.

## Examples

- [Ethernet Port actions and static zone overrides](../../examples/ethernet-ports.yaml)
- [Generic switch ports 47 and 48](../../examples/generic-switch-example.yaml)
- [Shared registry actions](../../examples/registry-operations.yaml)

## Exact record field specifications

Common fields apply to all types unless overridden below. Required refers to a full definition after the action supplies the type. Conditional requirements and effective defaults are explained above. Derived values are registry-managed. Length means characters or collection entries as applicable. Bounds are inclusive. Patterns require a full match.

### Common record properties

| Field / nested location | Specification |
|---|---|
| `port_name` | Type: string; Required: Yes; Format: `"name"` |
| `jack_mode` | Type: string; Required: No; conditional rules may apply; Default: `"default"`; Accepted values: `"default"`, `"flow"` |
| `entities` | Type: object; Required: No; conditional rules may apply; Default: `{}`; Other keys: Rejected |
| `entities` → `acceptable_frames`, `admin_status`, `alias`, `cable_a_distance`, `cable_a_status`, `cable_b_distance`, `cable_b_status`, `cable_c_distance`, `cable_c_status`, `cable_d_distance`, `cable_d_status`, `cable_distance`, `cable_status`, `configured_speed`, `dldp_protocol`, `duplex`, `eee`, `faults`, `flow_control`, `health`, `igmp_snooping`, `ingress_filtering`, `lacp_priority`, `lacp_status`, `lag_membership`, `lag_type`, `last_connection_change`, `loopback_state`, `mac_address`, `mld_snooping`, `mtu`, `optical_bias_current`, `optical_bias_current_alarm`, `optical_bias_current_high_alarm`, `optical_bias_current_high_warning`, `optical_bias_current_low_alarm`, `optical_bias_current_low_warning`, `optical_loss_signal`, `optical_module_status`, `optical_rx_power`, `optical_rx_power_alarm`, `optical_rx_power_high_alarm`, `optical_rx_power_high_warning`, `optical_rx_power_low_alarm`, `optical_rx_power_low_warning`, `optical_temperature`, `optical_temperature_alarm`, `optical_temperature_high_alarm`, `optical_temperature_high_warning`, `optical_temperature_low_alarm`, `optical_temperature_low_warning`, `optical_tx_fault`, `optical_tx_power`, `optical_tx_power_alarm`, `optical_tx_power_high_alarm`, `optical_tx_power_high_warning`, `optical_tx_power_low_alarm`, `optical_tx_power_low_warning`, `optical_voltage`, `optical_voltage_alarm`, `optical_voltage_high_alarm`, `optical_voltage_high_warning`, `optical_voltage_low_alarm`, `optical_voltage_low_warning`, `poe_blink_percentage`, `poe_capacity`, `poe_class`, `poe_current`, `poe_enabled`, `poe_faults`, `poe_limit`, `poe_power`, `poe_priority`, `poe_standard`, `poe_status`, `poe_voltage`, `port_isolation`, `primary_vlan`, `private_vlan_role`, `pvid`, `rx_bytes`, `rx_discards`, `rx_errors`, `rx_speed`, `rx_total_packets`, `rx_utilization_calculated`, `secondary_vlans`, `speed`, `status`, `stp_role`, `stp_state`, `tagged_vlans`, `tx_bytes`, `tx_discards`, `tx_errors`, `tx_speed`, `tx_total_packets`, `tx_utilization_calculated`, `untagged_vlans`, `vlan_priority` | Type: string; Required: No; conditional rules may apply; Maximum length: 512; Full-match pattern: `"[a-z][a-z0-9_]*\\.[a-z0-9_]+(?::[^\\x00-\\x1f\\x7f:]+)?"` |
| `default_colors` | Type: object; Required: No; conditional rules may apply; Default: `{}`; Other keys: Rejected |
| `default_colors` → `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status` | Type: string; Required: No; conditional rules may apply; Full-match pattern: `"#?[0-9a-fA-F]{6}"` |
| `blink_enabled` | Type: boolean; Required: No; conditional rules may apply; Default: `true` |
| `blink_timing` | Type: object; Required: No; conditional rules may apply; Default: `{}`; Other keys: Rejected |
| `blink_timing` → `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status` | Type: object; Required: No; conditional rules may apply; Other keys: Rejected |
| `blink_timing` → `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status` → `alternate_color` | Type: string; Required: No; conditional rules may apply; Full-match pattern: `"#?[0-9a-fA-F]{6}"` |
| `blink_timing` → `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status` → `alternate_cycles`, `alternate_steps` | Type: integer; Required: No; conditional rules may apply; Minimum: 0; Maximum: 5 |
| `blink_timing` → `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status` → `cycles`, `steps` | Type: integer; Required: No; conditional rules may apply; Minimum: 1; Maximum: 5 |
| `blink_timing` → `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status` → `rate` | Type: integer; Required: No; conditional rules may apply; Minimum: 2500; Maximum: 10000 |
| `zone_overrides` | Type: object; Required: No; conditional rules may apply; Default: `{}`; Other keys: Rejected |
| `zone_overrides` → `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status` | Type: object; Required: No; conditional rules may apply; Other keys: Rejected |
| `zone_overrides` → `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status` → `alternate_color`, `background`, `color` | Type: string; Required: No; conditional rules may apply; Full-match pattern: `"#?[0-9a-fA-F]{6}"` |
| `zone_overrides` → `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status` → `alternate_color_entity`, `background_entity`, `color_entity`, `percentage_entity` | Type: string; Required: No; conditional rules may apply; Maximum length: 512; Full-match pattern: `"[a-z][a-z0-9_]*\\.[a-z0-9_]+(?::[^\\x00-\\x1f\\x7f:]+)?"` |
| `zone_overrides` → `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status` → `alternate_cycles`, `alternate_steps` | Type: integer; Required: No; conditional rules may apply; Minimum: 0; Maximum: 5 |
| `zone_overrides` → `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status` → `cycles`, `steps` | Type: integer; Required: No; conditional rules may apply; Minimum: 1; Maximum: 5 |
| `zone_overrides` → `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status` → `percentage` | Type: number; Required: No; conditional rules may apply; Minimum: 0; Maximum: 100 |
| `zone_overrides` → any of the nine zones → `rules` | Optional ordered rule list; see the [complete rule fields](visual-rules.md#rule-fields). |
| `entity_units` | Optional object; only the 100 association keys; exact unit values are specified in [binding syntax](ethernet-port-associations.md#binding-syntax). |
| `zone_overrides` → `alternate-status`, `jack-bg`, `jack-outline`, `link-status`, `outer-outline`, `pill-bg`, `pill-text`, `port-bg`, `trunk-status` → `rate` | Type: integer; Required: No; conditional rules may apply; Minimum: 2500; Maximum: 10000 |
| `status_maps` | Type: object; Required: No; conditional rules may apply; Default: `{}`; Other keys: Rejected |
| `status_maps` → `acceptable_frames`, `admin_status`, `alias`, `cable_a_distance`, `cable_a_status`, `cable_b_distance`, `cable_b_status`, `cable_c_distance`, `cable_c_status`, `cable_d_distance`, `cable_d_status`, `cable_distance`, `cable_status`, `configured_speed`, `dldp_protocol`, `duplex`, `eee`, `faults`, `flow_control`, `health`, `igmp_snooping`, `ingress_filtering`, `lacp_priority`, `lacp_status`, `lag_membership`, `lag_type`, `last_connection_change`, `loopback_state`, `mac_address`, `mld_snooping`, `mtu`, `optical_bias_current`, `optical_bias_current_alarm`, `optical_bias_current_high_alarm`, `optical_bias_current_high_warning`, `optical_bias_current_low_alarm`, `optical_bias_current_low_warning`, `optical_loss_signal`, `optical_module_status`, `optical_rx_power`, `optical_rx_power_alarm`, `optical_rx_power_high_alarm`, `optical_rx_power_high_warning`, `optical_rx_power_low_alarm`, `optical_rx_power_low_warning`, `optical_temperature`, `optical_temperature_alarm`, `optical_temperature_high_alarm`, `optical_temperature_high_warning`, `optical_temperature_low_alarm`, `optical_temperature_low_warning`, `optical_tx_fault`, `optical_tx_power`, `optical_tx_power_alarm`, `optical_tx_power_high_alarm`, `optical_tx_power_high_warning`, `optical_tx_power_low_alarm`, `optical_tx_power_low_warning`, `optical_voltage`, `optical_voltage_alarm`, `optical_voltage_high_alarm`, `optical_voltage_high_warning`, `optical_voltage_low_alarm`, `optical_voltage_low_warning`, `poe_blink_percentage`, `poe_capacity`, `poe_class`, `poe_current`, `poe_enabled`, `poe_faults`, `poe_limit`, `poe_power`, `poe_priority`, `poe_standard`, `poe_status`, `poe_voltage`, `port_isolation`, `primary_vlan`, `private_vlan_role`, `pvid`, `rx_bytes`, `rx_discards`, `rx_errors`, `rx_speed`, `rx_total_packets`, `rx_utilization_calculated`, `secondary_vlans`, `speed`, `status`, `stp_role`, `stp_state`, `tagged_vlans`, `tx_bytes`, `tx_discards`, `tx_errors`, `tx_speed`, `tx_total_packets`, `tx_utilization_calculated`, `untagged_vlans`, `vlan_priority` | Type: object; Required: No; conditional rules may apply; Other keys: Allowed, with the value specification below |
| `status_maps` → `acceptable_frames`, `admin_status`, `alias`, `cable_a_distance`, `cable_a_status`, `cable_b_distance`, `cable_b_status`, `cable_c_distance`, `cable_c_status`, `cable_d_distance`, `cable_d_status`, `cable_distance`, `cable_status`, `configured_speed`, `dldp_protocol`, `duplex`, `eee`, `faults`, `flow_control`, `health`, `igmp_snooping`, `ingress_filtering`, `lacp_priority`, `lacp_status`, `lag_membership`, `lag_type`, `last_connection_change`, `loopback_state`, `mac_address`, `mld_snooping`, `mtu`, `optical_bias_current`, `optical_bias_current_alarm`, `optical_bias_current_high_alarm`, `optical_bias_current_high_warning`, `optical_bias_current_low_alarm`, `optical_bias_current_low_warning`, `optical_loss_signal`, `optical_module_status`, `optical_rx_power`, `optical_rx_power_alarm`, `optical_rx_power_high_alarm`, `optical_rx_power_high_warning`, `optical_rx_power_low_alarm`, `optical_rx_power_low_warning`, `optical_temperature`, `optical_temperature_alarm`, `optical_temperature_high_alarm`, `optical_temperature_high_warning`, `optical_temperature_low_alarm`, `optical_temperature_low_warning`, `optical_tx_fault`, `optical_tx_power`, `optical_tx_power_alarm`, `optical_tx_power_high_alarm`, `optical_tx_power_high_warning`, `optical_tx_power_low_alarm`, `optical_tx_power_low_warning`, `optical_voltage`, `optical_voltage_alarm`, `optical_voltage_high_alarm`, `optical_voltage_high_warning`, `optical_voltage_low_alarm`, `optical_voltage_low_warning`, `poe_blink_percentage`, `poe_capacity`, `poe_class`, `poe_current`, `poe_enabled`, `poe_faults`, `poe_limit`, `poe_power`, `poe_priority`, `poe_standard`, `poe_status`, `poe_voltage`, `port_isolation`, `primary_vlan`, `private_vlan_role`, `pvid`, `rx_bytes`, `rx_discards`, `rx_errors`, `rx_speed`, `rx_total_packets`, `rx_utilization_calculated`, `secondary_vlans`, `speed`, `status`, `stp_role`, `stp_state`, `tagged_vlans`, `tx_bytes`, `tx_discards`, `tx_errors`, `tx_speed`, `tx_total_packets`, `tx_utilization_calculated`, `untagged_vlans`, `vlan_priority` → Additional mapping value | Type: string; Maximum length: 512 |
| `fault_rules` | Type: array; Required: No; conditional rules may apply; Default: `[]` |
| `fault_rules` → Array item | Type: object; Other keys: Rejected |
| `fault_rules` → Array item → `entity` | Type: string; Required: Yes; Maximum length: 512; Full-match pattern: `"[a-z][a-z0-9_]*\\.[a-z0-9_]+(?::[^\\x00-\\x1f\\x7f:]+)?"` |
| `fault_rules` → Array item → `name` | Type: string; Required: No; conditional rules may apply; Format: `"description"` |
| `fault_rules` → Array item → `values` | Type: array; Required: Yes; Minimum length: 1 |
| `fault_rules` → Array item → `values` → Array item | Type: string; Maximum length: 512 |
| `fault_rules` → Array item → `zone` | Type: string; Required: No; conditional rules may apply; Accepted values: `"outer-outline"`, `"jack-outline"`, `"port-bg"`, `"jack-bg"`, `"alternate-status"`, `"link-status"`, `"trunk-status"`, `"pill-bg"`, `"pill-text"` |
| `pill_labels` | Type: object; Required: No; conditional rules may apply; Default: `{}`; Other keys: Rejected |
| `pill_labels` → `bottom`, `top` | Type: object; Required: No; conditional rules may apply; Other keys: Rejected |
| `pill_labels` → `bottom`, `top` → `entity` | Type: string; Required: No; conditional rules may apply; Maximum length: 512; Full-match pattern: `"[a-z][a-z0-9_]*\\.[a-z0-9_]+(?::[^\\x00-\\x1f\\x7f:]+)?"` |
| `pill_labels` → `bottom`, `top` → `text` | Type: string; Required: No; conditional rules may apply; Maximum length: 1; Format: `"description"` |
| `pill_labels` → `number` | Type: object; Required: No; conditional rules may apply; Other keys: Rejected |
| `pill_labels` → `number` → `entity` | Type: string; Required: No; conditional rules may apply; Maximum length: 512; Full-match pattern: `"[a-z][a-z0-9_]*\\.[a-z0-9_]+(?::[^\\x00-\\x1f\\x7f:]+)?"` |
| `pill_labels` → `number` → `text` | Type: string; Required: No; conditional rules may apply; Maximum length: 2; Format: `"description"` |

### Type `rj45`

| Field / nested location | Specification |
|---|---|
| `alternate_mode` | Type: string; Required: No; conditional rules may apply; Default: `"poe"`; Accepted values: `"default"`, `"flow"`, `"poe"`, `"optical"` |
| `port_type` | Type: string; Required: Yes; Accepted values: `"rj45"`; Location: Selected by the create item type; record type, if supplied, must agree |

### Type `sfp`

| Field / nested location | Specification |
|---|---|
| `alternate_mode` | Type: string; Required: No; conditional rules may apply; Default: `"optical"`; Accepted values: `"default"`, `"flow"`, `"poe"`, `"optical"` |
| `port_type` | Type: string; Required: Yes; Accepted values: `"sfp"`; Location: Selected by the create item type; record type, if supplied, must agree |
