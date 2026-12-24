# From the question to the form

Find the reader's question, take the form, and read how that form misleads. The last column names the function to copy. `figure1` to `figureA1` are in `scripts/gallery.py`, and names with a module are in `scripts/`.

| The reader asks | Form | How it misleads | Copy |
|---|---|---|---|
| What happened, and when? | Lines over time, with the event shaded and the turning point labelled | An index hides the level. Say what the base is, and give the level once. | `figure1`, `fs.period` |
| How did a total change? | A bridge from the old total through its parts to the new one | The rounded parts do not add up, and a reader notices. | `forms.bridge` |
| Who deals with whom? | Flows between few groups, on one scale in all panels | More than ten names become a tangle. Join the small ones. | `figure2`, `forms.flows` |
| How is the key variable spread? | One dot for each unit, or a histogram when there are hundreds | A mean hides two groups. Mark the threshold that the paper uses. | `figure3` |
| Do weights change the picture? | Paired bars: share of units and share of people, value or trade | A few large units may carry the result. | `figure3` |
| How does the mechanism work? | A market diagram with two equilibria | A line drawn by eye can show the opposite of the numbers. | `figure4`, `diagrams` |
| Do the groups differ? | Strips with every unit and the mean of each group | Bars of means hide the overlap of the groups. | `figure5`, `forms.swarm` |
| Which units, by name? | A line from the old value to the new one | Chosen examples look like proof. Say by which rule they were chosen. | `figure5`, `forms.before_after` |
| How large is the effect? | The observations, the means of equal groups and the fitted line | The drawn slope differs from the one in the table when other variables were left out. | `figure6`, `forms.partial`, `forms.bins` |
| Is it the size that theory predicts? | The predicted range behind the estimate | A range that covers everything cannot be missed. Give the values behind it. | `figure6` |
| Does it hold? | Estimates with intervals, one row each, on one scale | Checks that were added after seeing the data look planned. Draw them open. | `figure7`, `forms.forest` |
| Which explanation fits? | The signs that each one predicts, beside the measured ones | Predictions written after the result fit by construction. Say when they were written. | `figure8` |
| How did it spread? | A row for each unit, a cell for each period and three states | The threshold makes the picture. Give it in the key, and leave missing cells empty. | `figureA1`, `forms.states` |
| What came before and after the event? | One estimate and interval for each period, with the base period marked | A trend before the event is explained away. Show enough periods before it. | `forms.forest` on its side, or lines |
| Does the relation change at a threshold? | Means of equal groups on both sides, with a line for each side | The fit suggests a kink that the points do not show. | `forms.bins` |
| How did a distribution change? | Two cumulative curves, or strips side by side | Overlapping histograms with transparent bars cannot be read. | `figure5` |
| What is the total made of, over time? | One small panel for each part, on the same scale | In stacked areas only the lowest part has a straight base. | `fs.row` |
| Which is largest? | Dots in order of size, with names | An alphabetical order hides the ranking. | `forms.before_after` |
| Where is it? | A map, only when the place itself matters | Large empty regions dominate. Often a ranked list says more. | |

## When there are many points

`fs.point_labels` places names beside the points of a scatter plot and returns the names that found no free place. Name fewer points when the list is not empty. `forms.edge_points` draws a point beyond the frame as an open triangle at the edge and returns their number for the caption. Prefer a wider frame when only a few points would leave it.

## When no form fits

Write the finding as a sentence with its two or three numbers. Many weak figures began as a sentence that did not need a picture.
