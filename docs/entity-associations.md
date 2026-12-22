# Using your own Home Assistant entities

RackCardStudio separates the physical representation of equipment from its live data. You supply the entities already available in your Home Assistant installation, regardless of manufacturer or integration. RackCardStudio does not discover equipment, poll hardware or create the underlying sensors. It uses HA's current states and attributes. You can also use template entities and helpers to calculate values or normalize data from different sources.

See [live data and graphical updates](technical/live-data.md) for how changes reach the cards. RackCardStudio validates configuration, not sensor functionality. Named attributes are independent of the parent state. All live associations are optional. You can build a complete graphical rack before adding any live data, and combine monitored equipment with passive patch panels, blank panels and other static components.

## 1. Find your entities

Install and activate RackCardStudio following [installation](installation.md). Make sure the integrations that supply your equipment's data are already configured. In **Settings → Tools → States**, find the entities you want to display and check their current states, attributes and units. Copy their exact entity IDs, not their friendly names.

| Equipment | Examples of information to supply |
|---|---|
| Switch or router | Link status, speed, PoE, VLANs, traffic and bandwidth |
| NAS or server | Storage, CPU, memory, temperature and health |
| UPS or power distribution unit | Battery, load, voltage, power and outlet controls |
| Patch panel | Static connector descriptions and information; no entities required |

For live information, use active Ethernet Port Definitions, Table Panels or Card Panels. Passive connector descriptions and Media Panels do not provide live entity bindings. Units and Racks assemble Clusters containing Panels; their layout does not need duplicate entity assignments.

The examples below use illustrative entity IDs. Replace them with your own. Run each action in **Settings → Tools → Actions**, using YAML mode, as an HA administrator. Enable the response option if offered, and use the IDs returned in `results`. For each new mutation use a unique `request_id`; use the same ID and identical input only when retrying that operation.

## 2. Bind live Ethernet port readings

An Ethernet Port Definition describes one physical active RJ45 or SFP port. Its `entities` mapping associates RackCardStudio's predefined reading keys with your own entities. There are 100 optional keys; see the [complete association catalog](technical/ethernet-port-associations.md). An entity can supply its state or a named attribute with the `entity_id:attribute` syntax. For direct Ethernet references, an existing `value` attribute takes precedence over the state.

The following example assumes a link sensor that reports `on` or `off`, a speed sensor, and a sensor with a `tagged_vlans` attribute. The `status_maps` entry translates the link state into the predefined graphics model's expected values without changing the source entity or its raw popup reading.

```yaml
action: rackcardstudio.create
data:
  request_id: entity-guide-port-01
  items:
    - category: ethernet_ports
      type: rj45
      record:
        port_name: Example Live Port
        entities:
          status: binary_sensor.example_port_link
          speed: sensor.example_port_speed
          tagged_vlans: sensor.example_port:tagged_vlans
        status_maps:
          status:
            'on': connected
            'off': disconnected
```

Use the returned port ID in a switch cluster. For example, if the returned ID is `epc_rj45_1`:

```yaml
action: rackcardstudio.create
data:
  request_id: entity-guide-cluster-01
  items:
    - category: clusters
      type: swi
      record:
        cluster_name: Example Live Switch
        port_type: rj45
        rows: 1
        columns: 2
        show_port_numbers: true
        ports:
          R01C01:
            port_id: epc_rj45_1
            description: Live port
          R01C02:
            port_id: epc_rj45_0
            description: Generic port
```

The second position uses the built-in generic RJ45 definition with no live associations. Add a manual dashboard card using the cluster ID returned by the action:

```yaml
type: custom:rackcardstudio-cluster
cluster_id: cid_swi_1
```

The configured port uses the available readings for its graphics and information popup. The generic port remains a graphical representation. For SFP hardware use `sfp` definitions and a matching SFP cluster. You can configure custom entity-driven colors, blinking, labels and fault rules independently of the preset interpretation; see [Ethernet Port Definitions](technical/ethernet-port.md) and [graphics and overrides](technical/ethernet-port-graphics.md).

A configured port is reusable across independent clusters, so its live associations only need to be configured once. These graphics indicate state; they do not send hardware commands.

## 3. Display live equipment information in a Table Panel

A Table Panel can display values from any supported HA entity reference. Define named `bindings` and insert their values in the HTML text using `{{key}}`. Optional `data-color` or `data-background` attributes select a binding's color map. These placeholders are RackCardStudio bindings, not Jinja templates. Use [conditional graphical rules](technical/visual-rules.md) for direct numeric comparisons, custom colors and activity blinking; use source-provided values or template entities only when a calculation is not supported by those rules.

This example displays a NAS temperature, storage reading and binary alarm. Use your own entities and adjust the labels or units to match their data.

