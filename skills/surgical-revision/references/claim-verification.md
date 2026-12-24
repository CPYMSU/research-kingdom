# Verifying reviewer claims

A reviewer's number is a claim about the authors' own work. So is every sentence that begins “the authors claim”. Check both before answering them.

## What to check

For each item, extract every checkable statement: a value, a count, a p-value, a sample size, a direction, "the paper claims W", "the paper omits X", "the main text does not report Y", "the test treats Z as independent". For each, record:

| Field | Content |
| --- | --- |
| `item` | the item ID |
| `claim` | the statement, verbatim or tightly paraphrased |
| `verdict` | CORRECT / PARTLY CORRECT / INCORRECT / CANNOT VERIFY |
| `our_values` | the values in the authors' files, with path and key, table, line or cell |
| `reported_in_submission` | where the submitted main text, supplement or data file already reported it, with a short quote |
| `in_main_text` | whether the main text (not only the supplement) states it |
| `discrepancies` | any mismatch between the manuscript, supplement, data and project records found on the way |

## How

1. Search the submitted materials first (main text, supplement, data README), then the project's own records (number registers, frozen protocols, result files, scripts).
2. Recompute when the files allow it, from the saved data and scripts, without changing them. Save scratch work outside the project.
3. Give the ledger to a second, independent checker whose task is to prove each verdict wrong: re-open sources, recompute, search for another table with a different value, and test every "not reported". Keep its corrections.
4. A discrepancy the reviewer did not raise follows rule 4 of the skill: the number stays as submitted, marked red, listed for the author with the reproduced value.

## Reading the result

- **Correct and already reported elsewhere** — the reply gives the location; the text moves or repeats it only where the item asks.
- **Correct and not reported** — answer with the result and its location after the change.
- **Partly correct** — answer the correct part; explain the rest with evidence, briefly and without contesting tone.
- **Incorrect** — give the correct value and its source; a change is needed only if the paper's wording invited the misreading.
- **Cannot verify** — say what would be needed; do not concede or deny.
- **No checkable statement** — “overstated”, “not convincing” or a low rating is an opinion. Look for the reason behind it and check that. An opinion alone changes no sentence of the paper.

Conflations are common: two different tests with the same p-value, a count from one sample attributed to another, a supplement table read as a main result. Name the two quantities and what each measures.
