---
name: research-exploration
description: Search data for new, explainable patterns before a research question is fixed. Run several lines of exploration side by side, write each candidate's mechanism and failure rule before computing it, record everything that was tried, test striking results against common data artefacts, have someone else try to break the survivors, and pass a short ranked list to a separate test. Use for exploratory data analysis, data mining for paper ideas, topic or candidate screening, parallel experiments, anomaly scans, or deciding whether a surprising pattern is real. Also for 探索性數據挖掘、探索性数据分析、多線並行實驗、多线程实验、數據掃描、挖掘規律、找選題、候選篩選、這個規律是不是真的. For a question that is already fixed, use research-protocol.
license: MIT
metadata:
  author: "Peiyuan Cai (CPYMSU)"
  version: "1.3.0"
  companion: research-protocol
---

# Research exploration

Find patterns that deserve a proper test. The result is a short ranked list. Each entry gives the pattern, the reason it might occur, what else could explain it and the test that could refute it. A search that keeps nothing is complete once it reports what was tried.

- **The search uses up its data.** A pattern chosen because it stood out in a table cannot be confirmed by the same table. Reserve some data before you begin.
- **Doubt the most striking result first.** A change in how the data were collected or chosen can look larger than anything people did.
- **A survivor is still untested.** Many fail or become narrower in the next study. Say so in the report.
- **A pattern is a window.** It may be tiny, and it has to open onto a [system](https://github.com/CPYMSU/research-kingdom/blob/main/skills/research-kingdom/references/system-thinking.md) that a later study could prove. Look for other patterns that may come from the same mechanism, because several phenomena reveal a system better than one. A candidate that can only ever explain its own object is set aside, however certain it is.

Fit the work to the request. If someone already has a pattern and asks whether it is real, begin with section 5 and note that no plan came before it. A quick look needs one line, a few cards and a ledger. To resume earlier work, read its rules, ledgers and list of deviations, then run `check`.

## 1. Set the terms

Confirm the stage. This work ends with a short list. Writing a paper, running the later test, sending anything out and publishing all need their own request. Work in a private folder outside any public checkout, and keep access keys and personal data out of it.

Settle these points with the author, or infer them from their material and say what you assumed:

- where to look: a body of data, a market, a policy or a puzzle;
- the author's own bar, for example surprising to specialists, explained by a mechanism with a prediction of its own, and useful for a decision;
- what is already known, published or rejected;
- what anyone has already seen in these data;
- what would be different in the world if such a pattern were true, answered with [five questions](https://github.com/CPYMSU/research-kingdom/blob/main/skills/research-kingdom/references/future-and-world.md);
- what stays reserved, such as later years, other places or other events. If nothing can be reserved, say so, because the search can then only suggest.

Choose a start. **Story first** lists possible mechanisms and computes what each one predicts. **Data first** describes the data, lists anomalies and attacks each one before explaining it. **Dispute first** looks for something that people can only argue about and asks which observation would decide it. Such a question can [open a field](https://github.com/CPYMSU/research-kingdom/blob/main/skills/research-kingdom/references/future-and-world.md#works-that-open-a-field). Change to data first when the stories keep leading to familiar findings.

```sh
python scripts/explore.py init WORK --lines prices,products --title "TITLE" --hold-out "all 2025 values"
python scripts/first_look.py structure table.csv --time year --key country,product --hold-out 2025
```

`init` writes RULES.md for everyone, a SUMMARY.md to complete at the end and one folder for each line. A line's folder holds its PLAN.md, a DEVIATIONS.md for later changes, scripts and outputs. `structure` shows coverage, repeats and changes of source, and only counts the reserved rows.

## 2. Divide the search into lines

A line is one body of data or one way of looking, with its own folder, plan and ledger. All lines follow RULES.md. Two to four lines are usually enough.

Lines do not need several agents. Work through them in turn by default. Start agents only when the user has asked for them or agreed to them, and first say how many, for what and at what cost. [Parallel lines](references/parallel-lines.md) covers the division, the roles, the [briefs](assets/briefs.md) and the safety of shared files.

## 3. Write the card before the number

Complete a card in PLAN.md for each candidate: the pattern in one sentence, the everyday answer it contradicts, the mechanism, the larger whole that it changes, a prediction that the strongest rival does not make, the exact computation, a placebo, the main robustness check and the rule for keeping it. The rule names the smallest size that would matter.

Until the plan is frozen, look only at columns, units, coverage and gaps. Run the decision rule on invented data with an effect, without one, with the opposite sign and with too few observations. Repair a rule that cannot return each verdict.

```sh
python scripts/explore.py freeze WORK/RULES.md WORK/lines/prices/PLAN.md --note "structure only"
```

Put later ideas in an addendum that says which results had been seen. An idea suggested by a result needs a new implication that nobody has looked at yet.

## 4. Compute and record everything

Keep a script and an output file for each candidate. Before believing an output, compare one total with a published figure, print what each filter or merge removes and tabulate every indicator. Enter every computed pattern, including failures and variants, and write each reason after reading the output. The number of attempts shows how easily luck could have produced the survivors.

```sh
python scripts/explore.py add WORK/lines/prices --id C1 --verdict drop --pattern "..." --reason "..."
```

## 5. Try to explain it away

Ask five questions in this order. The [catalogue](references/traps.md) shows how each problem looks and how to check it.

1. **Is it in how the data were made?** Look for the same break in units that the story does not concern. Rebuild the outcome from one source.
2. **Would it be there anyway?** Apply the same rule in ordinary periods, to units that were not chosen or not affected, and after the opposite event.
3. **Is it arithmetic?** Shares, identities, shared terms and changing baskets create relationships without any behaviour.
4. **Who carries it?** Leave out the heaviest unit and the largest event. Compare weighted with unweighted results, and each group with the average.
5. **What else says the same?** Find a prediction on which the rival differs. Search the literature before calling the pattern new.

```sh
python scripts/first_look.py ordinary table.csv --unit firm --time year --value sales --from 2020 --event 2021
python scripts/first_look.py weights table.csv --y price_change --x tariff --weight sales --unit country
```

The scripts raise questions and leave the judgment to you. The [worked example](references/worked-example.md) takes four patterns through all five questions. For trade statistics also read the [known defects](references/trade-data-traps.md).

## 6. Decide by the written rule

| Verdict | Use it when |
|---|---|
| keep | The candidate met its rule, and no artefact explains it. |
| qualify | It holds in a narrower form. Write the corrected sentence. |
| park | It is a by-product or belongs to another question. |
| drop | It failed its rule, or an artefact explains it. |
| untestable | These data cannot show an effect that matters. This is neither support nor refutation. |

Follow the rule when the effect is large and when time is short. A rule changed after the result makes a new candidate on data that have already been used. Promote few candidates.

## 7. Have someone else try to break it

The verifier took no part in the search. They recompute the main numbers from the original data with their own script, audit code and facts, confirm that the reserved data stayed closed, test at least two other explanations, search the literature and judge the candidate against the author's bar. They also check whether a pattern was dropped wrongly. See [verification](references/verification.md). When nobody else is available, repeat the work later with a new script and call it a self-check.

## 8. Rank and report

First ask of every survivor which parts act on each other, what they make together and how that acts back on them. Park a survivor without an answer. Rank the others by what would be different if the pattern holds, by novelty and by robustness. A small step towards settling an open dispute comes before a large topic without one. Between equals, prefer a claim that can be tested on many units and periods that nobody has read. Write each line's results from the [findings](assets/findings.md) and [verification](assets/verification.md) templates. Fill SUMMARY.md in the author's language: what was searched, how many patterns were tried, the short list, what the failures taught, defects in the data and one recommended next step. Label every statement as found by searching, seen in two sources, description only or mechanism untested.

```sh
python scripts/explore.py check WORK
python scripts/explore.py tally WORK
```

## 9. Hand over to a separate test

Leave the exploration folder unchanged. Open a new one with its own frozen plan and [Research Protocol](https://github.com/CPYMSU/research-kingdom/tree/main/skills/research-protocol). Use data that the search did not read, from a source that is defined in the same way throughout. Include cases in which the cause is absent or reversed. Before freezing, confirm that the event and comparison periods really differ, and state the smallest effect that the test can detect. [From a search to a test](references/from-scan-to-test.md) lists what went wrong at this step before.

A supported pattern leaves its mechanism untested. A failed test narrows the claim or ends it. Report both.