```yaml
action: rackcardstudio.create
data:
  request_id: entity-guide-table-01
  items:
    - category: panels
      type: table
      record:
        panel_name: Example NAS Readings
        unit_size: 1
        width: 240
        components:
          - width: 230
            height: 148
            css: |
              table { width: 100%; font-size: 12px; }
              .reading { text-align: right; }
            html: |
              <table>
                <tr><th colspan="2">NAS status</th></tr>
                <tr><td>Temperature</td><td class="reading">{{temperature}}</td></tr>
                <tr><td>Storage used (%)</td><td class="reading">{{storage}}</td></tr>
                <tr><td>Alarm</td><td class="reading" data-color="alarm">{{alarm}}</td></tr>
              </table>
            bindings:
              temperature:
                entity: sensor.example_nas_temperature
              storage:
                entity: sensor.example_nas_storage:used_percent
              alarm:
                entity: binary_sensor.example_nas_alarm
                colors:
                  'on': '#FF0000'
                  'off': '#00CC66'
                fallback_color: '#999999'
```

Use the returned panel ID in a manual dashboard card:

```yaml
type: custom:rackcardstudio-panel
panel_id: panel_table_1
```

The panel updates with HA state changes. Binding values are inserted as text, not HTML or executable code. Color maps match exact string values. See [Panel Cards](technical/panel-card.md#table-panel_table_) for supported HTML, CSS, geometry and bindings.

## 4. Embed an HA card for live readings or controls

A Card Panel embeds a standard HA card configuration. Use a native card or an already-installed custom card, including its normal entity references and supported actions. This example uses a native button card for a switch entity representing an outlet. The tap action opens more information instead of immediately toggling power.

```yaml
action: rackcardstudio.create
data:
  request_id: entity-guide-card-01
  items:
    - category: panels
      type: card
      record:
        panel_name: Example Outlet Control
        unit_size: 1
        width: 240
        components:
          - width: 230
            height: 148
            config:
              type: button
              entity: switch.example_pdu_outlet
              name: PDU outlet
              show_state: true
              tap_action:
                action: more-info
```

Use the returned ID in a manual dashboard card:

```yaml
type: custom:rackcardstudio-panel
panel_id: panel_card_2
```

The card retains its own styling, behavior and HA permissions. Size the component to fit its panel; larger cards may be clipped. Card configuration belongs under `config`, not under Table Panel `bindings`. See [Card Panels](technical/panel-card.md#card-panel_card_).

## 5. Assemble the equipment and rack

Once your Cluster or Panel works independently, place a Panel inside a Cluster, then place the Cluster inside a compatible Unit and then place the Unit in a Rack. The same live associations remain in effect; there is no need to copy the entity IDs into each containing card. See [Unit Cards](technical/unit-card.md), [Rack Cards](technical/rack-card.md) and the [complete Unit and Rack example](../examples/unit-rack-registry.yaml).

## 6. Associate your entities with imported equipment

Portable equipment definitions preserve the graphical layout and authored content but deliberately omit structured local entity bindings, private descriptions, VLAN names and assignments. Indicator and Ethernet graphical rule logic is retained without local references; table binding maps are removed. Authored markup and embedded card configuration are retained and must be reviewed for private content. See [equipment sharing](equipment-library.md).

After importing a portable Unit with `rackcardstudio.import_unit`, note the newly assigned local IDs. Query the imported definitions with `rackcardstudio.query` to see their current records. Restore your own entity associations on the custom Ethernet Port Definitions; if a position uses a generic port, create a custom definition and assign it to that cluster position. Restore the desired table markup and bindings or embedded HA card configuration in the imported Panels, keeping their allocated geometry.

For example, query the local port definition (replace the ID with the one returned by your import or creation):

```yaml
action: rackcardstudio.query
data:
  id: epc_rj45_1
```

Update the existing definition rather than creating a duplicate:

```yaml
action: rackcardstudio.update
data:
  request_id: entity-guide-update-port-01
  items:
    - id: epc_rj45_1
      record:
        entities:
          status: binary_sensor.example_port_link
          speed: sensor.example_port_speed
          tagged_vlans: sensor.example_port:tagged_vlans
        status_maps:
          status:
            'on': connected
            'off': disconnected
```

An update preserves omitted top-level properties, but replaces each supplied mapping or list in full. Include every association, status map, cluster position or panel component you intend to retain when updating that property. Use the queried record as your reference. Registry changes do not require an HA restart. See [registry operations](technical/registry-operations.md#update-and-replace).

## 7. Check the result

- Verify the source state, attribute and units in **Settings → Tools → States**. A missing entity or requested attribute cannot provide that reading; a named attribute may still be supplied by an entity with an unknown or unavailable state.
- Verify the registry ID and association keys. Use the exact documented keys and entity IDs, and make sure the intended Cluster or Panel is referenced by the dashboard.
- If a port's popup shows data but the graphics do not indicate the expected status, check the recognized values and `status_maps`. A bare numeric negotiated speed with no supplied unit is interpreted as Mbps; use `entity_units: {speed: bps}` when an attribute supplies bits per second.
- If a Table Panel color is unexpected, compare the actual value with the binding's exact color-map keys.
- If an embedded custom card fails to render, verify that its own resources are installed and that the same configuration works in a regular HA dashboard.
- Check the viewing user's HA entity permissions. Do not store passwords, API tokens or other secrets in display metadata. Review portable exports before sharing; ordinary registry exports are not privacy-filtered.

For complete reference material, see [configuration](user-guide.md), [Ethernet associations](technical/ethernet-port-associations.md), [Panel Cards](technical/panel-card.md) and [registry actions](technical/registry-operations.md).
