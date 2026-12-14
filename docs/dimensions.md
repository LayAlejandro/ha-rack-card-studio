# Dimensional standards

RackCardStudio uses fixed CSS pixel dimensions, based on 96 CSS pixels per inch. The 17-inch equipment body width excludes mounting ears and rack rails. CSS pixel dimensions are not a guarantee of physical size on a monitor. No component is scaled to fit the viewport; scroll when the available dashboard space is smaller than the representation.

## Unit and card dimensions

| Unit size | Width (px) | Height (px) | Internal width (px) | Internal height (px) |
|---|---:|---:|---:|---:|
| 1U | 1632 | 168 | 1622 | 158 |
| 2U | 1632 | 336 | 1622 | 326 |
| 3U | 1632 | 504 | 1622 | 494 |
| 4U | 1632 | 672 | 1622 | 662 |

One rack unit is 1.75 inches (44.45 mm). A 19-inch mounting width corresponds to 1824 CSS px; the Unit Card represents the 17-inch body. For example, a 1920 CSS px viewport with a 256 px sidebar and 17 px vertical scrollbar leaves 15 px after a 1632 px Unit. Actual sidebar, scrollbar, dashboard padding and browser zoom determine whether horizontal scrolling is required.

## Border and padding allocation

Each Cluster, Panel and Equipment Unit Card has exactly 5 px of combined border and padding on each side (10 px per dimension). The default allocation is 2 px outside padding, 1 px border, 2 px inside padding.

| Property | Default | Accepted integer range |
|---|---:|---|
| `border_width` | 1 | 0–2 px |
| `border_radius` | 2 | 0–4 px |
| `padding_inside` | 2 | 0–5 px |
| `padding_outside` | 2 | 0–5 px |
| `padding_between_ports` (clusters) | 2 | 0–4 px |

`border_width + padding_inside + padding_outside` must equal 5. Adjust the allocation together before saving. With the border hidden, its allocated width is added to effective inside padding; the saved allocation is retained. Border radius does not add layout space. The border/padding allocation is separate from component placement. Equipment Units with visible ears omit the side border and outer side padding visually, without changing the 5 px content inset or usable dimensions.

## Cluster geometry

| Element | Fixed dimension |
|---|---|
| Ethernet graphic with integrated indicators | 52 × 52 px |
| Status-free RJ45 graphic (active or passive) | 52 × 47 px |
| Status-free SFP graphic (active or passive) | 52 × 42 px |
| Other passive graphic | 52 × 52 px |
| Empty physical position | 52 px wide; reserves its row track |
| Port stack number and description width | 52 px |
| Font size | 9 px |
| Line height | 9 px |
| Gap between adjacent labels or a label and graphic | 1 px |
| Horizontal and vertical separation between tracks | `padding_between_ports` |

The original SVG viewBox is retained. Status-free SVGs (64 × 57 RJ45 and 64 × 51 SFP) scale proportionally to 52 px wide and are centered in their integer-height areas. For mixed console rows, the track uses the tallest occupied connector and shorter graphics are centered vertically; an entirely empty row reserves 52 px. Labels are centered on one line with ellipsis. A multiline description displays its first line without wrapping; the full stored text retains LF line breaks.

For C columns, R port rows, port separation G, graphic row heights H and L visible stack labels per row:

- Width = 10 + 52C + (C − 1)G.
- Height without external areas = 10 + sum(H + 10L for each row) + (R − 1)G.
- Each external information area adds its height and one G gap. Number or description rows in an external table replace the corresponding stack labels. Each text/direction row is 10 px; each indicator row is 16 px. Image area height is configured in integer pixels.
- For standalone console number reservations, calculate the applicable label heights separately for each row.

| Two-row cluster (G = 2) | No stack labels | One label per row | Two labels per row |
|---|---:|---:|---:|
| Integrated | 116 | 136 | 156 |
| Status-free RJ45 | 106 | 126 | 146 |
| Status-free SFP | 96 | 116 | 136 |

A two-row status-free RJ45 cluster with a number, indicator and direction table above it measures 144 px high at G = 2. A cluster with external information areas must fit its selected parent Unit's available height. A 32-column standalone patch-panel cluster is wider than a Unit even at zero port separation; its standalone viewport scrolls horizontally.

## Panel geometry

Panel dimensions include the complete perimeter allocation. A Panel Card's `unit_size` is an integer from 1 to 4 and must match its parent Unit. Its total height is `168 × unit_size − 10`; its content height is `168 × unit_size − 20`. The panel matches the Equipment Unit internal height, and its Unit vertical offset is always zero. Shelves accept the same fixed-height panels if the shelf leaves enough room. Its total `width` is 40–1622 px, providing 30–1612 px of content width.

| Size | Total panel height | Content height |
|---|---:|---:|
| 1U | 158 | 148 |
| 2U | 326 | 316 |
| 3U | 494 | 484 |
| 4U | 662 | 652 |

Internal Panel components use fixed positive integer `width` and `height` and nonnegative `x` and `y` offsets from the usable content origin. They must fit inside the content area without overlap. The rectangle sizes exclude the Panel's own perimeter allocation. See [Panel Cards](panel-card.md).

## Unit placement

Only Equipment Units use the 5 px Unit perimeter. Shelves have no border or padding: usable width is 1632 px and height is 168U minus shelf thickness (3–20 px, default 5). A shelf thicker than 10 px cannot contain a full-height Panel. Blank and Cable Management Units use the entire 1632 × 168U face with no border/padding or child components. Cable Management is limited to 1–2U.

`vertical_offset` is an integer pixel offset from the top of the Unit's internal area. Its range is 0 through (internal Unit height − complete child card height). It belongs to the Unit's placement of a Cluster, not to the child's appearance. Full-height Panels have zero vertical offset. Child dimensions include their own border and padding. Placement must remain within the internal bounds, without overlapping other components. The same rules apply for 1U through 4U. Scrollbars accommodate viewport limits rather than invalid equipment placement.

A representative 48-port switch uses three 2×8 RJ45 clusters and one 2×2 SFP cluster. At default port separation of 2 px, their widths are 440, 440, 440 and 116 px. With 2 px between the four clusters, they occupy 1442 px of the 1622 px internal Unit width, leaving 180 px for additional components and their separation. At maximum port separation of 4 px, the corresponding width is 1486 px, leaving 136 px.

## Mounting and rack geometry

A rack is 1824 px wide: 96 px posts + 1632 px body + 96 px post. Ears are 84 px wide, aligned against the body; a standalone Unit with visible ears is 1800 px wide and without visible ears is 1632 px wide. Invisible ears do not occupy visible space; when mounted, the Unit still aligns within the 1824 px rack width. Posts repeat at 168 px intervals only in usable U positions. Rack opening height is 168 × rack_size (1–42). Horizontal frames add 96 px at the top where present; the bottom is 192 px for `bottom` and `both`, 96 px for wall and cabinet types. Cabinet supports add another 96 px below the bottom frame. Vented tiles repeat at 96 × 168 px, 17 columns by U rows, without scaling. See [Rack Cards](rack-card.md).
