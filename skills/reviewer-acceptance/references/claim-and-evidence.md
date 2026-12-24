# Claim and evidence

For a disputed inference, trace the decision the reader is trying to make back to the comparison that could answer it. Examples below are synthetic.

## Establish comparability

Record the population, outcome, units, comparison, horizon and source of variation for each relevant estimate. Identify the planned result, later checks and any remaining alternatives. Use the same question to sort evidence.

- **Same target.** Compare changes in magnitude, sign and uncertainty separately. An estimate can lose precision while its size stays similar. If the sample and method both change, identify what can still be attributed to either.
- **Changed target.** A conditional coefficient after controlling for a channel, an average over a different population or an annual series of pooled observations can answer another question. Explain the difference. Check how much the samples overlap before treating agreement as independent evidence.
- **Comparison between groups.** Define both groups and use the contrast with its own uncertainty. One significant coefficient and one imprecise coefficient can be close. Check whether an interaction, joint test or appropriate paired comparison addresses the request. Inspect the dependence assumed by the test.
- **Model or mechanism.** Identify what is imposed, what follows under which conditions and which observation would discriminate among explanations. Compare predictive claims with an appropriate simple benchmark on the same observations.

Choose inference from the design. Check the null, direction, uncertainty, dependence, small-sample limits and the number of independent units the design permits. If a reviewer requests another method, evaluate its assumptions and explain what would change. The widest interval need not be the most credible one.

## Diagnose a change

Follow sample construction from eligibility through missingness, transformations and estimation. If an influential unit is plausible, inspect existing diagnostics first. When authorized and informative, omit units at the relevant level in turn and compare the estimate, interval, weight and variation. Keep the original sample. Verify suspect entries with the raw file and provider documentation. Distinguish a genuine exceptional event from a reporting change. Explain where the pattern holds if the reason remains unknown.

## Explain a discrepancy

A reviewer who sees two results disagree wants to know why. Work towards three sentences: what each result measures, what produces the gap and what the reader can conclude. The usual sources are the weights, the observations included, the scale of the outcome, one influential unit, a change in the records and chance. Test the explanation as strictly as any other claim.

1. **Say what each method counts.** One plain sentence often does most of the work. “The log regression counts every district equally, while the Poisson regression in effect counts every visit equally.”
2. **Change one thing at a time.** Keep the sample and the weights, and change the method. Keep the method, and change the weights. Repeat without the influential unit.
3. **Reverse the order.** The part of a gap credited to a step can depend on which step comes first. Report such a share only if it stays similar in the other order.
4. **Attach the uncertainty.** Give the interval for the difference itself. If it includes zero, leave out any story about why two groups behave differently.
5. **Separate the pattern from its reason.** The estimates can show that one district produces most of the gap. Why that district differs needs a source of its own or the word “may”.
6. **End with a finding.** “The data do not establish a relation” reports only what is missing. The same estimates say what was learned. “One more opening hour goes with a change in total visits of between −3% and +7%. Most of the +21% came from District 17, where a new library opened.” If the range is too wide to be useful, give both ends once and name the data that would narrow it.

A synthetic table shows why the order matters.

| Effect on library visits, % | Each district counts equally | Each visit counts equally |
|---|---:|---:|
| Log regression, all districts | +21 | +2 |
| Poisson regression, all districts | +12 | +2 |
| Log regression, without District 17 | +6 | +2 |
| Poisson regression, without District 17 | +6 | +2 |

Starting from +21, a change of weights closes the whole gap of 19 points, yet a change of method closes 9 of them on its own. “The weights explain everything” would be wrong. Two other statements hold. District 17 produces 15 of the 19 points. In the remaining districts the method makes no difference, and the answer depends on whether districts or visits count equally.

If no check separates the possible causes, say which ones remain and what would tell them apart. A good explanation can also confirm the reviewer's doubt. The paper then reports the smaller result and says what made the larger one appear.

Before declaring data unavailable, distinguish what the authors used, what the provider collects, what can be linked and what can be accessed for this population and period. If a respondent's motive matters, specify what evidence could distinguish it from another explanation.

## Check the cited cell

Match each contested number in the final reply to its outcome, table, panel, row, column and sample in the rendered version. Trace estimates, errors, intervals, p-values and stars to the same analysis output. Verify the legend and rounding. The ratio of a coefficient to its standard error can flag an anomaly in a conventional test of zero. A resampling test may use a different reference distribution. Inspect the actual procedure. If a source formula is wrong, recheck every result it feeds, including other tables, graphs and discussion.

The broad local scan compares signed decimals and percentages and warns about missing values in simple, singly cited tables. Other values in the document can mask a mismatch. For exact displayed values use a UTF-8 checklist with one row per comparison. Here is a synthetic excerpt.

```markdown
Table 2. School-clustered estimates
| Outcome | Estimate | SE | p | Schools |
| --- | ---: | ---: | ---: | ---: |
| Rural minus urban | +0.30 | 0.74 | 0.690 | 54 |
```

For a reply headed `Response 1` with the sentence “Table 2 reports a difference of +0.30 days (SE 0.74, p = 0.690) across 54 schools.” use this file.

```csv
response,source,table,row,column,claim
1,paper,Table 2,Rural minus urban,Estimate,difference of +0.30 days
1,paper,Table 2,Rural minus urban,SE,SE 0.74
1,paper,Table 2,Rural minus urban,p,p = 0.690
1,paper,Table 2,Rural minus urban,Schools,54 schools
```

```
python scripts/check_reply.py --report report.md --reply reply.md --manuscript paper.md --appendix appendix.md --cells cells.csv
```

- Use `paper` or `appendix`. A unique caption such as `Table 2` or `Table S1` must precede a single rectangular Markdown pipe table with one header. Match the first column's row label and the named data column exactly. Use one plain number per cell.
- Copy a unique excerpt of the author's answer containing one number, including any sign, inequality or percent symbol. Its paragraph must cite just that table. Keep the table identifier outside the excerpt. Quote CSV fields containing commas.
- The comparison permits equivalent decimal formats. It flags further rounding, changes in sign or percent unit, and inequality changes. It cannot infer units expressed in words, the meaning of a row or the validity of a test. Inspect these manually. A match covers only the selected entry.
- FIX includes unresolved cell checks. Inspect the cited evidence before changing any value. Missing or duplicate labels, combined panels, embedded images, formatted coefficients with stars and complex cells need manual verification. Do not alter the manuscript to accommodate the parser.

## Decide what the reader can infer

Compute economically meaningful magnitudes and bounds using the correct transformation, baseline and range. Distinguish a percentage change from a difference in percentage points. Preserve meaningful uncertainty. For example, if an estimate shrinks from +12% to +1% without one district, both the full-sample result and its concentration matter. Verify a suspected reporting change before attributing the difference to it.

Retain facts that change the inference, wherever they were first found. Keep an untested explanation conditional. Trace the narrowed claim through the title, abstract, figures, highlights and conclusion. State what a decision-maker can learn without upgrading the design.
