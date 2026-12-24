# Captions

A reader who sees only the figure and its caption should learn the finding, understand every mark and know how far the finding reaches.

## Four parts, in this order

1. **The finding** in one sentence, with the group and the period it holds for. The sentence claims no more than the figure shows. A pattern without a test is a pattern, not an effect.
2. **The panels.** "(a) Mean price in … (vermillion) and … (grey)." Name what is measured, then the key to each mark, line, band and symbol that has no name in the figure.
3. **Definitions**: the sample and its size, the unit, the base of an index, the meaning of intervals, adjustments, points outside the frame and values that are missing.
4. **The source**, and for a model the assumed values.

Leave out methods that the text explains, praise, and words such as "clearly" or "interestingly".

## An example

Before:

> Figure 5. Results for flour prices. Source: own calculations.

After:

> Figure 5. The more a town had relied on the pass, the dearer its flour became. (a) Change in the price from the first year to the full months of the closure, on a logarithmic scale. Each dot is a town and each black line is the mean of its group. The ranges under the axis give the share of flour that had come over the pass. (b) Both prices in seven towns, chosen at even steps in the order of reliance. Vermillion marks towns that had relied on the pass. Invented data.

The second version names the finding, every mark and the rule by which the seven towns were chosen.

## Numbers from the analysis

Write the caption as a template and fill it from the facts file:

```python
text = "In month {price.month:0} these prices were {price.peak:0}% and {price.others:0}% above the first year."
caption = facts.fill(text)      # {name:1} prints one decimal, {name:+1} also prints the sign
typed = facts.typed(text)       # numbers that somebody typed into the template
```

A caption then changes together with the data. `scripts/gallery.py` keeps all captions in one place in this way.

## Alternative text

One or two sentences for a reader who cannot see the picture: the kind of figure, what goes up or down, and the comparison that matters. It repeats neither the caption nor every number. `place_in_word.py --alt alt.json` writes it into the Word file.

## When a word or a number changes

The same term stands in the text, in the axis, in the key, in the caption and in the alternative text. Search for it in all of them. When a figure changes, read again each sentence that points to it. "The dashed line in Figure 4" is wrong as soon as the line is solid.
