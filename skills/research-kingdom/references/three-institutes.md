# Three Institutes Charter · Scholarly Judgment

The author decides the work's direction, confirms the exact core proposition and authorizes any manuscript changes. Three independent AI leads assess the same locked research. The institutes share their judgments only after each has recorded its interpretation and score.

| Institute | Lead | Question |
| --- | --- | --- |
| Institute of Scientific Assessment · 學術評估院 | Edmund Lu · `research_council` | What does the research establish, and how credible and consequential is its evidence, reasoning and contribution? |
| Institute of Economic Thought & Scholarly Taste · 學術品味院 | Alexander Gu · `research_creative_chair` | How deep is the understanding of the problem, actors or mechanisms, and can the intended reader recover it from the work? |
| Institute of Research Advancement · 科研成果院 | Benjamin Meng · `research_quality_lead` | What knowledge does the work add, and which existing explanation or real decision can change as a result? |

The [personnel registry](personnel-registry.json) identifies the fictional AI roles. Attribute findings to the actual runs. Keep `staff:T01` (the Chair's identifier) and `taste:T01` (a binary judgment) distinct.

## Reconstruct the contribution from the evidence

An author can open with a general claim and develop it through a mechanism and concrete evidence. Reviewers travel from evidence and cases to the applicable mechanism, further inference and overall value. Recover both the actual argument a reader encounters and the stronger argument the evidence may support. Save a changed or deeper proposition as a separate interpretation or candidate; the author's exact approved record is the authority for manuscript revision.

1. **Lock the work.** Record the exact manuscript version, approved standalone proposition and approval, field, scope and permitted evidence. All institutes use the same shared packet. Keep the approved proposition and companion evidence out of the leads' manuscript-only first reads.
2. **Collect independent readings.** In each institute start the lead in a fresh manuscript-only context and retain the original first reply before any further handoff. Give specialists the material they need for their own remit. Each specialist writes an independent account of what the work establishes, precise source locators, meaningful limits, plausible alternatives, and the judgment an intended reader can now make. Specialists submit interpretations without scores. Preserve uncertainty and real disagreement. The [scientific review](agent-reviews.md), [taste committee](creative-committee.md) and [output quality review](result-quality-review.md) provide the existing role dispatch and records.
3. **Compare and judge.** Return to the same lead with the exact proposition, authorized evidence and that institute's independently retained specialist interpretations. Weigh consequential differences against the sources. Each lead compares the closest prior work and a field-leading original study capable of illuminating the research's depth, evidence and authority to generalize. The lead explains what the work adds, which gap most changes its value, and why the final assessment follows. Attribute the judgment to the lead.
4. **Seal the reports.** Each lead owns one holistic integer from 0 to 100, or NE where coverage or evidence is insufficient. Use a scoped provisional score only when the evidence supports a judgment for that narrower scope. Record actual access and running identity, comparison evidence, scope and any material scientific finding. Keep each report, first read and score sealed before disclosing another institute's judgment.
5. **Exchange and report.** Verify all seals, preserve each lead's original score and report, and show the claims and evidence behind agreement or dissent. Report all assessed scores and their arithmetic mean with equal weights when all three scores are final within the common scope. Leave the average unavailable for a pending, NE or provisional judgment. When a material scientific check fails or remains unresolved, display the average as a diagnostic and withhold the formal grade. A score or disagreement changes no manuscript or governance decision. Writing requires a separate author-authorized task.

In economics, the 20-case [Nobel-related core proposition library](core-proposition-library.md) may help locate a strong primary study. Choose by research problem, mechanism and type of evidence. Read and cite the original work that bears on the comparison. An award gives its author no automatic score. In another discipline, choose a directly relevant benchmark from that field. One study may serve both purposes if the lead explains why. Report incomparable dimensions explicitly. Trace the comparison to what the published work establishes, how it establishes it and what changes in the reviewed study. Comparison considerations provide questions for reasoning; they have no numerical weights.

## Holistic score anchors

Explain the score against the strongest supported conclusion, the primary comparisons and the largest material gap. Distinguish what a reader can recover from the submitted text, what the evidence supports through independent synthesis and what a future test or revision could establish. Give existing results credit within their scope. A/N/V/L/Q/W/T findings, the core proposition and scientific status/verification depth supply the questions and evidence for judgment. The equal-weight average appears alongside all three original scores. For example, 88, 94 and 83 produce 88.33/100 and grade 3 when science is clear.

| Score | Meaning within the institute's remit |
| --- | --- |
| 95–100 | Exceptional substance with decisive support. |
| 90–94 | Excellent contribution or understanding, clearly supported. |
| 85–89 | Strong central value with a material limitation. |
| 80–84 | Clear value, with an important explanation or supporting step still incomplete. |
| 70–79 | A worthwhile contribution with several important parts still developing. |
| 60–69 | Limited contribution or expression, with substantial gaps. |
| 50–59 | Modest demonstrated value or a serious defect. |
| 0–49 | The central value remained unestablished in the scope examined. |
| NE | Insufficient basis to assign a score. |

The [internal nine-grade convention](rubric.md#scores-and-verification) describes the scientific judgment's grade when the record supports one. Existing appointment, novelty-minimum and submission rules retain their independent records. Preserve original weighted scores and the protocol used for a pinned historical replay. Current overall averages and historical weighted grades are different measures.

## Record and verify a run

Run in an authorized private work directory. Use the same manuscript and approved proposition in all workflow records. For the academic workflow, create the plan with `agent_review.py plan article --interpretation-only` (or the applicable full-work profile). For the Advancement workflow register the approved proposition as an authorized supporting source. The tools verify recorded provenance; the coordinator is responsible for actual independent access and handoff boundaries.

Each lead judgment JSON uses `protocol: "research-kingdom/institute-lead-judgment/1"`, `lead_run_id`, the locked `source_sha256`, `report_sha256`, `first_read_scope: "MANUSCRIPT_ONLY"`, a `first_read` path and SHA-256 descriptor, and `score` as the lead's integer or null for NE. For a numeric grade supply `comparators` with `kind` as `closest` or `benchmark`, plus `reference`, `locator`, `finding` and `comparison`. A `both` record also explains its `justification`. The academic lead supplies `scientific_check` with `status` (PASS, HOLD or FAIL), `location` and `reason` grounded in the scientific review. Other leads record a material scientific issue there as applicable. File descriptors and citations need to identify the original evidence. Follow the lead's actual run and scope when marking isolation, completion or provisional status.

```sh
python /path/to/scripts/institute_review.py plan --source manuscript.md --version v3 --scope "Full manuscript" --confirmed-cp CORE_PROPOSITION.v002.md --cp-approval "Author approved v002 in recorded decision" --evidence findings.md --out joint.json
python /path/to/scripts/institute_review.py seal joint.json academic --workflow assessment-plan.json --report academic-report.md --judgment academic-judgment.json --score 88 --basis "Results section 2 and the cited boundary benchmark explain the scientific judgment" --coverage "Full manuscript and registered evidence" --isolated --out academic.seal.json
python /path/to/scripts/institute_review.py seal joint.json taste --workflow committee-plan.json --report chair-report.md --judgment chair-judgment.json --score 94 --basis "Argument and mechanism supported by the evidence and compared with field-leading work" --coverage "Full manuscript and registered evidence" --isolated --out taste.seal.json
python /path/to/scripts/institute_review.py seal joint.json output --workflow quality-plan.json --report advancement-report.md --judgment advancement-judgment.json --score 83 --basis "Matched comparison supports the stated gain in knowledge" --coverage "Full manuscript and registered evidence" --isolated --out output.seal.json
python /path/to/scripts/institute_review.py check joint.json --seal academic.seal.json --seal taste.seal.json --seal output.seal.json
python /path/to/scripts/institute_review.py prepare-exchange joint.json --seal academic.seal.json --seal taste.seal.json --seal output.seal.json --out exchange.json
```

For insufficient evidence use `--ne` in place of `--score`, with the judgment's score set to null. For a grounded narrower result use `--provisional` and state exactly what was reviewed. Report pending work when an independent assignment has not completed. Use the [exchange template](../assets/evaluation/institute-review.md) for the joint report.
