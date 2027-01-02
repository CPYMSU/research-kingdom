# W-V1.0 narrative and claim preservation

Use W in current V2.5 as an optional qualitative check on evidence fidelity in both directions. Locate claims that exceed the evidence and supported ideas or conditions lost from the text. Report the practical consequence and the inspected scope. The structured gates below belong to draft-era V2.5. Use its historical output for a pinned review and select individual methods when they help current diagnosis. [Current authority](review-rules.md) · [Current diagnostic records](records.md#current-language-diagnostics)

For current manuscript prose, use the [composition and verification workflow](manuscript-composition.md) to preserve the meaning of claims in the existing committee process.

## Audit, write, and verify

1. **Auditor.** Read the manuscript and available evidence. Build the Claims & Boundaries Ledger before revisions. A defensible claim has an evidence upper bound and a minimum informative expression. For a descriptive result, the minimum includes its main comparison and meaning. For a theoretical result, it includes the assumptions and the explanatory consequence. Link each decision to the source, scope, method, and uncertainty.
2. **Writer.** With authorization, take the locked ledger and core proposition as the brief. Give the reader the claim, its reasoning, and its practical meaning with the necessary limits. Preserve the old and revised locations, reasons, and wording. Return proposed evidence changes to the Auditor. For review-only work, retain the draft and supply located findings and revisions for the author.
3. **Gatekeeper.** Independently review the final manuscript against the ledger and revision map. Ask what the draft asserts beyond the evidence and what supported information a reader can no longer recover. Review the blind reader's original answers after the test. Use the manuscript revision actually evaluated. Lock separate deliverables and disclose any stages sharing an agent when separate roles are unavailable.

## Record the ledger and decisions

Save `claims_boundaries_ledger.csv` before rewriting and lock it by version and SHA-256. The ledger connects the source evidence, minimum informative claim, maximum permissible inference, qualifiers, and expected manuscript functions. Make necessary content REQUIRED with a short justification. Use OPTIONAL for additional examples or exploratory material beyond the necessary argument. Record evidence type T/D/A/I/U, verification as VERIFIED/PARTIAL/UNKNOWN/REFUTED, and R0–R3 depth. Use `|` for multiple IDs or locations. A required row with unknown verification or evidence type U stays pending. [Language review templates](../assets/language-review/)

Save the acceptance findings in `narrative_gates.csv`. Review W01 core visibility, W02 introduction synthesis, W03 evidence-to-mechanism-to-implication, W04 scope and limitations, W05 expression and method motivation, and W06 claim preservation. Create a W06 row for each required ledger ID and mandatory location. If a claim needs both the abstract and the discussion, document each separately. Record the actual sentence IDs, lower- and upper-bound verdicts, reviewer, date, and evidence-based reason. For a confirmed omission, use the scope inspected and expected location with the issue ID. Retain the ledger row even when the manuscript sentence is absent.

Use linked rows for W01–W05 where a gate covers multiple important units. Check the first and last substantive abstract sentences, the introduction synthesis and any intervening mechanism bridges, and each core discussion unit. Record equivalent functions for a different venue structure before review. For a W03 pass, place the supporting result, mechanism and implication IDs in `evidence_sentence_ids`, `mechanism_sentence_ids`, and `implication_sentence_ids`. Include them in `actual_sentence_ids` as well. Explain the mechanism's evidence status and any gap. If an automated short-sentence warning fires, read the passage and verify its effect on the argument.

Give each substantive defect a single issue ID. Record its direction, linked gates, expected location, and ledger ID in `issues.csv`. Record approved rewrites or moves against their original and new IDs. If evidence changes the proposition, keep the original finding and document why the replacement is warranted. Apply the same severity to equally consequential overstatement and understatement and record the impact once in the applicable scoring criterion. [Severity rules](language.md#revise-and-verify-defects)

## Verify the text gate

In `review.json`, set `manuscript_path` to the locked draft and record its SHA-256. Set `narrative.version` to W-V1.0 and `manuscript_sha256` to the same hash. Record `ledger_version`, `ledger_sha256`, `ledger_manuscript_sha256`, the locked total `ledger_rows`, `auditor_run`, `auditor_date`, and `gatekeeper_run`. Record `gatekeeper_independent` as PASS only with observed evidence. In `REVIEW_ONLY` mode, the ledger and review refer to the same manuscript. In `REVISION` mode, link the approved earlier ledger or current ledger using `ledger_approved_sha256` and retain `writer_run` and `revisions_sha256`.

```sh
python scripts/audit.py language REVIEW_DIR --output language-result.json
```

Inspect the W verdict, all six gate results, required-location coverage, evidence gaps, confirmed defects, and the joint L/Q/W decision. A structurally complete record documents the underlying semantic checks. Open the cited passages and check the substantive judgments before accepting them.

## Worked example

In a fictional trade study, the number of exported product lines rises from 36 to 40. An exploratory measure falls from 12 to 8 equivalent independently adjusting lines. The two changes occur in the same observed period.

- **Upper bound.** The contrast supports a claim about co-movement in adjustment states. It leaves future monetary losses, actual resilience, and the identity of any causal channel unresolved.
- **Minimum informative claim.** More product lines coexisted with less independent adjustment. Keep the contrast, what the measure represents, and its exploratory status.
- **Conditional explanation.** Product lines that share payment, logistics, or demand conditions may contract together when those conditions deteriorate.
- **Practical meaning.** An analyst can monitor co-movement alongside values and counts, then test for common exposure before interpreting broader product coverage as resilience.

An overclaim asserts a demonstrated decline in resilience. An underclaim mentions that the index changed and drops the contrast or economic implication. A faithful rewrite brings the observed contrast, exploratory qualification, conditional mechanism, and use for the analyst into a single connected argument.

## Progression and information density

Use [ERES](economic-expression.md) on the abstract, argument, chapter joins and conclusion. The order below describes functions. A short abstract can combine them. Never require five paragraphs.

### A change in judgment

Start from an observation under two plausible readings. Locate the comparison that separates them. Explain the incentive or constraint behind the difference and how the result changes the next question. End by applying the new condition to the opening observation. Keep figures only when they decide between interpretations or the venue requires them.

Example progression for an illustrative model

> Purchases recovered after a supplier left. The same volume can be restored by spreading orders or concentrating them with one seller. If emergency deliveries are proportional to ordinary sales, the second allocation leaves less capacity outside the largest seller. A buyer judging recovery therefore needs the distribution of orders as well as their sum.

For every major join write “earlier result → remaining rival → next evidence → revised reading”. Quote both passages. Swapping two independent robustness checks is harmless. If a conclusion still follows after deleting a central chapter, identify the missing dependency or move the supporting material. Avoid transitions that merely announce another question. A closing aphorism earns nothing unless it changes a decision under stated conditions.

### Cut and recover

Classify each sentence by its contribution to evidence, concepts, inference, comparison, scope or action. Mark repetitions, empty transitions and lists of disconnected estimates. Trial-delete the suspect span and ask what a careful reader can no longer infer. Preserve denominators, direction, counterfactuals, attribution, time horizon and uncertainty. Restore a premise if deletion lets an association read as a cause. Keep a useful definition even if it reduces apparent novelty per word.

Record location, exact span, trial edit, information lost, verdict and smallest repair. Compare the revised ending with the opening again. A word saving is descriptive. There is no compression target. A paragraph that cannot be shortened safely may be the densest one.
