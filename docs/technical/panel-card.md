# Panel Card

A Panel is a reusable, freely dimensioned content container. It can be displayed standalone, placed in a Cluster or nested in another Panel. Its own CSS and contents determine appearance; there is no built-in perimeter or U height. A Panel may have [actions](panel-actions.md) and can act as a button, switch or selector without a special button graphic.

Create through Settings → Tools → Actions using `category: panels`, `type: table`, `card`, `media` or `custom`, and a `record`. The registry allocates `panel_id`. A standalone dashboard card uses `type: custom:rackcardstudio-panel` and `panel_id: panel_table_1` (substitute actual ID).

| Property | Meaning |
|---|---|
| `panel_name` | Unique 3–32 character name |
| `background_color` | Default #000000, or transparent |
| `components` | Positioned content list; `custom` permits mixed kinds |
| `panels` | Nested Panel placements: `panel_id`, `x`, `y` (default zero) |
| `css`, `css_file` | Optional scoped custom CSS and local stylesheet |
| `actions` | Independent interactive actions |
| `default_action_id` | Optional default action, generated from the first action if omitted |
| `layout_width`, `layout_height` | Registry-derived extent, not manual size settings |

Each component has integer `x`, `y` (default 0) and a declared rectangle. A `custom` component specifies `kind` (`graphic`, `indicator`, `port`, `text`, `table`, `card`, `media`). Predefined Panels use their selected type without a `kind` field. `graphic`, `indicator` and `port` use native artwork dimensions; do not supply a different width or height. Other kinds require positive integer `width` and `height`. `icon` selects a bundled graphic; `port_id` selects an Ethernet definition, `graphic_style` and `orientation` select artwork. Text supports `text`, `entity` and `color`; an entity, when supplied, determines the displayed text. Indicators support an entity and color mapping, plus optional ordered [conditional graphical rules](visual-rules.md) for color and blinking. Unmatched rules fall back to the exact raw-state map, then `color` or #999999. For a static graphic, `colors` maps actual CSS color variables of the selected SVG to colors; unknown variables are rejected. Indicators must use a standardized `generic-status-` icon and their `colors` map contains literal state strings, not CSS variable overrides. A custom component may also set `background_color`, `border_color` (1 px outline for other components; native border color only for indicators with a built-in border), `visible` (false hides content without changing allocation) and `opacity` (0–1). An empty Panel without content or children is invalid. Derived width is 1–1632 px and derived height is 1–672 px. Positions are measured from the top-left origin; each child must fit within the derived extent. Components and nested Panels cannot overlap unless the containing Panel declares custom CSS (`css` or `css_file`). Touching edges are allowed. Kind-specific fields are validated; fields belonging to another component kind are rejected. Parent layout checks use declared bounds; see [dimensions](dimensions.md).


| Custom component kind | Additional fields |
|---|---|
| `table` | `html`, `bindings`, `css` |
| `card` | `config` |
| `media` | `source`, `media_type`, `fit`, `horizontal_alignment`, `vertical_alignment`, `alt`, `autoplay`, `loop`, `muted`, `controls` |
| `graphic` | `icon`, `colors` (actual SVG variables) |
| `indicator` | `icon` (standardized status indicator), `entity`, `colors` (literal state keys), `rules` (conditional color and blinking) |
| `text` | `entity`, `text` |
| `port` | `port_id`, `port_number`, `orientation`, `graphic_style` |

Common custom-component fields are `kind`, `x`, `y`, `width`, `height`, `background_color`, `border_color`, `opacity`, `visible` and `color`. The applicable type-specific rules and PST restrictions still apply. Fields unrelated to the selected kind are rejected. A deleted or unavailable Panel displays an error until a fresh authorized view is obtained. Delayed stylesheet responses cannot replace the styling of a newer render.

## Table (`panel_table_`)

In addition to the common component geometry, supply `html` (required, up to 65,536 characters), optionally `css` (up to 65,536 characters, default empty), and optionally `bindings` (mapping of up to 128 named live values, default empty).

