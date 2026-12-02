# Economic narrative and readiness

Use this workflow when reviewing or revising an economics manuscript. Apply the three-stage handoff and the two directions of review whenever the assignment covers the full narrative. The strict MK economics layout adds five named checks to the [final manuscript review](final-review.md). For other manuscripts, use the corresponding parts of the work and the declared venue structure to assess core claim, significance, comprehension, and expression.

## Three independent stages

1. **Methods and evidence audit.** Have the methods and evidence Agents verify formulas, sample scope and units, numerical consistency, comparisons, uncertainty, and inference limits. Retain a Claims & Boundaries Ledger tied to the manuscript and checked artifacts. Give each material claim a stable ID, locator, exact supported result or comparison, evidence type, applicable scope, and a status of verified, conditional, or unsupported. Mark pending verification explicitly within the evidence and boundary notes. Explain the assumptions behind conditional claims and flag limits that change the interpretation at the point of use. Record the maximum defensible claim and the economic interpretation that the evidence can support. Keep edits to English prose for the writing stage.
2. **Economic narrative.** When the user authorizes revisions, give the audited ledger to a separate Writer Agent. It should state the strongest supportable claim directly, explain why the actors or variables respond as they do, connect the argument across paragraphs, and say what an analyst or decision-maker would interpret differently. Use a clear name for each index and introduce its economic purpose before the formal definition. Cite claim IDs in revision notes. Escalate unresolved assumptions, unsupported numbers, or proposed new analyses to the audit stage. For a review-only assignment, preserve the source and return the required changes for an authorized writer.
3. **Independent acceptance.** The council checks the locked manuscript alongside the ledger, L/Q findings, and the blind reader's original responses. Review the manuscript even when the ledger explains its argument clearly. After a rewrite, verify the changed claims, figures, scope, and dependent passages against the ledger on the new version. Recheck affected audit work if the substantive content changed. Have a reader without exposure to prior versions, the ledger, or the answer key perform the established blind test for the new version.

## Strict MK economics checks

Confirm these checks from manuscript passages. Missing or ineffective structural anchors are P0 readiness failures. Record a locatable finding for each failure and the smallest repair that can restore it.

| ID | Required check |
| --- | --- |
| `abstract` | In the first two sentences, state the core economic tension or finding explicitly. A question is acceptable when those sentences immediately give the supported answer. In the final sentence, identify a concrete analytical or policy consequence and the actor who could use it. Introduce measures by their economic meaning, such as the effective number of independently adjusting product lines. Put operational definitions in the methods section. |
| `introduction` | Between the literature and the first specific illustration, spell out the economic mechanism that makes the illustration relevant. End the introduction with a synthesis paragraph beginning “The central argument of this paper is …”. State the main result, the key empirical contrast with its scope when it is part of the evidence, and three independent, supportable contributions in the strict MK empirical layout. An unsupported contribution or number is an open finding to resolve. Apply the evidentiary equivalent of the headline contrast in theoretical work, such as a theorem, counterexample, or boundary condition. |
| `discussion` | Trace each core argument paragraph from a located empirical fact or formal result to its economic mechanism and then to a concrete decision or analytical implication. State whether the mechanism is identified or remains a conditional interpretation. Identify what the actor can recognize, decide, or test differently. Investigate missing links even when each individual sentence is correct. |
| `boundaries` | Gather recurring identification and scope limitations at the end of the data section and in the dedicated penultimate Discussion Limitations paragraph in the strict MK layout. Close economic insight and policy paragraphs on the supported implication. Keep any qualification whose removal would change a result's meaning or imply causation, and place it within the claim it governs. Use evidence-calibrated verbs in other passages. Read the dispersed and consolidated statements together to confirm nothing material was lost. |
| `flow` | Review the abstract, introduction, and conclusion for formula paraphrases that obscure the economics. Before a formula, index, or decomposition, explain which economic question it answers. When discussing policy or analytical use, explain what the indicator allows the reader to detect or assess. Inspect sequences of three or more consecutive declarative sentences with fewer than 12 English words each when their logical relationship is missing. Restore the missing bridge and combine sentences when that improves comprehension. Precise short statements with clear relationships retain their place. |

A venue-required variant can be recorded before review with its structural equivalents and source. Apply the same evidentiary standards. Report the meaning and relation missing from each flagged passage. Sentence length is a screening signal, and the finding concerns the effect on the reader.

## Symmetric review of claims

Review each central claim, headline result, and major implication in both directions using the same ledger.

- **Overclaiming** is a materially stronger assertion than the verified result allows. Common failures include presenting association as causation, assigning an unobserved channel, or generalizing beyond the sampled scope.
- **Underclaiming** is a supported contribution that the manuscript materially hides, strips of its economic implication, or qualifies so heavily that a reader misses the result. A well-placed necessary condition or a genuinely unresolved mechanism warrants calibrated wording.

Apply the same priority and score consequence to defects with comparable impact on the argument. Link each defect once to the applicable existing score criterion, with the same severity anchor in either direction. Retain the rubric weights. A material failure in either direction blocks final readiness even when other scores are high. Cite the author wording or inspected location, the ledger entry showing the defensible claim, and the revision needed. Preserve separate findings when one passage both oversells a mechanism and omits the supported implication.

As an illustration, correlated product-line contraction can justify a claim that the product count alone conceals simultaneous exposure when the tested comparison supports it. Calling the result a measured future monetary loss exceeds that comparison. Reporting only the product count omits the supported economic result. The actionable implication is that an analyst should examine common contraction before interpreting broader product coverage as a sign of resilience.

## Retain the evidence

For a strict MK full review, select the economics profile during planning and require it at final verification.

```sh
python scripts/agent_review.py plan article --source draft.pdf --questions questions.json --key key.json --narrative-profile mk-economics --out agents.json
python scripts/agent_review.py check agents.json --require-final --require-narrative mk-economics
```

Record all five checks in `final_review.narrative_checks` and both claim directions in `final_review.claim_balance`. Use the same locators, decisions and actions as the final review. Retain the ledger opened under `boundaries_ledger` with its file descriptor and the final manuscript's `source_sha256`. In the ledger JSON, each entry in `claims` includes `claim`, `locator`, `boundary`, and a `status` of `VERIFIED`, `CONDITIONAL`, or `UNSUPPORTED`. Use the final version's locators after a rewrite. Record a failed check when the inspected evidence confirms a defect. Hold clearance when the manuscript, reader evidence, or ledger needs verification.
