# The design language

All values are set in `scripts/figstyle.py`. Change them there, once for the whole paper, when a journal or an author has another style.

## Size

| Element | Value | Reason |
|---|---|---|
| Width | the text column of the manuscript, or 180 mm across two journal columns | Nothing is scaled afterwards, so type and lines print as they were drawn. |
| One panel | about 3.5 to 4.5 in wide: `fs.figure(2.4, width=3.8)` | A single small panel stretched over the whole column looks empty. |
| Height | up to 3.5 in, and often 2 to 2.6 in | Word moves a figure that does not fit to the next page and leaves a hole. Two figures of 2.5 in fit where one of 5 in does not. |
| Panels | placed in inches with `fs.row` or `fs.axes_at` | The same call gives the same edges in every figure. |

Some templates indent the text inside the margins, so the real column is narrower than the page suggests. `check_figures.py page` measures it.

## Type

- Arial or a font with the same widths. `fs.setup()` picks the first one that is installed and falls back to DejaVu Sans.
- 7.5 pt for axis names and headings, 7 pt for tick labels and names beside lines, 9 pt bold for panel letters. No word is smaller than 6 pt.
- Text is black (`INK`) or dark grey (`MUTED`), never the colour of a line. Pale text disappears in print.
- Variables are in italics with subscripts, as in the paper: $P_0$, $Q_1$.

## Colour

| Name | Value | Use |
|---|---|---|
| `INK` | #1a1a1a | text, main estimates, the curve that stays |
| `MUTED` | #5c5c5c | secondary text and guide lines |
| `GREY`, `LIGHT`, `SHADE` | #b3b3b3, #d4d4d4, #efefef | context: other units, areas, shaded periods |
| `VERMILLION` | #D55E00 | what changed, or the group that the paper is about |
| `BLUE`, `GREEN` | #0072B2, #009E73 | a second and a third group |
| `PURPLE` | #CC79A7 | a fourth group, always with another shape or a name |
| `ORANGE`, `SKY` | #E69F00, #56B4E9 | areas with a name only, because lines in these colours are too pale on white |

The six colours come from the palette of Okabe and Ito, which was made for readers with colour blindness. Vermillion, blue and green stay apart for them in every pair. Vermillion and green are the same grey in a black and white print, so a difference in shape or line style repeats the difference in colour.

- **One meaning.** Write the meaning of each colour into the figure plan. If vermillion is one group of towns in Figure 1, it is that group in Figure 6. A new meaning needs another colour, or grey.
- **Few colours.** Three in a panel are enough. With more groups, colour the one that matters and leave the others grey, or give each group a small panel.
- **Pale and full.** A pale version of a colour (`fs.tint`) shows single units or other years. The full colour shows the mean or the year in question.
- **Ordered values** go from pale to dark in one colour. Values around a midpoint take two colours with grey in the middle.

## Lines and marks

Axes are 0.6 pt with ticks outside, and there is no frame on the right or at the top and no grid. Data lines are 1.1 to 1.3 pt. Points for single units are 3 to 4 pt and means are 5 pt with a white edge. Old or predicted curves are dashed. Checks that were planned are filled and later ones are open.

## Names and keys

- Put the name beside the line or the group. `fs.label` places one name, `fs.end_labels` names lines at their right ends and keeps the names apart, and `fs.key` makes a key when names do not fit.
- Every symbol, line style, band and colour has a name in the figure or a key in the caption. Look for forgotten ones: the open triangle, the thin line, the shaded band.
- Label the few numbers that the text discusses. A number on every point is a table.
- A name may cross a line only with a white halo (`halo=True`), and only when no free place exists.

## Scales

- Units that a reader knows: per cent, years, crowns per sack, tonnes. Log changes keep their positions and get labels in per cent with `fs.percent_axis`.
- One vertical scale in each panel. A second scale is allowed only for the same variable in another unit.
- Bars begin at zero. Lines and points may begin elsewhere, and then the axis shows it.
- Panels that are compared share their scale. If they cannot, say so in the caption.
- A point beyond the frame becomes an open triangle at the edge, and the caption gives the number of such points. `fs.save` stops when the limits cut off data without a sign.

## Numbers

- `facts.text("price.peak", 0, signed=True, unit="%")` prints a value from the analysis and remembers it. `fs.save` reports every other number in the figure.
- Values are rounded half up, as readers round, with a true minus sign and commas in thousands. The figure, the caption, the text and the table show the same number of decimals.
- Printed parts add up to the printed total. When rounding breaks the sum, print another decimal.

## Panels and headings

A bold lower-case letter stands at the upper left, aligned with the outermost label. A heading of a few words says what the panel shows, with the unit in a second line when the axis has no name. The figure has no title and no source line, because the caption holds both.

## On a dark page

Colours for a screen with a dark background are chosen again and not inverted. `assets/explainer.html` has both sets. Test the new ones with `check_figures.py colours "#f0894a,#ededed" --background "#161616"`.
