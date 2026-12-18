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

Omitted action IDs are assigned on creation (`action01`, etc.). The Panel ID + action ID is unique; `default_action_id` identifies the default action, not a PST state. Preserve existing action IDs on edits; portable import allocates new Panel identities. Every action has an independent sequence. Native triggers: `tap`, `double_tap`, `hold`, and `custom` (script-dispatched). A native gesture may have one action per Panel; custom actions have distinct IDs. A tap executes immediately if no matching double-tap action is available; otherwise the click-pair interval is 500 ms. A hold is recognized at 550 ms and movement can cancel it. A nested Panel handling a matching gesture takes precedence over its ancestor. `select_state` requires `primary`, `secondary` and a nonempty `states` list of lowercase alphanumeric tokens. `javascript` requires an explicit `/local/...js` script; `none` performs no operation.

See [PST controls](pst-controls.md), [custom JavaScript](custom-javascript.md) and [example](../../examples/custom-layout.yaml). Each `select_state` action selects one P/S group. Embedded HA cards retain their own native actions.

When a matching double-tap action is available, a first click waits 500 ms. A second click on the same gesture targets within the interval executes only the double-tap action. A single click executes only the tap action, if configured, after the interval. A native browser double-click event does not separately execute an action. A recognized hold suppresses its subsequent click and cancels pending tap/double-tap arbitration. Movement beyond 10 px cancels a pending hold. When an action list is updated, an omitted default is retained if present; otherwise the first remaining action becomes the default, or the default is removed if no actions remain. An explicitly invalid default is rejected.
