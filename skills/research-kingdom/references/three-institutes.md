# Three Institutes Charter · Scholarly Judgment

The author decides the work's direction, confirms the exact core proposition and authorizes any manuscript changes. Three independent AI leads assess the same locked research. The institutes share their judgments only after each has recorded its interpretation and score.

| Institute | Lead | Question |
| --- | --- | --- |
| Institute of Scientific Assessment · 學術評估院 | Prof. Dr. Edmund Lu · `research_council` | What does the research establish, and how credible and consequential is its evidence, reasoning and contribution? |
| Institute of Economic Thought & Scholarly Taste · 學術品味院 | Prof. Dr. Alexander Gu · `research_creative_chair` | How deep is the understanding of the problem, actors or mechanisms, and can the intended reader recover it from the work? |
| Institute of Research Advancement · 科研成果院 | Prof. Dr. Benjamin Meng · `research_quality_lead` | What knowledge does the work add, and which existing explanation or real decision can change as a result? |

The [personnel registry](personnel-registry.json) identifies the fictional AI roles. Attribute findings to the actual runs. Keep `staff:T01` (the Chair's identifier) and `taste:T01` (a binary judgment) distinct.

## Reconstruct the contribution from the evidence

An author can open with a general claim and develop it through a mechanism and concrete evidence. Reviewers travel from evidence and cases to the applicable mechanism, further inference and overall value. Recover both the actual argument a reader encounters and the stronger argument the evidence may support. Save a changed or deeper proposition as a separate interpretation or candidate; the author's exact approved record is the authority for manuscript revision.

1. **Lock the work.** Record the exact manuscript, approved standalone proposition and approval, scope and permitted evidence. Register the [comparison basis](score-comparability.md), including the field and question, research design, level of claim and indispensable evidence. All institutes use the same locked packet after the first read. Keep the approved proposition, companion evidence and examples out of the leads' manuscript-only first reads.
2. **Collect independent readings.** In each institute start the lead in a fresh manuscript-only context and retain the original first reply before any further handoff. Give specialists the material they need for their own remit. Each specialist writes an independent account of what the work establishes, precise source locators, meaningful limits, plausible alternatives, and the judgment an intended reader can now make. Specialists submit interpretations without scores. Preserve uncertainty and real disagreement. The [scientific review](agent-reviews.md), [taste committee](creative-committee.md) and [output quality review](result-quality-review.md) provide the existing role dispatch and records.
3. **Compare and judge.** Return to the same lead with the exact proposition, comparison basis, authorized evidence and that institute's independently retained specialist interpretations. Each lead compares the closest primary work and a field-leading original study. A final score requires a closest work that materially matches the field, design, claim and evidence obligations. A partially matched exemplary study may illuminate a specific part of the work. Explain the added knowledge, the largest gap and its effect on the judgment. Assign a separate score to a peer paper only in a separately requested [peer assessment](score-comparability.md#optional-separate-peer-assessment).
4. **Seal the reports.** Each lead owns one holistic integer from 0 to 100, or NE where coverage or evidence is insufficient. Use a scoped provisional score only when the evidence supports a judgment for that narrower scope. Record actual access and running identity, comparison evidence, scope and any material scientific finding. Keep each report, first read and score sealed before disclosing another institute's judgment.
5. **Exchange and report.** Verify all seals, preserve each lead's original judgment and show the comparison basis beside the scores. Report the equal-weight mean when all three are final. A pending, NE or provisional judgment leaves the average unavailable. When a material scientific check fails or remains unresolved and the numbers are otherwise complete, display their average as a diagnostic and withhold the grade. Compare numbers only across materially matched review bases. Manuscript or governance decisions retain their separate authorization.

In economics, the 20-case [Nobel-related core proposition library](core-proposition-library.md) may help locate a strong primary study. Choose by research problem, mechanism and type of evidence. Read and cite the original work that bears on the comparison. An award gives its author no automatic score. In another discipline, choose a directly relevant benchmark from that field. One study may serve both purposes if the lead explains why. Report incomparable dimensions explicitly. Trace the comparison to what the published work establishes, how it establishes it and what changes in the reviewed study. Comparison considerations provide questions for reasoning; they have no numerical weights.

## Holistic score anchors

Explain the score against the strongest supported conclusion, the primary comparisons and the largest material gap. Distinguish what a reader can recover from the submitted text, what the evidence supports through independent synthesis and what a future test or revision could establish. Give existing results credit within their scope. A/N/V/L/Q/W/T findings, the core proposition and scientific status/verification depth supply the questions and evidence for judgment. The anchors apply within the recorded research design and claim scope. For example, three assessed scores of 88, 94 and 83 yield 88.33/100 and grade 3 within that basis when science is clear.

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

For a current `research-kingdom/three-institute-review/3` plan, supply `--comparison-basis` with a JSON object. The verifier locks these fields into the shared plan:

```json
{
  "field": "Numerical heat transfer · steady conduction",
  "design": "Numerical method verified against analytical solutions",
  "claim_scope": "Solver accuracy for the declared equations and boundary conditions",
  "required_evidence": [
    {
      "id": "E1",
      "claim": "The solver reaches the stated accuracy within the benchmark domain",
      "requirement": "Applicable analytical benchmark, error definition and reported convergence"
    }
  ]
}
```

Each lead judgment retains its existing `research-kingdom/institute-lead-judgment/1` format with `lead_run_id`, `source_sha256`, `report_sha256`, `first_read_scope: "MANUSCRIPT_ONLY"`, a `first_read` file descriptor and an integer `score` or null for NE. In `comparators`, use `kind` of `closest`, `benchmark` or `both`, and include `reference`, `locator`, `finding` and `comparison`. A `both` record explains its `justification`. In /3 each comparator also records `fit` as `MATCHED` or `PARTIAL`, with `fit_reason`. Each assessed lead needs a matched closest or both record.

The academic lead supplies `scientific_check` with `status` (PASS, HOLD or FAIL), `location` and `reason`. In /3 that lead also records `evidence_checks`, one object of `id`, `status`, `location` and `reason` for every required ID in the shared plan. Use `SUPPORTED`, `MISSING`, `UNVERIFIED` or `CONTRADICTED` as described in the [evidence status rules](score-comparability.md#diagnose-each-required-check). The /3 exchange carries the comparison basis and the comparison limit `MATCHED_RESEARCH_DESIGN_ONLY`. Previously sealed /1 and /2 records follow their own procedures and score interpretation.

```sh
python /path/to/scripts/institute_review.py plan --source manuscript.md --version v3 --scope "Full manuscript" --confirmed-cp CORE_PROPOSITION.v002.md --cp-approval "Author approved v002 in recorded decision" --comparison-basis basis.json --evidence findings.md --out joint.json
python /path/to/scripts/institute_review.py seal joint.json academic --workflow assessment-plan.json --report academic-report.md --judgment academic-judgment.json --score 88 --basis "Results section 2 and the cited boundary benchmark explain the scientific judgment" --coverage "Full manuscript and registered evidence" --isolated --out academic.seal.json
python /path/to/scripts/institute_review.py seal joint.json taste --workflow committee-plan.json --report chair-report.md --judgment chair-judgment.json --score 94 --basis "Argument and mechanism supported by the evidence and compared with field-leading work" --coverage "Full manuscript and registered evidence" --isolated --out taste.seal.json
python /path/to/scripts/institute_review.py seal joint.json output --workflow quality-plan.json --report advancement-report.md --judgment advancement-judgment.json --score 83 --basis "Matched comparison supports the stated gain in knowledge" --coverage "Full manuscript and registered evidence" --isolated --out output.seal.json
python /path/to/scripts/institute_review.py check joint.json --seal academic.seal.json --seal taste.seal.json --seal output.seal.json
python /path/to/scripts/institute_review.py prepare-exchange joint.json --seal academic.seal.json --seal taste.seal.json --seal output.seal.json --out exchange.json
```

For insufficient evidence use `--ne` in place of `--score`, with the judgment's score set to null. For a grounded narrower result use `--provisional` and state exactly what was reviewed. Report pending work when an independent assignment has not completed. Use the [exchange template](../assets/evaluation/institute-review.md) for the joint report.
