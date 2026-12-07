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

Each Cluster, Panel and Unit Card has exactly 5 px of combined border and padding on each side (10 px per dimension). The default allocation is 2 px outside padding, 1 px border, 2 px inside padding.

| Property | Default | Accepted integer range |
|---|---:|---|
| `border_width` | 1 | 0–2 px |
| `border_radius` | 2 | 0–4 px |
| `padding_inside` | 2 | 0–5 px |
| `padding_outside` | 2 | 0–5 px |
| `padding_between_ports` (clusters) | 2 | 0–4 px |

`border_width + padding_inside + padding_outside` must equal 5. Adjust the allocation together before saving. With the border hidden, its allocated width is added to effective inside padding; the saved allocation is retained. Border radius does not add layout space. The border/padding allocation is separate from component placement.

## Cluster geometry

| Element | Fixed dimension |
|---|---|
| Active and passive graphic | 52 × 52 px |
| Empty physical position | 52 px wide; reserves its row track |
| Port number and description width | 52 px |
| Font size | 9 px |
| Line height | 9 px |
| Gap between adjacent labels or a label and graphic | 1 px |
| Horizontal and vertical separation between port stacks | `padding_between_ports` |

The graphic retains the original 64 × 64 SVG coordinate system. Labels are centered and occupy one line, with overflow shown by an ellipsis. A multiline description displays its first line without wrapping. Stored descriptions retain their full text and LF line breaks.

For a cluster with C physical columns, R physical rows, L visible labels per occupied row (0, 1 or 2), and port separation G:

- Width = 10 + 52C + (C − 1)G.
- Height = 10 + R(52 + 10L) + (R − 1)G.
- When reserving number labels for selected console rows, calculate each row separately and sum the row heights. Empty positions do not collapse the tracks.

| Rows | Visible labels per row | Height at default G = 2 | Maximum height at G = 4 |
|---|---:|---:|---:|
| 1 | 0 | 62 | 62 |
| 1 | 1 | 72 | 72 |
| 1 | 2 | 82 | 82 |
| 2 | 0 | 116 | 118 |
| 2 | 1 | 136 | 138 |
| 2 | 2 | 156 | 158 |

Every valid cluster fits vertically in the 158 px internal height of a 1U Unit. A 32-column standalone patch-panel cluster is wider than a Unit even at zero port separation; its standalone viewport scrolls horizontally.

## Unit placement

`vertical_offset` is an integer pixel offset from the top of the Unit's internal area. Its range is 0 through (internal Unit height − complete child card height). It belongs to the Unit's placement of a Cluster or Panel, not to the child's appearance. Child dimensions include their own border and padding. Placement must remain within the internal bounds, without overlapping other components. The same rules apply for 1U through 4U. Scrollbars accommodate viewport limits rather than invalid equipment placement.

A representative 48-port switch uses three 2×8 RJ45 clusters and one 2×2 SFP cluster. At default port separation of 2 px, their widths are 440, 440, 440 and 116 px. With 2 px between the four clusters, they occupy 1442 px of the 1622 px internal Unit width, leaving 180 px for additional components and their separation. At maximum port separation of 4 px, the corresponding width is 1486 px, leaving 136 px.