```yaml
- width: 170
  height: 100
  css: |
    table { width: 100%; border-collapse: collapse; font-size: 12px; }
    td { padding-bottom: 3px; }
    .reading { text-align: right; font-weight: bold; }
  html: |
    <table>
      <tr><th colspan="2">Status</th></tr>
      <tr><td>Sun</td><td class="reading" data-color="sun">{{sun}}</td></tr>
      <tr><td>System</td><td><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background-color:#00CC66"></span></td></tr>
    </table>
  bindings:
    sun:
      entity: sun.sun
      colors:
        above_horizon: '#00CC66'
        below_horizon: '#999999'
      fallback_color: '#999999'
```

Binding keys are lowercase ASCII letters, numbers and underscores, start with a letter, and contain at most 64 characters. `entity` is a HA entity ID or `entity_id:attribute_name`. `{{key}}` inserts a binding's live value into HTML text nodes, not attributes or markup. Updates use the current HA state object; they do not rebuild the table. Missing or inaccessible references display unavailable; supplied unknown/unavailable values are shown as such. A named attribute is independent of the parent entity state. Entity values are always inserted as plain text. `data-color="key"` and `data-background="key"` apply foreground or background color, respectively, using the binding's exact string-value `colors` map (up to 128 entries, six-digit hex colors). Optional `rules` (color-only) take precedence over the raw, untranslated exact map; unmatched values use `fallback_color`, default `#999999`. See [rule fields](visual-rules.md#rule-fields). Binding names and state-map keys are literal, including names such as `config` or `entities` and states resembling PST property names. A readable alternate entity or a separate readable rule condition remains usable when the primary entity is not readable; missing primary text displays as unavailable. These are display bindings, not Jinja templates or JavaScript expressions.

### HTML and CSS

Use table elements (`table`, `caption`, `colgroup`, `col`, `thead`, `tbody`, `tfoot`, `tr`, `th`, `td`), merged cells (`colspan`, `rowspan`), and common text/formatting elements (`div`, `span`, `p`, `br`, `b`, `strong`, `i`, `em`, `small`, `sub`, `sup`, `u`, `s`, `code`). The renderer preserves supported class, ID, title, aria-label, scope and span attributes. Use inline `style` or ordinary stylesheet rules in the `css` field; selectors are scoped to that individual component. Supported declarations cover color, background-color, borders, spacing, dimensions, fonts, line height, alignment, text formatting, table layout, display, opacity, box shadow and overflow handling. Theme color variables can be used in supported declarations. Stylesheets do not accept at-rules or externally loaded styles. Unsupported elements, executable code, event attributes, arbitrary HTML/SVG, external resources in CSS and positioning rules are not rendered. Use the dedicated Card or Media panel for interactive or external media content.

Use `<ha-icon icon="mdi:server"></ha-icon>` for an MDI icon, or `<rcs-icon icon="rackcardstudio:connector-usb-c"></rcs-icon>` for a bundled RackCardStudio SVG. RackCardStudio icons retain their native dimensions. They are static icon representations; active Ethernet Port graphics are configured using a switch Cluster or a custom Panel `port` component. A port placed in a Panel, including a nested Panel, uses its containing Unit’s VLAN colors when available; a standalone Panel uses the ordinary unassigned VLAN color.

## Card (`panel_card_`)

Each component contains `config`, a standard HA card configuration mapping with a required `type`.

```yaml
- width: 230
  height: 148
  config:
    type: markdown
    content: |
      **Equipment information**

      Native Home Assistant card.
```

The HA card helper creates the card, and the Panel supplies the current `hass` object on state changes. The card's configuration, native styling, theme, and normal interaction handling remain intact. The Panel controls the outer component rectangle; it does not remove an embedded card's own background, border, padding or controls. Cards and their own stack configurations must be sized appropriately for the available area. A card with a larger intrinsic or minimum size may be clipped. Custom cards must already be installed and registered in HA. Use the card's own sizing and layout settings when needed.

## Media (`panel_media_`)

| Field | Required | Default | Accepted values |
|---|---|---|---|
| `source` | Yes | — | Absolute HA path such as `/local/logo.png`, or HTTP(S) URL, up to 4096 characters |
| `media_type` | No | `image` | `image`, `video` |
| `fit` | No | `contain` | `contain`, `cover`, `stretch` |
| `horizontal_alignment` | No | `center` | `left`, `center`, `right` |
| `vertical_alignment` | No | `center` | `top`, `center`, `bottom` |
| `alt` | No | Empty | Accessible plain-text description, shared 512-character description limit |
| `autoplay` | No | `true` | Video: begin playback automatically where browser permits |
| `loop` | No | `true` | Video: repeat after playback ends |
| `muted` | No | `true` | Video: mute audio initially |
| `controls` | No | `false` | Video: show native controls |

Image formats: PNG, JPG/JPEG, GIF, SVG and WebP (including browser-supported animated formats). Video formats: MP4 and WebM. The source path must have a corresponding file extension; query strings and fragments are permitted. Use `media_type: video` for a video source. File contents and codecs must be supported by the browser; browser autoplay, mixed-content, authorization and remote-host policies still apply. For your own local media, place files in `/config/www/` and use their `/local/` URLs. Do not store user media in the integration directory, which Marketplace may replace during updates. Never include credentials, private access tokens or other secrets in panel content. Remote media is requested directly by the viewing browser.

- `contain`: keep proportions, show the whole image or video, and leave unused space if necessary.
- `cover`: keep proportions and fill the allocated rectangle, cropping as necessary.
- `stretch`: fill the rectangle without preserving proportions.

```yaml
- width: 170
  height: 148
  source: /local/equipment-demo.mp4
  media_type: video
  fit: contain
  horizontal_alignment: center
  vertical_alignment: center
  autoplay: true
  loop: true
  muted: true
  controls: false
```


PST can replace a Panel image source only when the primary and alternate images have identical intrinsic width and height. The browser retains the primary image if the alternate cannot be decoded or has different dimensions. Video sources and standardized graphic or indicator identifiers cannot be changed by PST. See [PST controls](pst-controls.md).

## Examples and registry operations

[Predefined Panel examples](../../examples/panel-registry.yaml), [dashboard YAML](../../examples/panel-cards.yaml) and [custom layout and PST example](../../examples/custom-layout.yaml). Use `update`, `replace`, `delete`, `query`, `backup` and `export_component` as described in [registry operations](registry-operations.md). A supplied components list replaces the previous list; removal or type change requires destructive confirmation as appropriate. References are validated and cycles are rejected. The user must verify rendered custom CSS. Embedded HA cards operate with the viewer's own HA context. Do not include secrets in authored markup, scripts or card configuration.

### Binding and media edge conditions

An absent binding, missing entity or missing/null attribute displays the translated unavailable label. An explicitly read `unknown` or `unavailable` string displays that translated state. A named attribute is read independently of parent state. Object and array attributes display JSON; other values display their string form. The exact supported inline and stylesheet declarations are `color`, `background-color`, `border`, `border-top`, `border-right`, `border-bottom`, `border-left`, `border-color`, `border-width`, `border-style`, `border-radius`, `border-collapse`, `border-spacing`, `padding`, `padding-top`, `padding-right`, `padding-bottom`, `padding-left`, `margin`, `margin-top`, `margin-right`, `margin-bottom`, `margin-left`, `font-family`, `font-size`, `font-weight`, `font-style`, `line-height`, `letter-spacing`, `text-align`, `vertical-align`, `text-decoration`, `text-overflow`, `white-space`, `overflow`, `overflow-wrap`, `word-break`, `width`, `min-width`, `max-width`, `height`, `min-height`, `max-height`, `table-layout`, `display`, `box-sizing`, `opacity`, `box-shadow`, `text-transform`, `font-variant-numeric`, `font-variant`, `font-stretch`. Values containing backslashes, `@`, `url(`, `image(` or `expression(` are not applied. Media source URLs exclude credentials, control characters, whitespace and backslashes; extensions are case-insensitive.

## Exact record field specifications

Common fields apply to all types unless overridden below. Required refers to a full definition after the action supplies the type. Conditional requirements and effective defaults are explained above. Derived values are registry-managed. Length means characters or collection entries as applicable. Bounds are inclusive. Patterns require a full match.

### Common record properties

| Field / nested location | Specification |
|---|---|
| `panel_name` | Type: string; Required: Yes; Format: `"name"` |
| `panel_type` | Type: string; Required: Yes; Accepted values: `"table"`, `"card"`, `"media"`, `"custom"`; Location: Selected by the create item type; record type, if supplied, must agree |
| `background_color` | Type: string; Required: No; conditional rules may apply; Default: `"#000000"`; Full-match pattern: `"(?:transparent\|#[0-9A-Fa-f]{6})"` |
| `css` | Type: string; Required: No; conditional rules may apply; Default: `""`; Maximum length: 65536 |
| `css_file` | Type: string; Required: No; conditional rules may apply; Default: `""`; Maximum length: 2048 |
| `panels` | Type: array; Required: No; conditional rules may apply; Default: `[]`; Maximum length: 128 |
| `panels` → Array item | Type: object; Other keys: Rejected |
| `panels` → Array item → `panel_id` | Type: string; Required: Yes; Maximum length: 128 |
| `panels` → Array item → `x` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 1631 |
| `panels` → Array item → `y` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 671 |
| `actions` | Type: array; Required: No; conditional rules may apply; Default: `[]`; Maximum length: 128 |
| `actions` → Array item | Type: object; Other keys: Rejected |
| `actions` → Array item → `action` | Type: string; Required: No; conditional rules may apply; Default: `"select_state"`; Accepted values: `"none"`, `"select_state"`, `"javascript"` |
| `actions` → Array item → `id`, `primary`, `secondary` | Type: string; Required: No; conditional rules may apply; Maximum length: 64; Full-match pattern: `"[a-z0-9]+"` |
| `actions` → Array item → `script` | Type: string; Required: No; conditional rules may apply; Maximum length: 2048 |
| `actions` → Array item → `states` | Type: array; Required: No; conditional rules may apply; Maximum length: 128 |
| `actions` → Array item → `states` → Array item | Type: string; Maximum length: 64; Full-match pattern: `"[a-z0-9]+"` |
| `actions` → Array item → `trigger` | Type: string; Required: No; conditional rules may apply; Default: `"custom"`; Accepted values: `"tap"`, `"double_tap"`, `"hold"`, `"custom"` |
| `default_action_id` | Type: string; Required: No; conditional rules may apply; Maximum length: 64; Full-match pattern: `"[a-z0-9]+"` |
| `action_counter` | Type: integer; Default: `0`; Minimum: 0; Maximum: 2147483647; Input: Registry-managed; omit when authoring a definition |
| `layout_width` | Type: integer; Default: `0`; Minimum: 0; Maximum: 1632; Input: Registry-managed; omit when authoring a definition |
| `layout_height` | Type: integer; Default: `0`; Minimum: 0; Maximum: 672; Input: Registry-managed; omit when authoring a definition |

### Type `table`

| Field / nested location | Specification |
|---|---|
| `components` | Type: array; Required: No; conditional rules may apply; Default: `[]`; Minimum length: 0; Maximum length: 64 |
| `components` → Array item | Type: object; Other keys: Rejected |
| `components` → Array item → `bindings` | Type: object; Required: No; conditional rules may apply; Default: `{}`; Maximum length: 128; Other keys: Allowed, with the value specification below |
| `components` → Array item → `bindings` → Additional mapping value | Type: object; Other keys: Rejected |
| `components` → Array item → `bindings` → Additional mapping value → `colors` | Type: object; Required: No; conditional rules may apply; Default: `{}`; Maximum length: 128; Other keys: Allowed, with the value specification below |
| `components` → Array item → `bindings` → Additional mapping value → `colors` → Additional mapping value | Type: string; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `components` → Array item → `bindings` → Additional mapping value → `entity` | Type: string; Required: Yes; Maximum length: 512; Maximum 512 characters; [binding syntax](ethernet-port-associations.md#binding-syntax). |
| `components` → Array item → `bindings` → Additional mapping value → `fallback_color` | Type: string; Required: No; conditional rules may apply; Default: `"#999999"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `components` → Array item → `bindings` → Additional mapping value → `rules` | Optional color-only list; [rule fields and conditions](visual-rules.md#rule-fields). |
| `components` → Array item → `css` | Type: string; Required: No; conditional rules may apply; Default: `""`; Maximum length: 65536 |
| `components` → Array item → `height` | Type: integer; Required: Yes; Minimum: 1; Maximum: 672 |
| `components` → Array item → `html` | Type: string; Required: Yes; Minimum length: 1; Maximum length: 65536 |
| `components` → Array item → `width` | Type: integer; Required: Yes; Minimum: 1; Maximum: 1632 |
| `components` → Array item → `x` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 1631 |
| `components` → Array item → `y` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 671 |

### Type `card`

| Field / nested location | Specification |
|---|---|
| `components` | Type: array; Required: No; conditional rules may apply; Default: `[]`; Minimum length: 0; Maximum length: 64 |
| `components` → Array item | Type: object; Other keys: Rejected |
| `components` → Array item → `config` | Type: object; Required: Yes; Minimum length: 1 |
| `components` → Array item → `height` | Type: integer; Required: Yes; Minimum: 1; Maximum: 672 |
| `components` → Array item → `width` | Type: integer; Required: Yes; Minimum: 1; Maximum: 1632 |
| `components` → Array item → `x` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 1631 |
| `components` → Array item → `y` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 671 |

### Type `media`

| Field / nested location | Specification |
|---|---|
| `components` | Type: array; Required: No; conditional rules may apply; Default: `[]`; Minimum length: 0; Maximum length: 64 |
| `components` → Array item | Type: object; Other keys: Rejected |
| `components` → Array item → `alt` | Type: string; Required: No; conditional rules may apply; Default: `""`; Format: `"description"` |
| `components` → Array item → `autoplay`, `loop`, `muted` | Type: boolean; Required: No; conditional rules may apply; Default: `true` |
| `components` → Array item → `controls` | Type: boolean; Required: No; conditional rules may apply; Default: `false` |
| `components` → Array item → `fit` | Type: string; Required: No; conditional rules may apply; Default: `"contain"`; Accepted values: `"contain"`, `"cover"`, `"stretch"` |
| `components` → Array item → `height` | Type: integer; Required: Yes; Minimum: 1; Maximum: 672 |
| `components` → Array item → `horizontal_alignment` | Type: string; Required: No; conditional rules may apply; Default: `"center"`; Accepted values: `"left"`, `"center"`, `"right"` |
| `components` → Array item → `media_type` | Type: string; Required: No; conditional rules may apply; Default: `"image"`; Accepted values: `"image"`, `"video"` |
| `components` → Array item → `source` | Type: string; Required: Yes; Minimum length: 1; Maximum length: 4096 |
| `components` → Array item → `vertical_alignment` | Type: string; Required: No; conditional rules may apply; Default: `"center"`; Accepted values: `"top"`, `"center"`, `"bottom"` |
| `components` → Array item → `width` | Type: integer; Required: Yes; Minimum: 1; Maximum: 1632 |
| `components` → Array item → `x` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 1631 |
| `components` → Array item → `y` | Type: integer; Required: No; conditional rules may apply; Default: `0`; Minimum: 0; Maximum: 671 |

### Type `custom`

| Field / nested location | Specification |
|---|---|
| `components` | Type: array; Required: No; conditional rules may apply; Default: `[]`; Maximum length: 128 |
| `components` → Array item | Type: object; Other keys: Rejected |
| `components` → Array item → `alt` | Type: string; Required: No; conditional rules may apply; Format: `"description"` |
| `components` → Array item → `autoplay`, `controls`, `loop`, `muted`, `visible` | Type: boolean; Required: No; conditional rules may apply |
| `components` → Array item → `background_color`, `border_color`, `color` | Type: string; Required: No; conditional rules may apply; Full-match pattern: `"(?:transparent\|#[0-9A-Fa-f]{6})"` |
| `components` → Array item → `bindings` | Type: object; Required: No; conditional rules may apply; Maximum length: 128; Other keys: Allowed, with the value specification below |
| `components` → Array item → `bindings` → Additional mapping value | Type: object; Other keys: Rejected |
| `components` → Array item → `bindings` → Additional mapping value → `colors` | Type: object; Required: No; conditional rules may apply; Default: `{}`; Maximum length: 128; Other keys: Allowed, with the value specification below |
| `components` → Array item → `bindings` → Additional mapping value → `colors` → Additional mapping value | Type: string; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `components` → Array item → `bindings` → Additional mapping value → `entity` | Type: string; Required: Yes; Maximum length: 512; Maximum 512 characters; [binding syntax](ethernet-port-associations.md#binding-syntax). |
| `components` → Array item → `bindings` → Additional mapping value → `fallback_color` | Type: string; Required: No; conditional rules may apply; Default: `"#999999"`; Full-match pattern: `"#[0-9A-Fa-f]{6}"` |
| `components` → Array item → `bindings` → Additional mapping value → `rules` | Optional color-only list; [rule fields and conditions](visual-rules.md#rule-fields). |
| `components` → Array item → `colors` | Type: object; Required: No; conditional rules may apply; Other keys: Allowed, with the value specification below |
| `components` → Array item → `colors` → Additional mapping value | Type: string; Full-match pattern: `"(?:transparent\|#[0-9A-Fa-f]{6})"` |
| `components` → Array item → `config` | Type: object; Required: No; conditional rules may apply; Minimum length: 1 |
| `components` → Array item → `css` | Type: string; Required: No; conditional rules may apply; Maximum length: 65536 |
| `components` → Array item → `entity` | Type: string; Required: No; conditional rules may apply; Maximum 512 characters; [binding syntax](ethernet-port-associations.md#binding-syntax). |
| `components` → Array item → `fit` | Type: string; Required: No; conditional rules may apply; Accepted values: `"contain"`, `"cover"`, `"stretch"` |
| `components` → Array item → `graphic_style` | Type: string; Required: No; conditional rules may apply; Accepted values: `"integrated"`, `"status_free"` |
| `components` → Array item → `height` | Type: integer; Required: No; conditional rules may apply; Minimum: 1; Maximum: 672 |
| `components` → Array item → `horizontal_alignment` | Type: string; Required: No; conditional rules may apply; Accepted values: `"left"`, `"center"`, `"right"` |
| `components` → Array item → `html` | Type: string; Required: No; conditional rules may apply; Minimum length: 1; Maximum length: 65536 |
| `components` → Array item → `icon`, `port_id` | Type: string; Required: No; conditional rules may apply; Maximum length: 128 |
| `components` → Array item → `kind` | Type: string; Required: Yes; Accepted values: `"table"`, `"media"`, `"card"`, `"graphic"`, `"indicator"`, `"text"`, `"port"` |
| `components` → Array item → `rules` | Optional indicator-only list; [rule fields and conditions](visual-rules.md#rule-fields). |
| `components` → Array item → `media_type` | Type: string; Required: No; conditional rules may apply; Accepted values: `"image"`, `"video"` |
| `components` → Array item → `opacity` | Type: number; Required: No; conditional rules may apply; Minimum: 0; Maximum: 1 |
| `components` → Array item → `orientation` | Type: string; Required: No; conditional rules may apply; Accepted values: `"above"`, `"below"` |
| `components` → Array item → `port_number` | Type: integer; Required: No; conditional rules may apply; Minimum: 1; Maximum: 999 |
| `components` → Array item → `source` | Type: string; Required: No; conditional rules may apply; Minimum length: 1; Maximum length: 4096 |
| `components` → Array item → `text` | Type: string; Required: No; conditional rules may apply; Maximum length: 2048 |
| `components` → Array item → `vertical_alignment` | Type: string; Required: No; conditional rules may apply; Accepted values: `"top"`, `"center"`, `"bottom"` |
| `components` → Array item → `width` | Type: integer; Required: No; conditional rules may apply; Minimum: 1; Maximum: 1632 |
| `components` → Array item → `x` | Type: integer; Required: No; conditional rules may apply; Minimum: 0; Maximum: 1631 |
| `components` → Array item → `y` | Type: integer; Required: No; conditional rules may apply; Minimum: 0; Maximum: 671 |
