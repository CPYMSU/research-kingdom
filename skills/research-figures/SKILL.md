---
name: research-figures
description: Plan, draw, check and place the figures of a research paper in one visual language. Derive the set of figures from the argument, choose a form for each question, draw at the printed size with the bundled Python style, take every number from the analysis, show a mechanism as a move between two equilibria, write captions that open with the finding, find texts that collide, and put vector figures into a copy of the Word manuscript. Use for new paper figures, a figure plan, a redraw or upgrade of existing figures, captions, supply and demand diagrams, colours, figures that do not fit the column, or an interactive page that explains a model. Also for 可視化、数据可视化、論文插圖、論文配圖、畫圖、圖組、圖表升級、重畫圖、圖題、圖注、供需圖、均衡圖、桑基圖、配色、互動頁面. To judge the figures of a finished paper, use research-kingdom.
license: MIT
metadata:
  author: "Peiyuan Cai (CPYMSU)"
  version: "1.2.0"
  companion: research-kingdom
---

# Research figures

Many readers look at the figures before the text. The set should carry the argument by itself, and each figure should answer one question that the reader has at that point.

- **The analysis writes the numbers, and the figure reads them.** A number typed into a figure or a caption is wrong after the next change in the data.
- **Draw at the size of the print.** Letters shrink with a figure that is scaled down, and a figure that is too tall leaves a hole in the page before it.
- **A figure is finished when someone has looked at it on its page.** Scripts find collisions and small type. They do not notice a misleading choice.

Fit the work to the request. For a single figure begin with section 3, and for a redraw with section 9. For captions or colours use that section alone. Leave the rest of the paper as it is, and list the sentences that a new figure makes wrong.

## 1. Settle the terms

Ask, or infer from the material and say what you assumed:

- where the figures will be printed, with the journal's rules on number, colour and file format;
- where the numbers come from. When there is only a picture or a rounded table, ask for the data instead of reading values off it;
- what may change: form, order, captions or number of figures;
- which colours already have a meaning in this paper.

```sh
python scripts/check_figures.py page manuscript.docx
```

The command gives the width for the figures. It also notices text that is indented inside the margins, as in some journal templates.

## 2. Plan the set before drawing

Write the argument as a row of questions and give each one its figure in the [plan](assets/figure-plan.md). An empirical paper often needs this row: what happened, who was affected, how it works, what a plain comparison shows, how large the effect is beside the prediction, whether it holds, and which explanation fits. One figure proves the [system](https://github.com/CPYMSU/research-kingdom/blob/main/skills/research-kingdom/references/system-thinking.md). It draws the whole as if every part stood alone and beside it the whole with everything that the parts pass on to each other. A closed path can add how the whole comes back to the parts. Mark each arrow as observed, derived or inferred. Without such a figure the set stops at the phenomenon. Leave out what this paper does not need. Tables and diagnostics belong in the appendix. When the whole set is new, draw two or three figures and show them to the author before the rest. [Planning](references/planning.md) has the reasons and a completed plan.

## 3. Choose the form from the question

[Forms](references/forms.md) leads from the question to the form, to the way in which that form misleads and to the function that draws it. The [gallery](assets/gallery.png) shows the complete set of a fictional paper.

```sh
python scripts/gallery.py OUT --sheet
```

## 4. Draw in one visual language

Copy `figstyle.py` and, when needed, `forms.py` and `diagrams.py` next to the project's figure scripts. The project can then be redrawn without this Skill.

```python
import figstyle as fs

fs.setup(width=6.5)                            # the width from section 1
facts = fs.Facts("facts.json")                 # written by the analysis
fig = fs.figure(2.4)                           # inches at print size
left, right = fs.row(fig, 2, bottom=0.42, height=1.7)
left.plot(months, price, color=fs.VERMILLION)
fs.label(left, 17, price[16], facts.text("price.peak", 0, signed=True, unit="%"), dy=3)
fs.letters(fig, [left, right], ["What happened", "Who was affected"])
fs.save(fig, "fig1_episode", "figures", facts=facts)
```

The [design language](references/design-language.md) gives every value and its reason. These rules matter most:

- Title, source and method go into the caption. A panel has a bold letter and a short heading.
- Each line, group and symbol has its name beside it or in a key.
- A colour keeps one meaning in all figures of the paper. Grey is context. Shape or line style repeats the difference, for readers who do not see the colour.
- Axes show units that a reader knows, such as per cent or crowns per sack. Each panel has one vertical scale.
- Every observation is in the picture, or the caption says how many are not.

A project that draws in R or Stata keeps its tool and takes over the values. [Code](references/code.md) describes the modules and the way from the data to the page.

## 5. Show a mechanism as a move between two equilibria

Decide first which curve moves and which one stays. Draw the old curve grey and dashed, the new one in vermillion and the one that stays in black. Let the code compute E₀ and E₁, and mark the stretch of the unmoved curve along which the market travels. A slope stands for an elasticity, so name its value and its source. An equilibrium diagram has no time axis. The [guide](references/equilibrium-diagrams.md) covers areas, short and long run, two linked markets and the checks.

## 6. Write the caption

Open with the finding in one sentence. Then say panel by panel what is shown and what each mark means. End with the definitions, the sample, the meaning of intervals and the source. Let the script fill in the numbers. Add an alternative text for readers who cannot see the picture. [Captions](references/captions.md) has examples.

## 7. Check

`fs.save()` stops when something leaves the canvas, the axis limits cut off data, two texts touch, a line touches a text, a text is small or pale, or a number was typed by hand. Repair the figure. `strict=False` writes the files for a look, and `accept=` is only for a text that you have looked at.

```sh
python scripts/check_figures.py colours "#0072B2,#D55E00,#009E73"
python scripts/check_figures.py files figures --width 6.5
```

Then look at every figure at its printed size and at the whole set side by side. Compare each number with its source, ask what a hurried reader would conclude, and go through the [mistakes](references/mistakes.md). Say in the report what you looked at.

## 8. Put it on the page

Work in a copy. The first command replaces the picture beside each caption, and Word prints it as a vector drawing.

```sh
python scripts/place_in_word.py manuscript.docx copy.docx 1=figures/fig1_episode 2=figures/fig2_flows
powershell -ExecutionPolicy Bypass -File scripts/export_pdf.ps1 -In copy.docx -Out copy.pdf
python scripts/check_figures.py document copy.pdf
```

The export needs Word on Windows. Elsewhere, export the copy by hand. In LaTeX, include the PDF files at their own size. Look at each page with a figure: the hole before it, the caption beside it and the size of its letters next to the text.

## 9. Upgrade existing figures

Keep every figure of the author in its place and keep its question. Improve the form, add the detail that shows what really happened, and give every mark a name. New figures come after the old ones and do not replace them. Keep the symbols and colours that the text names, or list the sentences that must change. Compare old and new side by side, and give the author a short note for each figure on what changed and why.

## 10. Make a page or slides, only when asked

[Pages and slides](references/pages-and-slides.md) has the rules, and [explainer.html](assets/explainer.html) is a working page with one market that the reader can move. Save it as a local file. Publishing needs its own request.

## Report

Say which figures were drawn and where they are, which checks passed, what you looked at yourself, and what nobody has checked. List the sentences and captions that now need a change, and every number that did not agree with its source. Name one next step.
