# Panel actions

A Panel's appearance is ordinary content and CSS. Actions are independent of its appearance. There is no separate State Selector card.

```yaml
actions:
  - id: action01
    trigger: tap
    action: select_state
    primary: jetstreamts1600
    secondary: statuspoebutton
    states: [poe, default]
default_action_id: action01
```

Omitted action IDs are assigned on creation (`action01`, etc.). The Panel ID + action ID is unique; `default_action_id` identifies the default action, not a PST state. Preserve existing action IDs on edits; portable import allocates new Panel identities. Every action has an independent sequence. Native triggers: `tap`, `double_tap`, `hold`, and `custom` (script-dispatched). A native gesture may have one action per Panel; custom actions have distinct IDs. Tap/double tap arbitration uses a short delay where both are configured; holds are 550 ms. Movement can cancel a hold. A nested Panel handling a matching gesture takes precedence over its ancestor. `select_state` requires `primary`, `secondary` and a nonempty `states` list of lowercase alphanumeric tokens. `javascript` requires an explicit `/local/...js` script; `none` performs no operation.

See [PST controls](pst-controls.md), [custom JavaScript](custom-javascript.md) and [example](../examples/custom-layout.yaml). Native HA actions on the Panel itself, multiple PST groups per action, press/release and hover/leave are deferred; embedded HA cards retain their own actions.
