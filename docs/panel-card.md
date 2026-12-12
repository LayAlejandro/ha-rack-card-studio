# Panel Cards

A Panel Card represents a full-height equipment information or media section. It has one independent registry definition and contains one or more components of the same type. Combine different Panel Card types side by side in a Unit Card. Configure panels through **Tools → Actions** using YAML; dashboard YAML supplies the generated `panel_id`. Panel Cards do not use a configuration popup.

## Types and identifiers

| Registry `type` | ID pattern | Component content |
|---|---|---|
| `table` | `panel_table_N` | HTML tables and supported HTML/CSS formatting, with optional live entity bindings |
| `card` | `panel_card_N` | Standard native or installed custom Home Assistant card configuration |
| `media` | `panel_media_N` | Images, animated images or videos |

`N` is the category-wide generated numeric identity. See [identifiers](registry/identifiers.md). Panel names follow the shared registry naming rules and must be unique across all three types. `panel_type` is derived from the action item's `type`.

## Common definition

| Property | Required | Default | Values |
|---|---|---|---|
| `panel_name` | Yes | — | 3–32 characters; shared name rules |
| `unit_size` | Yes | — | Integer 1–4 |
| `width` | Yes | — | Total width, integer 40–1622 px |
| `show_border` | No | `true` | Boolean |
| `border_color` | No | `#999999` | Six-digit hex |
| `border_width` | No | 1 | 0–2 px |
| `border_radius` | No | 2 | 0–4 px |
| `padding_inside` | No | 2 | 0–5 px |
| `padding_outside` | No | 2 | 0–5 px |
| `background_color` | No | `#000000` | `transparent` or six-digit hex |
| `components` | Yes | — | 1–64 components of the selected type |
| `parent_unit_id` | No | `null` | Derived from Unit placement, or `null` for standalone use |

All dimensions are integer CSS pixels. Total width and height include both the inner and outer padding and border. Each side reserves exactly 5 px: `border_width + padding_inside + padding_outside = 5`. Hiding the border transfers its reserved width to effective inside padding without changing the saved values. Quote hex colors in YAML.

| `unit_size` | Total height | Content height |
|---|---:|---:|
| 1 | 158 | 148 |
| 2 | 326 | 316 |
| 3 | 494 | 484 |
| 4 | 662 | 652 |

The content width is `width - 10`, or 30–1612 px. There is no separately configurable total height. A Panel Card fills the parent's internal height and must have the same U size as that Unit. Its vertical offset within the Unit is zero. See [dimensional standards](dimensions.md).

## Component placement

Every entry in `components` has the following common fields:

| Field | Required | Default | Meaning |
|---|---|---|---|
| `width` | Yes | — | Allocated component width, positive integer px |
| `height` | Yes | — | Allocated component height, positive integer px |
| `x` | No | 0 | Horizontal offset from the Panel's usable content left edge, nonnegative integer px |
| `y` | No | 0 | Vertical offset from the Panel's usable content top edge, nonnegative integer px |

Components cannot overlap or exceed the content area. Touching edges are allowed. Leave unallocated space where needed. Each component's content is contained in its own fixed rectangle; overflow is clipped, not used to resize the panel. A standalone panel can scroll horizontally if the viewport is too narrow.

For a 180 px wide 1U panel, the content area is 170 × 148 px. A 170 × 100 px table at `(0, 0)` and a 170 × 30 px table at `(0, 110)` fit with a 10 px vertical separation and 8 px below the second table.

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

Binding keys are lowercase ASCII letters, numbers and underscores, start with a letter, and contain at most 64 characters. `entity` is a HA entity ID or `entity_id:attribute_name`. `{{key}}` inserts a binding's live value into HTML text nodes, not attributes or markup. Updates use the current HA state object; they do not rebuild the table. Missing, inaccessible or unavailable values display an unavailable/unknown state rather than a fabricated reading. Entity values are always inserted as plain text. `data-color="key"` and `data-background="key"` apply foreground or background color, respectively, using the binding's exact string-value `colors` map (up to 128 entries, six-digit hex colors). Unmatched values use `fallback_color`, default `#999999`. These are display bindings, not Jinja templates or JavaScript expressions.

### HTML and CSS

Use table elements (`table`, `caption`, `colgroup`, `col`, `thead`, `tbody`, `tfoot`, `tr`, `th`, `td`), merged cells (`colspan`, `rowspan`), and common text/formatting elements (`div`, `span`, `p`, `br`, `b`, `strong`, `i`, `em`, `small`, `sub`, `sup`, `u`, `s`, `code`). The renderer preserves supported class, ID, title, aria-label, scope and span attributes. Use inline `style` or ordinary stylesheet rules in the `css` field; selectors are scoped to that individual component. Supported declarations cover color, background-color, borders, spacing, dimensions, fonts, line height, alignment, text formatting, table layout, display, opacity, box shadow and overflow handling. Theme color variables can be used in supported declarations. Stylesheets do not accept at-rules or externally loaded styles. Unsupported elements, executable code, event attributes, arbitrary HTML/SVG, external resources in CSS and positioning rules are not rendered. Use the dedicated Card or Media panel for interactive or external media content.

Use `<ha-icon icon="mdi:server"></ha-icon>` for an MDI icon, or `<rcs-icon icon="rackcardstudio:connector-usb-c"></rcs-icon>` for a bundled RackCardStudio SVG. RackCardStudio icons use a default 16 × 16 px display box, adjustable through supported CSS. They are static icon representations; active Ethernet Port graphics and their hardware behavior remain in Cluster Cards.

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

## Registry actions and dashboard use

Create a panel using an action such as:

```yaml
action: rackcardstudio.create
data:
  request_id: create-status-panel-1
  items:
    - category: panels
      type: table
      record:
        panel_name: Equipment Status
        unit_size: 1
        width: 180
        components:
          - width: 170
            height: 148
            html: '<table style="font-size:12px"><tr><td>Power</td><td>On</td></tr></table>'
```

Use the returned ID in dashboard YAML:

```yaml
type: custom:rackcardstudio-panel
panel_id: panel_table_1
language: auto
```

`language` is optional (BCP 47 tag or `auto`) for built-in display messages. User-authored table text, embedded card configuration, and media descriptions are preserved. See [panel registry examples](../examples/panel-registry.yaml) for all three types and [panel dashboard examples](../examples/panel-cards.yaml) for standalone use. The example media panel uses the bundled animation at `/rackcardstudio/assets/rackcardstudio-example.gif`; no manual file copy is required.

Query and export using `category: panels`, optionally `type: table`, `card` or `media`, or an individual `id`. Use the existing `update`, `replace`, and `delete` actions. A supplied `components` list replaces the previous list. Removing components or changing panel type requires `confirm_destructive: true`. A type change must supply the replacement `components` list and retains the numeric part of the panel ID; update any external dashboard YAML references to the new ID. Invalid geometry or content causes the entire registry transaction to fail.

Panels refresh when the registry revision changes; table bindings and embedded cards also update with HA state changes. The scoped view omits table entity bindings the requesting HA user cannot read. Literal table markup, embedded card configuration and media paths are display metadata accessible to authenticated viewers; they must not contain secrets. Embedded cards use the viewer's HA permissions for entity states and service actions. See [registry operations](registry/operations.md) and [catalog](registry/catalog.md).

Panel backgrounds default to black. An explicitly transparent background inherits Rack BG when mounted; an explicit hex color remains unchanged. Default table text uses contrasting foreground colors; embedded HA cards retain their own styling.

See [language preferences and translation contributions](translations.md) for automatic selection, optional user helpers and regional fallback.
