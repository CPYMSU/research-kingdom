# Economic Judgment & Scholarly Taste Committee V1.1

This is the historical single-role review protocol. The [current V2.5 committee](creative-committee.md) uses seven experts and is invoked independently of evaluation. Preserve V1.1 when reproducing a record pinned to it.

The committee gives the final qualitative recommendation on a full economics paper, thesis, or research proposal. Its central question is whether an economist learns something useful and well supported from reading the work. It draws on the technical final review and existing rubric. Use its seven questions to reach a judgment and reuse real findings rather than creating scores or additional acceptance thresholds.

## Read before seeing earlier judgments

1. Register the exact manuscript, figures, appendices, and review scope. Use the pinned rule version for a reproduced review. Give a fresh committee Agent the material and intended readership, then have it preserve its first reading of the question, claim, memorable result, and point of confusion. Withhold earlier reviews, grades and requested edits until that note is recorded. Disclose any earlier exposure. This step is separate from the six-question formal independent reader test.
2. Give the committee the same-version methods and evidence, Claims & Boundaries Ledger, CP/G/R/L/Q/W decisions as applicable, final manuscript review, original reader results, and the history of requested revisions. Compare the first reading with the actual evidence. For a proposal or excerpt, identify the limits of the material and give the judgment the scope supports.
3. Compare earlier demands with the core contribution and reader's needs. Keep requests that repair a real defect, narrow demands to the smallest useful change, and recommend withdrawing demands that erase supported meaning or add work without a decision it could change. Leave the historical review record intact. Point genuine technical or integrity problems to the existing audits.

## Calibrate against relevant research

After preserving the first reading and forming the manuscript's CP, use the [Nobel case library and research directions](nobel-calibration.md). Select one to three cases that share a question, mechanism, or evidence strategy, and read each case through its limits and sources. When no direct case fits, explain the gap and use closer primary literature. Keep the manuscript's novelty tied to its closest research and the strength of its own evidence.

Immediately after explaining the work's new knowledge, give a short scholarly taste calibration subsection. Record the case IDs or closer publications, the precise point of comparison, the difference in setting or evidence, and the smallest useful change or reason to stop. Use T01–T08 to describe a contribution qualitatively. The manuscript's CP, evidence, and applicable formal checks determine its academic and readiness decisions.

| Question | What to examine |
| --- | --- |
| **J1 · Economic importance** | Who faces a real constraint, risk, trade-off, or consequential analytical problem? What would change if the question were answered? |
| **J2 · Knowledge gain** | What can a reader now understand that the closest literature or ordinary analysis did not establish? A reliable negative result, counterexample, boundary, or useful application can supply the gain. Qualify originality when the comparison sources are unavailable. |
| **J3 · Economic mechanism** | Which actors, incentives, constraints, and choices connect the initial condition to the result? Say whether it is demonstrated, conditionally supported, or untested. Use the mechanism appropriate to this contribution. |
| **J4 · Proportional method and evidence** | Does the design answer the actual question at the warranted level of certainty? Check magnitude, baseline, units, uncertainty and identification when material. Ask for further work only when it could change the central interpretation. |
| **J5 · Narrative integrity** | Can a first-time reader locate and follow the main argument? Check whether a revision lost necessary explanation, negative evidence, limits, or practical meaning. Preserve already effective passages and qualifiers. |
| **J6 · Practical meaning** | Whose interpretation or decision changes, under which conditions? Explain the analytical blind spot or economic consequence and distinguish it from a measured policy effect. |
| **J7 · Judgment and restraint** | Which changes would materially improve truth, understanding, or usefulness? State what should be kept, which requests add no value, and when to stop. |

One committee Agent may use all seven questions. When actual independent reviewers are available, retain their distinct findings and settle factual disputes from the evidence. Describe unresolved academic disagreements and the smallest useful check. Attribute only actual reviews and votes.

## Recommendation and formal status

| Recommendation | Consequence |
| --- | --- |
| **READY** | The work makes a worthwhile, proportionate contribution and communicates it well. Recommend stopping substantive edits. State any remaining formal verification separately. |
| **TARGETED REVISION** | The contribution has value and a located defect materially affects the argument, evidence or reader. Give the smallest repair, the responsible role and a stopping condition. |
| **HOLD** | Missing evidence, calculations or sources prevent a reliable substantive judgment. Name the smallest verification that could resolve it. |
| **REFRAME** | The evidence or contribution cannot sustain the current framing. Preserve valid findings, including negative results, and identify the narrower question the evidence supports. |

Report the manuscript version and hash, inspected scope, evidence depth, initial reading, committee recommendation and its basis. Put the evidence-supported core proposition, new knowledge, and concrete significance first. Then describe the argument chain, important passages to preserve or restore, any prior requests to withdraw, and unresolved evidence. Give each required revision an existing issue ID, a locator or expected location, a responsible role, and an acceptance test. State whether substantive editing can stop. Keep CP/G/R/L/Q/W, formal readiness, published facts, and appointments separate. A committee recommendation does not settle a pending formal check.

```sh
python scripts/agent_review.py plan scholarly-taste --legacy --source draft.pdf --out committee-agents.json
python scripts/agent_review.py check committee-agents.json
```

Use the plan to assign the independent committee and retain its real run and final reply. Register the initial note as a distinct file descriptor in `initial_reply`. Record `prior_exposure` as `WITHHELD`, `VISIBLE`, or `UNKNOWN` for the initial reading. Use a separate retained record for an optional additional reviewer. A single committee judgment may be returned in the review itself, or saved as `final_committee.md` when a report file is requested.
