# Strict six-question manuscript review

[Research opportunity report](question-discovery.md) · After the readiness decision require a separate opportunity report. The six discovery tests never change these six answers.

**Before the six questions, ask whether the work proves a system.** A manuscript that explains or repairs its object, or touches a system on the way, is on HOLD, even when all six answers are favourable. Every reviewer applies the [two decisive tests](system-thinking.md#two-decisive-tests) alone, and one `PHENOMENON` stops the clearance.

Apply [argument review](argument-review.md) alongside D1–D6. Trace unsupported central steps to the affected design, evidence or conclusion. A missing reader record stays open. Examine the scientific content of an abstract without rewarding numerical density.

Apply this screen before reporting that a current manuscript has passed internal review or is ready to submit. Use it when the author asks for the six decisions. An excerpt, an isolated response letter, a score calculation or an unfinished revision remains scoped to that task. Historical replays retain their recorded rules. This gate adds no points and overrides no hold.

## Set the scope before judgments

- Lock the manuscript, render, relevant supplements, sources, [claim maps](claim-support.md), visual inventory and the **complete roster of assigned reviewing agents**. Use one entry per real assignment. Match the roster to the actual dispatch record. Include leads and specialists who judge the paper. Do not silently drop an agent, replace a dissenting vote, or count a coordinator's guess as a reply. A scoped run must be called scoped. Existing independent first readings and separate author decisions still apply.
- Each assigned reviewer examines the same version independently and answers **all six questions**. A specialist's expertise determines what to probe most deeply. It gives no exemption from the other questions. Record the actual run ID. Keep peer votes and prior external ratings out of independent decisions. An editor's or author's preferences cannot raise a grade.
- Keep external review forms intact. A previous verdict is evidence of a concern. It cannot stand in for a new internal review. Apply published journal requirements as additional constraints when relevant.

## Six questions and adversarial checks

| ID | Review question | What could invalidate a favorable answer? |
| --- | --- | --- |
| D1 | Does the introduction provide sufficient background and include all relevant references? | Test the claimed gap against the closest work and material contrary research. Identify the closest specific comparison. Check that cited sources actually support the introduction and locate any consequential omission. |
| D2 | Is the research design appropriate? | Compare the question, construct, population, outcome and comparison. Test the strongest alternative explanation, selection or assumption that could change the answer. For a proof or interpretive work, inspect what its reasoning can establish. |
| D3 | Are the methods adequately described? | Try to reconstruct the material step independently. Locate inputs, exclusions, definitions, transformations, assumptions and inference. Name anything missing that would change the result or prevent reproduction. |
| D4 | Are the results clearly presented? | Trace the decisive result, its units and uncertainty across the primary evidence, narrative and comparisons. Check cutoffs, changed samples, negative findings and sensitivity to reasonable alternatives. |
| D5 | Are the conclusions supported by the results? | Test the strongest claim in the title, abstract, body and implications against its necessary premises. Locate a plausible counterexample, the unresolved step and the strongest warranted conclusion. |
| D6 | Are all figures and tables clear and well-presented? | Inspect each rendered item at reading size, including panels, graphical abstract and in-scope supplements. Check labels, scales, denominators, units, legends, notes, precision, accessibility and agreement with the text. |

For an explanatory claim, check the [mechanism](mechanism.md) in D2, D4 and D5. Locate the step from a finding to its proposed explanation and test whether the conclusion keeps its conditions. Include a delivered mind map in D6 when in scope. Retain the same six decisions and historical replay rules.

## Decision rule

For each cell give a specific locator, finding and consequence, the adverse check actually performed and the smallest repair or feature to preserve. When a test failed or stayed undecided, ask for [the analysis or a narrower claim](paragraph-review.md#no-result-is-left-at-its-verdict), never for a sentence that announces the outcome in the abstract or the conclusion. Distinguish a limited refinement from a defect a reader cannot resolve.

| Grade | Impact | Test |
| --- | --- | --- |
| YES · Yes | clear | A concrete adverse check supports the item as written. |
| CAN · Can be improved | minor | A named local improvement remains. Leaving it unchanged would preserve meaning, reproducibility, evidential support and the substantive judgment. |
| MUST · Must be improved | material | A repair is necessary to protect interpretation, reproducibility, evidential support or the reader's decision. Name the correction and how to verify it. |
| NE · Not evaluated, NA · Not applicable | unknown | Record missing coverage or the reason the question could not be judged. Neither counts as a favorable answer. |

**Every reviewer must give YES or CAN to every question.** A single MUST or unsupported necessary inference places the work on HOLD. Missing reviews, unsupported judgments, unread visuals, NE or NA prevent passage. No averaging, majority rule, grade substitution, second attempts to find favorable reviewers, or conversion from another score. Preserve minority reasons. A list of six positive words without evidence cannot clear the gate. The coordinator checks that the adverse tests and consequences justify the recorded grades. Return inflated, copied or incomplete findings to their owners.

A PASS clears only this gate on these files. Scientific, language, author and delivery requirements remain in force. Author approval is independent of scientific support. A new file, revised principal claim, changed roster or altered evidence requires a new locked check. Recheck all six dimensions with the assigned reviewers and link prior issues to the verified fixes. Keep earlier records unchanged. Never promise acceptance by a journal.

## Local verification

Run the [checker](../scripts/readiness.py) on a private plan. Use `python scripts/readiness.py lock plan.json` before distributing assignments. Save the returned digest with the dispatch record. Run `python scripts/readiness.py check plan.json votes --lock SHA256` on the returned judgments. Nonzero status means no clearance. Do not edit a returned judgment to make it pass.

The plan records `version`, `scope`, `proposition` (approved, candidate or absent), `agents` (all planned IDs), `files` (file IDs mapped to paths relative to the plan and verified SHA-256 values), `arguments` (file IDs of principal claim maps mapped to `supported` or explicitly `conditional`), `visuals` (all item IDs) and `system`, which names the `object` that the work examined and holds its widest `claim` word for word and `where` it stands (file ID, space, locator). Identify the strongest actual claim even if it appears only in a heading. A claim can be conditional only when its maintained assumptions appear in the work. Do not reclassify a missing observation as an assumption.

Each `votes/AGENT_ID.json` contains `agent`, `run`, `lock`, `visuals` (inspected IDs), `judgments` keyed by D1 through D6 and `system`. The last one holds the `verdict` (`SYSTEM`, `HALF` or `PHENOMENON`), the claim `without_object`, a located `reason` and `stands`. This list names what still stands when the object stands alone, out of `question`, `result`, `explanation` and `conclusion`. It has to be empty for `SYSTEM` and `HALF`. Leave `without_object` empty when nothing remains. Plans locked before this standard can still be checked. Each judgment contains `grade`, `impact`, `where` (file ID, space, locator), `finding`, `challenge` and `action`. See [small synthetic records](../scripts/test_readiness.py) for complete field shapes. The checker detects changed inputs, partial coverage, duplicate keys, repeated reports, incomplete support and vetoes. The coordinator still verifies independence, coverage, source truth and grade severity against actual records.
