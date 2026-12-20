# Anticipated Referee Objections · ARO-V1.0

Referees at general economics journals test a manuscript against a short, predictable list. Two applied papers that went through first-round review at an open-access economics journal drew seven reports between them. Their objections fell into the ten checks below; two reviewers working independently on the same paper reached the same three objections. Use the list before submission so the paper answers these questions itself. The examples are synthetic paraphrases of recurring patterns, not quotations.

## When to use

Screen possible objections privately through the [author review](author-review.md). Include a repair only when a located passage and verified evidence justify it. Do not insert denials of hypothetical stronger claims.

- In [target-journal preparation](journal-submission-strategy.md) and its fresh simulated editorial screening: list every check that the locked draft would fail and classify the repair as EXPRESS, RESEARCH, CP_CANDIDATE or FORMAT.
- In a scoped or full review: `research_methods` owns checks 1–5, 7 and 9; `research_evidence` owns checks 6 and 8; `research_originality` owns check 10. Each finding names the claim, the locator and the inference that changes.
- When planning replies to an actual decision letter, map each item to its check here to find related items and overlaps. Answer the items through [reviewer responses](reviewer-responses.md).

A failed check limits a claim; it does not refute the finding. Rewrite the claim at the strength its evidence supports and keep the result.

## Who reads the paper

| Reader | What the report looks like | What it tests |
| --- | --- | --- |
| Favourable generalist | Mostly "Yes" on the form; comments on references, consistency or tone | Presentation; the direction of the conclusions |
| Template reviewer | "Must be improved" across the form; motivation, econometric framework, novelty beyond intuition, policy implications; no numbers | Whether the paper states its gap, its new knowledge and its specific implications in its own words |
| Specialist econometrician | Numbered major and minor comments with line numbers | The applied-econometrics checklist (checks 1–5, 7, 9) |
| Auditing editor | Short items, each carrying a number the editor recomputed from the supplement or data | Checks 6 and 8: whether the main text and abstract report what the supplement shows |

The auditing editor is the decisive reader. Treat every supplementary table, data file and replication script as something the editor will rerun.

## Review form questions that decide the outcome

The standard form asks whether the introduction, research design, methods, results, conclusions and figures meet the standard. In both papers, "Must be improved" fell mainly on three of them: research design, methods, and "Are the conclusions supported by the results?" The last question governs the rest. Most objections in practice ask whether a conclusion claims more than the evidence supports.

## The ten checks

### 1. The measure is the concept it is named after

The variable must measure what its name says. An import value is not an adoption rate. A unit value per tonne is not a price, because quality and product mix also move it. A basket of product codes may be dominated by a component unrelated to the concept.
**Before submission:** name the variable after what it records. Report the share of each component and its plausible magnitude per unit, such as the value per worker. Re-estimate on the cleanest component. State in one sentence what the measure misses.

### 2. Common shocks and confounders are separated

Referees expect a panel to include time fixed effects. A single period dummy does not replace them. Crises, sanctions and global demand contractions that coincide with the shock must be separated from the proposed channel. Exchange rates and dollar GDP are themselves endogenous.
**Before submission:** report two-way fixed effects next to the preferred specification. If the time effects absorb the variable of interest, say so and show the identifying variation that remains. Show each concurrent shock with the result it could otherwise explain.

### 3. Controls are not channels, and selection is not mechanical

Controlling for the variable through which the effect works, such as wages for a demographic effect, leaves a conditional coefficient. That coefficient cannot be compared with a total effect from the literature. Episodes selected on a large price fall make a larger fall in unit values partly mechanical. Reverse causality and processes that move both sides together need their own answer.
**Before submission:** mark each control as pre-determined, a confounder or a channel. Report the estimate with and without the channels. Name the quantity each comparison with the literature uses.

### 4. Inference matches the dependence in the data

Short panels make standard errors that rely on a long time dimension unreliable. Repeated countries and shared shock years make episodes dependent. A second sample that shares the same shock years is not independent confirmation.
**Before submission:** cluster at the level of the dependence, or use a permutation that preserves countries and shock years. Use small-sample corrections when the time dimension is short. Count the effective number of independent units and report it.

### 5. Mechanisms are labelled at the strength of their evidence

An untested channel written as a finding is the most frequent objection. Channels that vary only across units are absorbed by unit fixed effects. Institutional facts behind a channel, such as a pension reform or central transfers, must be current.
**Before submission:** classify each mechanism as tested, supported by one source or a hypothesis, and write it at that strength. Test a channel with a time-varying measure interacted with the main variable, or present it as one possible explanation. Before writing about an institution, check its reforms during the sample period.

### 6. The abstract and main text carry the unfavourable results

The auditing editor compares the abstract and main text with the supplement. Omissions found this way include a count that loses significance without trimming, a coefficient that collapses with equal weights, and a threshold rule that predicts worse than a naive rule. Each was enough on its own to make the editor's decision Major.
**Before submission:** put the weakest robustness version of each headline number beside it in the main text, for example "40 of 70; 37 of 70 untrimmed". List every supplementary table that qualifies a main-text claim. Check that the claim's wording survives it.

### 7. The model beats a naive benchmark

A model that fits one episode well proves little if proportionality or "never" fits as well. Referees compute the benchmark themselves.
**Before submission:** report accuracy against the simplest rival, such as proportionality, persistence, the base rate or a constant share, for each prediction. Present out-of-episode failures as findings with their likely cause.

### 8. Numbers and external facts reproduce

Referees recompute transformations such as exp(β) − 1, implied magnitudes over the observed change, correlations and identical counts across groups. They check outside figures against their source definitions: an installation share is not a substitution rate, and a region excluded as "without infrastructure" may hold a national designation. A single small slip lowers trust in the whole paper.
**Before submission:** recompute every number in the abstract, introduction and conclusion from the replication files. Check each external figure's definition at its primary source. Confirm the stated facts behind every exclusion rule.

### 9. Assumed parameters and the sample have a stated basis

A counterfactual built on an assumed parameter without a source, applied beyond the product it was measured for, invites rejection. So does a specification that changes several things at once. Units excluded because they lack the outcome bias the sample. Classification thresholds that decide which episodes enter need sensitivity tests.
**Before submission:** give each assumed parameter a source, a range and a sensitivity check. Change one thing per specification. Report results with and without each excluded unit, and over a grid of thresholds.

### 10. The contribution is stated against the closest studies and beyond intuition

Referees ask how the paper differs from the two or three closest studies by name. When the result sounds intuitive, they ask what it adds to ordinary reasoning. They also expect policy implications that are specific to the countries studied.
**Before submission:** in the introduction, name the closest studies, what each established and what this paper adds. State the part of the result that ordinary reasoning would not predict. Make each implication specific to an actor, an instrument and a condition.

## Wording that triggers objections

Referees list verbs and intensifiers that claim more certainty than the design gives: prove, verify, confirm, trigger, lock out, compel. They also object to unprecedented, sweeping, granular, highly scientific, sophisticated, innovative and rigorous. They object to several names for one variable or unit. Use one term per concept. Choose verbs by the evidence class: "is associated with" for an association, "is consistent with" for a mechanism, causal verbs only with identification.

## Record

For each check, record PASS, FAIL with the located claim and the smallest repair, or NOT_APPLICABLE with the reason. Report how deeply each item was verified: read in the text, recomputed from the files, or checked at the primary source. A screening that did not recompute numbers leaves check 8 UNKNOWN.
