# Panel Card

A Panel is a reusable, freely dimensioned content container. It can be displayed standalone, placed in a Cluster or nested in another Panel. Its own CSS and contents determine appearance; there is no built-in perimeter or U height. A Panel may have [actions](panel-actions.md) and can act as a button, switch or selector without a special button graphic.

Create through Tools → Actions using `category: panels`, `type: table`, `card`, `media` or `custom`, and a `record`. The registry allocates `panel_id`. A standalone dashboard card uses `type: custom:rackcardstudio-panel` and `panel_id: panel_table_1` (substitute actual ID).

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

Each component has integer `x`, `y` (default 0) and a declared rectangle. A `custom` component specifies `kind` (`graphic`, `indicator`, `port`, `text`, `table`, `card`, `media`). Predefined Panels use their selected type without a `kind` field. `graphic`, `indicator` and `port` use native artwork dimensions; do not supply a different width or height. Other kinds require positive integer `width` and `height`. `icon` selects a bundled graphic; `port_id` selects an Ethernet definition, `graphic_style` and `orientation` select artwork. Text supports `text`, `entity` and `color`; indicators support an entity and color mapping. An empty Panel without content or children is invalid. Overlap in custom layouts can be deliberate. Parent layout checks use declared bounds; see [dimensions](dimensions.md).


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

Use `<ha-icon icon="mdi:server"></ha-icon>` for an MDI icon, or `<rcs-icon icon="rackcardstudio:connector-usb-c"></rcs-icon>` for a bundled RackCardStudio SVG. RackCardStudio icons retain their native dimensions. They are static icon representations; active Ethernet Port graphics and their hardware behavior remain in Cluster Cards.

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


## Examples and registry operations

[Predefined Panel examples](../examples/panel-registry.yaml), [dashboard YAML](../examples/panel-cards.yaml) and [custom layout and PST example](../examples/custom-layout.yaml). Use `update`, `replace`, `delete`, `query`, `backup` and `export_component` as described in [registry operations](registry/operations.md). A supplied components list replaces the previous list; removal or type change requires destructive confirmation as appropriate. References are validated and cycles are rejected. The user must verify rendered custom CSS. Embedded HA cards operate with the viewer's own HA context. Do not include secrets in authored markup, scripts or card configuration.
