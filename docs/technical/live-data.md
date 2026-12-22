# Live data and graphical updates

RackCardStudio represents equipment using existing Home Assistant data. The device, integration, automation, helper or external service supplying a value is independent of RackCardStudio. All live bindings are optional. The registry validates the definition, reference syntax, layout, supported fields and graphical rule operands; it does not test whether an entity exists, whether its source works, or whether a reading is accurate, fresh or plausible.

## Data flow

```text
Equipment or other data source
          |
          | Source integration's own polling, events or other mechanism
          v
Home Assistant entity state and attributes
          |
          | Home Assistant frontend supplies updated hass object
          v
Rack / Unit / Cluster / Panel cards and port graphics
          |
          | Resolve associations and selected PST appearance
          v
Text, popup values, colors and animation parameters
```

There is no RackCardStudio equipment polling, SNMP communication, automation trigger or source-specific viewer registration. No template sensor is required to relay a named attribute. The source determines when its data changes. A dashboard showing cached source data continues to show that data until Home Assistant supplies a different value; RackCardStudio does not impose a freshness timeout or request a refresh.

| Update mechanism | Result |
|---|---|
| Initial card load | The card requests its authorized definition view, reads the current frontend entity data and renders. |
| Home Assistant frontend state updates | The card receives an updated `hass` object and forwards it through its descendants. Configured values, colors and open information popups update without a registry edit. |
| Registry change events | After a committed registry mutation, subscribed cards request fresh authorized definitions. Changes in data alone do not rewrite those definitions. |
| PST selection | The local controller context selects the applicable alternate properties and re-evaluates them against the currently supplied entity data. The default state restores the primary properties. |
| Browser animation timers | Animate displayed colors using calculated percentages and configured timing. They do not call equipment or produce telemetry. Reduced-motion preference suppresses animation; detaching the card cancels its timers. |

The integration's System options polling preference does not enable equipment polling. See [installation](../installation.md). Embedded Home Assistant cards retain their own behavior and receive the viewing user's Home Assistant context.

## Association semantics

- A direct entity reference uses its state; the Ethernet association/override and popup readers retain their documented `value` attribute preference for direct entity references when non-null. Graphical rule conditions and percentage sources, Table Panel bindings, indicator exact-color mappings and text components read the direct state.
- A named `domain.object_id:attribute` reference reads that exact attribute, independently of the parent entity state, including a parent state of `unknown` or `unavailable`. No overall-health test is applied. Zero, false, an empty string, arrays and objects are not discarded merely because of the parent state.
- A missing entity or missing/null attribute produces a missing reading. A supplied string `unknown` or `unavailable` is itself a reading; text displays can show the corresponding status and configured exact/conditional rules may explicitly match it. Numeric graphical comparisons do not coerce these strings to zero. The predefined Ethernet interpretation uses its documented unknown/default colors when it cannot interpret a specific value.
- Permissions remain enforced. Inaccessible entity references are removed from dashboard views. Rules with an unbound or unreadable required condition cannot match; other independent rules and readings continue to work. User-defined exact color keys are matched against raw, untranslated values, not the user's selected language.
- A unit may be explicitly assigned to an Ethernet association via `entity_units`; see [association syntax](ethernet-port-associations.md#binding-syntax). This is interpretation metadata, not a modification of the entity.

Use the [graphical rules](visual-rules.md) for custom conditions, colors and blinking. Source accuracy, collection intervals, trap handling, stale data and the choice of meaningful graphical conditions remain the responsibility of the source integration and equipment author.
