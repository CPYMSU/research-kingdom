# Economic reasoning and expression · ERES/1

For economics writing, English review, editorial screening and each institute, use one standard and separate decisions. Use this page in the language of the work. Compute the English composite only for audited English prose. Other fields keep their own standards. A historical replay uses its pinned version.

## Read before judging

A reader should recover the economic choice, the alternative forgone, the evidence and what changes in a new case. Seal the unaided first reading before showing anyone the rubric, a suggested theory, the other reviewers' views or the tests. A masked test reader receives only a packet. The coordinator keeps author identity and answers private.

For the wording itself use the [expression base](expression-base.md) before drafting and after the first reading. Its ledger shows which concept a passage describes without naming it, and which term it has not earned.

Use the [reasoning checks](economic-reasoning.md), [progression and compression pass](economic-narrative.md) and [four independent tests](economic-blind-tests.md). Keep the passage unchanged in the record. Write one finding with a stable ID, exact scope, location, quotation, reason, owner and smallest repair. Distinguish an author's claim from a model implication, an observed association and a reader's suggestion.

## Twenty decisions

Rows have four independent questions, worth 2, 4, 6 and 8. Only a supported yes earns its points. A missing function needs the nearest attempt and an explanation of the gap. Missing access or an incomplete review means pending. When a short assignment cannot display a function, give a scoped diagnosis with pending items. Do not extrapolate to the paper.

| Group | 2 | 4 | 6 | 8 |
| --- | --- | --- | --- | --- |
| Concept | EW01 Terms refer to the correct objects and units. | EW02 A fact becomes a question about scarcity, choice, allocation or distribution. | EW03 One distinction explains two apparently different observations. | EW04 The central relation organizes the question, design, result and conclusion. |
| Reasoning | EW05 Identify who chooses what, including institutions. | EW06 Show how a constraint changes the relative payoff of feasible actions. | EW07 Explain what actors can know, expect and infer from each other, or why full information suffices. | EW08 Trace individual choices to an aggregate outcome and its effect on later options. |
| Depth | EW09 The answer matters for an economic decision. | EW10 State a plausible contrary expectation and why the evidence challenges it. | EW11 Specify the comparison and when the result weakens, reverses or ceases to apply. | EW12 Derive a portable judgment within the evidence and state its limiting condition. |
| Density | EW13 Each qualification changes an inference, each restatement has a purpose. | EW14 Every paragraph in scope has a distinct job. | EW15 A reader can identify the fact, inference, check or decision advanced by each material sentence. | EW16 A shorter account preserves the mechanism, units, uncertainty and scope, or further shortening loses one of them. |
| Progression | EW17 Consecutive steps share an explicit economic object. | EW18 An unresolved alternative motivates the next inquiry. | EW19 Later evidence changes the interpretation of an earlier finding and the text says how. | EW20 The conclusion returns to the opening decision with a usable rule that no isolated result supplies. |

No credit for counts of technical words, formulas, numbers, causal verbs or novelty adjectives. For EW16 retain a trial cut and its loss. For EW18–20 record both locations and the inference between them in the reason. Give negative findings on these items only for distinct missing functions. Each yes must be recoverable from the cited text. A validator checks records, a reviewer checks meaning.

## English score

Keep ELQA-V1.0 and its readiness intact. Run the following in the Skill directory with a verified ELQA inventory. Use private paths.

```sh
python scripts/english_quality_audit.py REVIEW --manuscript PAPER --economic-card REVIEW/eres.json
python scripts/english_quality_audit.py REVIEW --manuscript PAPER --economics REVIEW/eres.json
```

Fill reviewer and the 20 items with included sentence unit ID, exact quote, met (true, false, or null pending), reason and a unique finding ID for each no. A nearby sentence can anchor a missing bridge. For EW16 give trial_cut as an exact span in the unit and loss as its effect. For EW18–20 anchor the later step in unit and the earlier one in prior_unit and prior_quote. State the difference in change. Use pending when no pair is visible in scope. Never fill pending with invented evidence. Regenerate after any source, inventory or scope change. Check the four test records below the items.

Report raw ELQA, ERES (sum of five 0–20 groups), and Economic English separately. With C, R, T, D, P in row order and ELQA categories on 0–100, Economic English equals

`0.15 GR + 0.15 RD + 0.10 MS + 0.10 VO + 0.75 C + 0.375 (R + T) + 0.50 D + 0.50 P`.

Reasoning and depth split the 15 points for economic reasoning equally. The new weights are provisional. Show all five groups, scope and blind status. No language clearance or academic points follow from this diagnostic. A pending item or incomplete ELQA yields NE for the composite. A poor result on an optional blind test prompts a passage review and carries zero automatic penalty.

## One finding, one owner

Use one ledger across handoffs. A spelling or register defect belongs to ELQA, a missing conceptual distinction to ERES, an invalid estimate to Science. A correct, clearly explained null finding can earn full expression credit. A fluent claim with no identification can fail Science. Cite the same finding elsewhere as context with no new charge. A wrong term already charged as VO03 cannot alone fail EW01. Judge the remaining conceptual work independently. A single missing link cannot by itself trigger three progression failures. Identify the first missing step, assess later steps on distinct evidence and mark unknowable items pending. Normalize shared finding IDs before counting. Check semantic duplicates by hand, including differently worded ones. Never sum ELQA, ERES, AQS or CRS into one score.

## Desk and institutes

For new economics work use `taste_desk.py card --economics` with the normal source, form and output. Each editor independently fills economics with subject, puzzle, concept, mechanism, discovery and implication. Each value needs location, quote, answer and reason. Name missing links explicitly. Optional expression_tags are REPORT, JARGON, PARALLEL, MECHANISM, DILUTION, NO_SYNTHESIS and OVERCLAIM. Explain each in the relevant reason and give a specific remedy. A tag requests revision. Only existing grounds, evidence and the two-editor rule can reject. Preserve the eight questions, seven audits and thesis COLLECTION test.

The economics benchmark requires the economics desk in new CLI plans. With a custom economics benchmark select the economics desk explicitly. After the independent first reading each scored lead judgment includes economic_expression. Fields below each take the same four keys as a desk answer. Use the existing institute tests to decide credit once.

| Lead | Fields | Decision |
| --- | --- | --- |
| Science | definition, measure, identification, boundary | Match economic concept to model, unit and estimator. Show which rival survives. Route to Claim, Measure and Contrast. |
| Taste | prior, hinge, reinterpretation, judgment | Locate the step that changes a plausible prior and what the reader can now decide. Route to Question, Idea, Explanation and Consequence. Keep the system gate. |
| Advancement | precedent, increment, transfer, limit | Compare the nearest earlier result with a new testable distinction or use. Route to Increment, Reach and Use. |

Keep all sealed first answers and the earned-score/4, AQS and CRS rules. Neither a missing linguistic improvement nor a reader-supplied theory changes a scientific result. After sealing, the chair returns one prioritized repair list and the strongest supported conclusion.
