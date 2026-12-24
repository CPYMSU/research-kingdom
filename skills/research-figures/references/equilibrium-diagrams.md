# Showing a mechanism with two equilibria

A market diagram compares two states: before the change and after it. It answers which curve moved, where the market went and what this did to price, quantity and spending. It says nothing about the path or the time between them.

## Seven steps

1. **Write the change as a sentence.** "A landslide closes the pass, so sellers offer less flour at every price." The sentence names the curve that moves.
2. **Decide what stays.** The other curve stays, and the market moves along it. If two curves move, draw the first move, then the second, and give each its own arrow.
3. **Write the curves as functions with elasticities**, for example $Q = (1-\ell)P^{\varepsilon}$ for supply and $Q = P^{-\eta}$ for demand. Name the source of each elasticity: estimated in the paper, taken from a study, or assumed.
4. **Compute the equilibria.** `diagrams.meet` finds the crossing. Compare it with the closed form or with the numbers in the text, and let the script stop when they differ. `figure4` in the gallery does this.
5. **Draw** the curves with `diagrams.curve`, the points with `before` and `after`, the arrow with `shift` and the movement of the market with `travel`. Call `diagrams.name_points` last, because it looks for places that are still free.
6. **Add areas only when the paper speaks about spending or income.** `diagrams.spending` splits the change into a price effect and a quantity effect, which add up to the whole.
7. **Say in the caption** what moves, what stays, which values are assumed and whether the diagram is to scale. Write "Schematic" when it is not.

## The signs

| Element | Drawing |
|---|---|
| Curve before the change | grey and dashed, $S_0$ or $D_0$ |
| Curve after the change | vermillion, $S_1$ or $D_1$ |
| Curve that stays | black |
| Movement of the curve | an arrow between the two curves, away from the points |
| Movement of the market | a thick vermillion stretch on the curve that stays |
| $E_0$ and $E_1$ | an open and a filled circle, with dashed guides to the axes |
| Price effect | pale vermillion |
| Quantity effect | pale blue, or grey when blue has a meaning in the paper |
| Spending in both states | light grey |

Axes begin at 0, end in arrowheads and carry only the names of the values that matter: $P_0$, $P_1$, $Q_0$, $Q_1$.

## Common cases

- **Which variable moves the curve?** A variable on an axis moves the market along a curve. Everything else shifts a curve.
- **Steep or flat.** The same shift gives a large price change where the other curve is steep and a large quantity change where it is flat. Two panels with one difference show this better than a sentence. Use the same shift and the same axes in both.
- **Short and long run.** Draw two supply curves through $E_0$, a steep one for the first months and a flat one for later. The market goes to $E_1$ on the first and to $E_2$ on the second. This shows time without a time axis.
- **A buyer or seller at a fixed price.** The curve is horizontal, and the whole change goes into quantity.
- **Linked markets.** Give each market its panel and draw them in the order in which the change travels. The price from the first panel enters the second as the reason for its shift. Use the same letters in both.
- **Someone who owns the good.** A higher price also changes the income of a seller, so the demand of an owner can move in another direction than that of a buyer. Draw the two groups in separate panels.
- **More than one possible outcome.** Draw each one, or scan the range of values and report where the answer changes its sign. Two end points are not enough.

## A slope from a regression

A coefficient gives the slope of a curve only when the regression holds the other reasons for a shift fixed. Say which elasticity the slope is, and for which horizon. When the estimate covers a range, draw the two limits as a band and not only the middle.

## Before it goes into the paper

- The drawn points lie on both curves, and the areas add up to the change in spending.
- The words "rise" and "fall" in the caption agree with the picture and with the signs in the text.
- The reader can say without the text which curve moved and why.
- Beside the diagram stands the matching observation, or the text says that the diagram is only an idea.
