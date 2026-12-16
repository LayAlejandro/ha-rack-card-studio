# Custom JavaScript

RackCardStudio does not provide a general scripting engine or dedicated state API. A Panel action of type `javascript` may load an explicit local ES module under `/local/`; its default exported function receives `{panel, action, hass}`. This is user-authored code running in the dashboard browser, with the viewer's Home Assistant context. Only install code you trust, and never put secrets in a script. Timing, controller dependencies and other custom triggers are the user's responsibility.

The rendered Panel is a `rackcardstudio-panel` element. Its registry identity is available in its configuration, and nested instances have a `data-panel-id` attribute. An action can be dispatched by its ID on that element, for example from a script attached to a different action:

```javascript
export default ({panel}) => {
  panel.dispatchEvent(new CustomEvent('rcs-action', {
    detail: {action_id: 'action02'}
  }));
};
```

Omitting `action_id` dispatches the Panel's `default_action_id`. Do not dispatch the same JavaScript action recursively. Do not assume a global registry of DOM elements; nested cards have shadow roots. Use normal DOM mechanisms to find the intended rendered instance. [Simple example](../../examples/custom-action.js). No script is run automatically on loading a rack by the native action mechanism. Custom script behavior and security remain the user's responsibility.
