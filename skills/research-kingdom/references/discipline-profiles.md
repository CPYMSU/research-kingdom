# Discipline profiles

## Select the review layers

1. **Universal Research Rubric.** Use the pinned research-quality rubric for the question, originality, methods, evidence, reasoning and integrity. Equivalent claims within a comparison use the same standards. [Universal rubric](rubric.md)
2. **Discipline-Specific Rubric.** Use an approved profile for how the work contributes to the discipline. Use its 0–5 anchors as disciplinary context for the lead’s judgment. Links to universal criteria show shared evidence. Reproduce any historical numeric result on its original scale.
3. **Institution and Venue Profile.** Use current, applicable rules and documented practices for an institution, defense committee, degree or venue. Record formal requirements and demonstrated scholarly preferences separately, with readiness decisions supported by the applicable rules.

Start with the declared discipline and the question the contribution addresses. Record the subfield, contribution type and applicable evidence. Record the jurisdiction and degree level where relevant. For interdisciplinary work, justify the primary scope and identify which claims require other field expertise or profiles. Apply universal method, evidence and integrity requirements throughout. [Discipline and scope record](academic-fields/02_DISCIPLINE_SCOPE.md)

Record the applicable discipline profile by name and status. Use its criteria for source-linked field findings when the profile is approved and frozen. When a named profile is a draft, record its name and status and use the evidence guide below for the universal review. Record that no applicable profile is available when none exists. **The universal review is as strict as any field profile.** It needs a [benchmark](benchmark.md) with the greatest works of the field and its strictest demands on proof. If none fits, agents build one before anybody scores. To generate or revise a profile, dispatch `research_discipline` and a separate council Agent. For a formal comparison, pin the same profile ID, version and SHA-256 for every manuscript version. Reproduce a historical review under its recorded profile status, sources and requirements. [Calibration workflow](discipline-calibration.md)

| Bundled profile | Scope | Status |
|---|---|---|
| [World Economy 5.2.5](profiles/world-economy-5.2.5.md) | Russian World Economy specialty, with an international-trade-focused pilot for MK73 | Draft for council review and owner approval |

## Evidence guide for universal reviews

This table names the least that each kind of work has to show. The proof demanded by the strictest people of the field stands in its [benchmark](benchmark.md), and the [system standard](system-thinking.md) applies to every row.

| Contribution | Evidence and originality checks |
|---|---|
| Mathematical, formal, or theoretical | Pin definitions, quantifiers and assumptions. Trace the key derivation and check whether a counterexample satisfies the conjecture's premises. Compare the theorem, scope or proof technique with the closest result. A valid proof establishes its stated claim under the given assumptions. |
| Experimental or observational science | Check controls, measurement, sampling, protocol changes, uncertainty, and suitability of the experimental unit. Distinguish a new result or measurement from an application of a known protocol. |
| Quantitative social science or econometrics | Separate description, association, prediction and identification. Check outcomes, comparators, stability of the sample, threats to identification and uncertainty. Evaluate whether the claim depends on an untested mechanism. |
| Computing, engineering or design | Identify the artifact, design objective, baseline, operating conditions and failure modes. Trace analytic guarantees to their assumptions, numerical claims to model verification and sensitivity, and physical performance claims to measurements under the stated conditions. Distinguish what a controlled test establishes from what field evidence establishes. Apply evaluation splits, ablations or resource limits where relevant. Identify the trade-off the result changes. |
| Humanities, qualitative or interpretive research | Locate source materials, passages and counter-readings. Check source selection, historical or linguistic context, coding or interpretive rationale, negative cases and reflexivity where relevant. Locate the new reading or argument against existing scholarship. |
| Evidence synthesis or review | Record search scope, selection rules, exclusions and synthesis methods. Test whether the included material supports the claimed transferability or consensus. Identify what the synthesis clarifies beyond the prior review. |

For each key claim, record the evidence type in words. Examples include proof, counterexample, model prediction, measured validation, description, association, identified causal evidence, interpretation, historical source comparison, benchmark and synthesis. Note what would distinguish competing explanations where there are any. Treat negative and null results as findings within their precision and design limits.

Where a technical standard bears on a claim, cite the issuing body, edition, clause and basis of applicability to the artifact, jurisdiction or project. Record what was checked under that edition. Keep the original edition and result attached to the original test and review. For a current compliance claim, use the governing edition and check that the evidence covers its requirements. [Formal academic support](academic-fields/22_FORMAL_SUPPORT.md)
