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
| `default_colors` | No | `{}` | Mapping of any of the nine [zone names](ethernet-port-graphics.md#color-zones) to six-digit RGB hex strings, with or without `#`. |
| `blink_enabled` | No | `true` | `true`, `false`. Controls animation for all zones. |
| `blink_timing` | No | `{}` | Mapping of zone names to timing settings. See [timing](ethernet-port-graphics.md#blink-timing). |
| `zone_overrides` | No | `{}` | Mapping of zone names to fixed or entity-driven colors and blinking settings. See [overrides](ethernet-port-graphics.md#independent-zone-overrides). |
| `status_maps` | No | `{}` | Mapping of association keys to mappings of raw state text to replacement state text. Replacement strings: 0–512 characters. Matching ignores surrounding whitespace and case; first matching entry wins. |
| `fault_rules` | No | `[]` | Ordered list of entity-driven fault rules. See below. |
| `pill_labels` | No | `{}` | Optional independent label sources for `top`, `bottom`, `number`. See [pill labels](ethernet-port-graphics.md#pill-labels). |

Names, IDs, transaction limits and component operations use [shared validation](registry/validation.md), [identifiers](registry/identifiers.md) and [registry operations](registry/operations.md). Unrecognized parameters and association keys are rejected. Port descriptions belong to the cluster, not to Ethernet Port Definitions.

## Built-in definitions

| `port_id` | `port_name` | `port_type` |
|---|---|---|
| `epc_rj45_0` | Generic RJ45 | `rj45` |
| `epc_sfp_0` | Generic SFP | `sfp` |

The two built-ins are read-only definitions and have no sensor associations or custom behavior. Their names and IDs are reserved. A compatible generic definition can be reused at any position. Active generic positions use the standard active renderer with no bound readings. Passive patch panel and console connectors use their own connector definitions, not Ethernet Port Definitions.

## Create and query

Enable the integration following [installation](installation.md). Open **Tools → Actions**, use the YAML input, and run:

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

The response supplies the assigned ID. Use a different request token for a new operation; retry the identical request with its original token. The registry rejects duplicate names and does not reuse committed numeric IDs after deletion.

```yaml
action: rackcardstudio.query
data:
  category: ethernet_ports
  type: rj45
```

The type filter accepts `rj45` or `sfp`. Omit it to query both. The response contains a registry revision and the compatible definitions, including the generic port unless `include_generic: false` is supplied.

Use `rackcardstudio.update` with the existing ID to replace supplied top-level properties, `rackcardstudio.replace` to replace a complete definition, and `rackcardstudio.delete` to remove an unreferenced definition. `rackcardstudio.import` creates multiple definitions atomically; `rackcardstudio.export` returns YAML. See the [complete operation syntax](registry/operations.md) and [catalog](registry/catalog.md).

A type change retains the numeric identity and reconstructs the ID. In an update, omitted properties retain their existing values, including any mode; a replace applies the new type's defaults to omitted optional properties. A conflicting stored reference causes the entire operation to be rejected.

## Associations and custom behavior

Each entry in `entities` refers to a user's actual HA entity or attribute. Entity bindings may come from any integration. The predefined graphics model interprets normalized values; `status_maps` can translate provider-specific values without changing the raw values displayed in the information popup. For example, map a provider's `up` state to `connected` under `status`, or `on` to `enabled` under `admin_status`.

All nine color zones can be overridden regardless of the preset modes. A zone can use a static RGB hex value or a reading from an arbitrary entity and can blink using a static or entity-supplied percentage. The [graphics reference](ethernet-port-graphics.md) lists every option and explains precedence and fallbacks.

### Fault rules

Each item in `fault_rules` is a mapping:

| Field | Required | Default | Accepted values |
|---|---|---|---|
| `entity` | Yes | None | Entity or attribute reference, as defined in the association reference. |
| `values` | Yes | None | Nonempty list of strings, each 0–512 characters; compare normalized state text. Quote YAML values that would otherwise be parsed as numbers or booleans. |
| `name` | No | Entity reference | Plain text, 0–512 characters, shared description rules. |
| `zone` | No | Omitted | Any of the nine zone names. A matching rule sets that zone to solid red in the predefined model. |

Matching rules add a model fault message. Explicit `zone_overrides` are applied after the predefined model, so a user-defined color or animation can supersede a preset indication, including a fault color. These settings affect visualization, not hardware commands.

## Information and integration interface

The renderer adapter exposes `RackCardStudioEthernetPorts` in `ethernet-port.js`:

| Method | Purpose |
|---|---|
| `catalog(hass, type)` | Request the administrator-only filtered registry catalog. `type`: `rj45` or `sfp`; returns the matching definition records. |
| `options(definition, placement)` | Convert a definition into the active renderer's options. |
| `popup(definition, placement)` | Build configured information groups; returns `null` when no association exists. |
| `model(hass, definition, placement)` | Compute the current color zones, animation arguments, pill labels, faults and notices from a definition and placement. |

`placement` is supplied by the displaying component. `port` is a required positive integer for `options` and `model`; `orientation` accepts `above` or `below` (default `above`), `language` accepts `en` or `es` (default `en`), `registry_switch` supplies unit VLAN definitions in the existing renderer format, and `popup` is `true` or `false` (default false). Optional `title` supplies popup text. For the existing optional JetStream polling adapter, `backend: true` requires an explicit positive `backend_port` distinct from the displayed number when necessary; `backend_prefix` defaults to `jetstream`. Generic ports do not enable polling. These arguments describe placement or renderer integration, not stored port properties.

Information popups use configured associations only. Missing or unavailable configured entities are displayed as unavailable; an unknown state is shown as unknown. Unconfigured fields are omitted. Names, values and labels are rendered as text.

## Examples

- [Ethernet Port actions and static zone overrides](../examples/ethernet-ports.yaml)
- [Generic switch ports 47 and 48](../examples/generic-switch-example.yaml)
- [Shared registry actions](../examples/registry-operations.yaml)
