# From the data to the page

```
data → analysis → facts.json → figure script → PNG, PDF, SVG and a record → copy of the manuscript → PDF → look
```

Each step reads only what the step before it wrote. The analysis computes every number once and writes it to `facts.json` in the unit in which it will be printed. The figure script draws and prints and estimates nothing. The line in a figure is compared with the estimate in the facts, and the script stops when they differ.

## Set up a project

```
figures/
  figstyle.py  forms.py  diagrams.py     copied from this Skill
  analyse.py                             writes facts.json
  make_figures.py                        one function for each figure
  captions.py                            templates for captions and alternative texts
  facts.json
  output/                                PNG, PDF, SVG and one JSON record for each figure
```

The modules need Python 3.9 or later with numpy and matplotlib. `place_in_word.py` needs lxml, and checks of PDF files need PyMuPDF. They were tested with matplotlib 3.10.

## The style module

| Call | Purpose |
|---|---|
| `fs.setup(width, font, size)` | Sets the printed width and the type for all later figures. |
| `fs.figure(height)`, `fs.row(fig, count, bottom, height, …)`, `fs.axes_at(…)` | Place the canvas and the panels in inches. |
| `fs.letters(fig, axes, headings)` | Panel letters with short headings. A line break in a heading starts a second line. |
| `fs.Facts(path)` | `facts["a.b"]` gives a value, `facts.text("a.b", 1)` a label, `facts.fill(template)` a caption. |
| `fs.label`, `fs.end_labels`, `fs.point_labels`, `fs.key` | Names beside marks, at line ends, beside points, and in a key. `fs.point_labels` looks for free places by itself. |
| `fs.period`, `fs.zero_line`, `fs.percent_axis`, `fs.years_axis`, `fs.bare` | Shaded periods, reference lines and axes. |
| `fs.tint(colour, share)` | A pale version of a colour. |
| `fs.save(fig, name, folder, facts)` | Checks the figure and writes it. |

`forms.py` holds bridges, flows, strips, forests, before and after, state grids and adjusted scatter plots. `diagrams.py` holds the market diagrams. Read the first lines of each function, because they say what it expects.

## What the check does

`fs.save` draws each text alone and compares its ink with the rest of the picture. It reports two texts that touch, a line that touches a text, text that is too pale for its background, text below 6 pt and anything outside the canvas. It also reports data points that the axis limits cut off, an axis with a multiplier such as 1e6, and numbers that did not come from the facts. Years and the base of an index ("2015 = 100") may be typed.

- `accept=("price",)` lets a text pass after you have looked at it. A whole sentence of the report works in the same way. The record keeps the list.
- `strict=False` writes the files in spite of the faults, for a first look.
- A drawing function that prints numbers by itself needs `facts.register(0, "sacks.before", …)`.

The check knows nothing about the meaning. It also cannot see that a line hides another line, or that a point hides behind a bar. Saving a picture with few colours can turn one colour into another, so look at the last file and not only at the first.

## Files

| File | Use |
|---|---|
| PDF | LaTeX and most journals. Fonts are embedded as TrueType, never as Type 3. |
| SVG | Word. Letters are outlines, because Word spaces live text in an SVG unevenly. |
| PNG, 600 dpi | A look, and programs that read no vectors. |
| JSON | Size, texts, the source of each number, and checksums of the files. |

The same data give the same files, byte for byte, on the same computer. A changed checksum therefore means that something in the figure changed.

## Word

`place_in_word.py` replaces the picture beside each caption, sets the size at which the figure was drawn, keeps the caption with its figure and removes pictures that are no longer used. It writes a new file and leaves the manuscript alone. It stops when it cannot tell which paragraph is the caption. Captions and text are not changed, so edit those by hand or with [Surgical Revision](https://github.com/CPYMSU/research-kingdom/tree/main/skills/surgical-revision).

- Word prints an SVG as a vector drawing. It prints a PNG with about 200 dpi, even when the file holds more.
- "Print to PDF" turns every figure into pixels. Export the PDF from Word instead.
- A paragraph with an exact line height cuts off the picture inside it. The script points this out.
- `export_pdf.ps1` starts a hidden Word of its own. It neither uses nor closes a Word that the author has open.
- A file made by a converter may have no page size. Set the size and the margins first, because the width of the column depends on them.

## LaTeX

```latex
\begin{figure}[t]
  \centering
  \includegraphics{figures/fig1_episode.pdf}  % no width: it was drawn at the width of the column
  \caption{…}
\end{figure}
```

`\the\columnwidth` in the document prints the width in points. Divide by 72.27 for inches.

## Other programs

A project in R or Stata keeps its program. Take over the printed width, the type sizes, the colours with their meanings and the facts file. `check_figures.py files` reads the exported PDF, SVG and PNG files from any program, but it cannot find colliding texts in them, so look at these figures with more care.
