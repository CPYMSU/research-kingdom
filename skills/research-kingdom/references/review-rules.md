# Research Kingdom review rules

MK Research Evaluation V2.5 adopts **W-V1.0 Narrative and Claim Preservation**. This file is the governing text for the amendment. The Skill, Agent roles, rubric, templates, validators, and exports implement it. Reproduce historical decisions under their recorded rules and source version.

## 1. Evidence fidelity in both directions

State the strongest material conclusion the evidence reasonably supports and keep the information a reader needs to interpret it. The evidence upper bound controls certainty, scope, causal language, and attribution of mechanisms. The minimum informative claim protects central findings, necessary economic intuition, conditions, counterevidence, and practical significance. Treat unresolved claims as UNKNOWN or U, or present them as explicitly untested hypotheses.

Use W as an independent text gate covering necessary content, its visibility, and its preservation. Assess the quality of expression with L and the validity of existing statements with Q. Apply the established A/D/N/V, CP, G/R, L01–L07, and Q01–Q08 rules. W has no weight or numerical score. Use the established weights, language thresholds, and governance rules.

## 2. Three-stage review and revision

1. **Auditor or Methodologist.** Verify facts, formulas, original results, samples, definitions, identification, scope, and uncertainty from the available manuscript, evidence, code, protocol, and sources. Retain a Claims & Boundaries Ledger with locators and verification depth. Record partially verified, unresolved, and contradicted claims with their status and prerequisites. Keep this pass focused on evidence.
2. **Economics Writer.** With revision authorization, use the locked ledger, core proposition, chapter tasks, venue, and word limit to write the argument in natural academic prose. Bring out the economic mechanisms, add needed transitions, and explain the practical consequence within the authorized evidentiary scope. Deliver the revised manuscript, claim-location map, old-to-new passage map, and reasons for changes. Keep all material conclusions, limitations, counterevidence, and explanations. Return proposed new substantive claims for audit. In a review-only task, provide revision findings and preserve the source.
3. **Gatekeeper.** Independently inspect the final manuscript, the original ledger, and the revision records. Review wording beyond the evidence and informative content absent from the draft, including material that was deleted. Return the two directions of findings and the applicable L, Q, W, and G decisions. Direct substantive evidence defects to the Auditor and narrative defects to the Writer. Require documented evidence for a passing decision.

Keep separate tasks and retained outputs. Use a Gatekeeper independent of the writing when the host supports it. Where one agent must perform multiple stages, lock the outputs between stages and disclose the lack of independent review. Apply the qualifying independent reader requirement for formal acceptance. Treat a proposed new analysis as a separate authorized research task and retain any frozen protocol.

Use first-person plural for the author in every English manuscript draft or revision, including single-author abstracts, main text, and appendices. Revise authorial “I” to “we” or “We” and match pronouns and verbs. Preserve quoted and non-authorial speech.

## 3. Trace required information into the manuscript

Keep the source trace from sentence to paragraph, chapter task, local claim, and core proposition. Add the reverse trace from each required claim through its evidence and explanation to the expected manuscript function and the actual sentence or passage. Test both directions even when every existing sentence has been reviewed.

Assign a stable ledger ID linked to proposition and evidence IDs. Lock the ledger with a version, hash, reviewer, and date before revision. Record the source and reason for subsequent updates. Use REQUIRED for information needed to understand or substantiate the core work. One claim may be supported across several adjacent passages. When evidence overturns a finding, retain the contradicted record and document the revised proposition and scope.

| Ledger information | Record |
| --- | --- |
| Identity and function | Ledger, local claim and CP IDs. Role such as fact, theory, mechanism, counterevidence, boundary, implication, definition, or method. Required or optional and the reason. |
| Evidence and strength | Source IDs and version, exact locators, evidence type T/D/A/I/U, verification status and R depth. Results, units, comparison, intervals, assumptions, and counterexamples. |
| Claim limits | Evidence upper bound, minimum informative claim with necessary qualifiers, and the economic mechanism with its evidence status. |
| Reader and decision relevance | Actor, interpretive blind spot, decision implication, material local qualifiers, and where recurring limitations belong. |
| Coverage | Every required function and location, actual manuscript sentence or paragraph IDs, verdict and rationale per required placement. Cite the expected location when text is absent. |

## 4. W-V1.0 gates

| Gate | Acceptance requirement |
| --- | --- |
| **W01 Core visibility** | The first one or two substantive abstract sentences communicate the tension or core proposition, or pose a question and supply its answer. Give the result that best supports the proposition. The last substantive sentence states a concrete analytical, practical, or policy consequence. Use the measure's name and a brief intuition in the abstract. Give formal definitions and formulas in the methods or theory. For theoretical, methodological, or negative-result work, use the relevant theorem, explanatory contribution, or implication of rejecting the hypothesis. |
| **W02 Introduction synthesis** | Explain the gap, bring in the economic mechanism before asking readers to interpret a specific example, and make its evidence status clear. In the last substantive synthesis paragraph, express the central argument directly, give the decisive empirical contrast or equivalent theoretical or methodological result, and state the actual independent contributions. A clearly worded equivalent of “The central argument of this paper is…” is valid. A manuscript with three established contributions states all three. A venue's roadmap may follow the synthesis. Map equivalent functions at the start for merged, brief, or thesis formats. |
| **W03 Argument arc** | Each central finding or mechanism unit travels from observed evidence or a theoretical result through a verified or explicitly conditional economic mechanism to a concrete implication. Allow a linked sequence of adjacent paragraphs. Record the ledger IDs and locations of all three steps and any missing link. Give the conditional decision implication and say what evidence would distinguish an unresolved mechanism. Allow methods, counterevidence, and limitations to serve their own tasks. |
| **W04 Boundaries in context** | Consolidate repeated identification and data limits near the data or methods close and in a dedicated limitations passage near the Discussion close, or the mapped equivalent. Close insight and policy paragraphs on their substantive takeaway when feasible. Retain any qualifier required to avoid changing the interpretation where the claim appears, including evidence type, causality, exploratory status, negative results, proxies, or consequential uncertainty. Abstracts, conclusions, and freestanding captions preserve the information needed to read them correctly. |
| **W05 Compression and motivation** | Explain the economic question near the first important formula, index, or decomposition. Describe what an indicator helps its intended reader detect and how it changes a judgment. Preserve reproducibility by placing needed implementation detail where the reader can find it. Flag three or more consecutive declarative sentences under 12 English words each when their logical relationship is unclear. Confirm the missing premise or relationship by reading the passage before requiring repair. Use sentence length as a screening signal. |
| **W06 Claim preservation** | Check every REQUIRED ledger row and every necessary function against the draft. Confirm that the minimum informative claim, material qualifiers, evidence, counterevidence, and rationale survive. Compare old and revised passages in both directions. Accept moves and combined wording that preserve the function and meaning. Record the evidence and replacement when a claim is dropped after it loses support. |

Record the located passage or the expected function and scope inspected, the verdict, its basis, and the corrective action for each block. Map equivalent structural positions before assessing them. Record the effect on the argument for confirmed defects and unresolved evidence for pending ones.

## 5. Severity, scores, and revision

Use the same severity and applicable score consequence for overclaiming and underclaiming of comparable impact. Apply the existing rubric criterion once per material issue. Give the issue one ID and classify its direction as OVER, UNDER, BOTH, or a general expression issue. Link related gates and use the ledger ID and expected function for missing text.

| Priority | Overclaiming example | Underclaiming example |
| --- | --- | --- |
| P0 | A core causal conclusion or numerical finding materially exceeds the evidence. | A confirmed central claim, key evidence, decisive counterevidence, or essential structural anchor is missing or buried, materially changing what a reader understands. |
| P1 | A material mechanism, policy implication, or generalization exceeds its domain. | A consequential bridge, practical implication, scope condition, or supporting result is missing, or defensive phrasing obstructs the core conclusion. |
| P2 | Excess certainty creates a local problem while leaving the research interpretation intact. | Repetitive caveats, telegraphic wording, or a missing explanation causes identifiable local reading cost. |
| P3 | A local choice of wording leaves the interpretation intact. | A local style preference leaves the interpretation intact. |

Use L06 for material distortion in either direction. L03–L05 assess reasoning transitions, sentence function, and the adequacy of explanation. L07 measures how well the expression serves understanding and how much reading effort it takes. Missing units use the W trace and chapter-task evaluation. Score the documented L units. Use A01, A03, or CP when the defect affects the academic argument or contribution itself. Use G3 for overstatement, suppression of counterevidence, or other distortion that materially compromises the evidence. Record a purely narrative problem in W or L as applicable.

For Q-T3 and Q-T6, test whether deletion preserves all required claims, conditions, explanations, counterevidence, reader guidance, figure interpretation, and reproducibility. Use concise phrasing, moves, or combinations when they preserve those functions. Meet word limits by addressing redundancy and transferring suitable technical detail into an accessible appendix. Escalate unresolved trade-offs to the author.

## 6. Acceptance and stopping point

W is **PASS** when all W01–W06 requirements are evidenced, all required claims and locations have been checked and adequately covered, and confirmed material failures are closed. W is **FAIL** on a confirmed material failure, incomplete required information verified to be absent, or an open substantive narrative or compression defect. W is **UNKNOWN** when the review lacks evidence, version alignment, coverage, or a decision basis and no confirmed failure is established. FAIL takes precedence. Equivalent structures require documented functions and evidence. Mechanical word counts, connector matches and authorship detectors cannot establish semantic acceptance.

Formal text acceptance requires **L PASS + Q PASS + W PASS** and the qualifying independent reader evidence. Open P0/P1 issues block acceptance and all confirmed Q defects require verified closure. Keep the established academic, evidence, and venue checks for the corresponding readiness decision. A historical record documents its original decision. A new V2.5 decision needs W evidence.

Retain the six-question independent reader test with the minimum 11/12 and 2/2 on each of its three critical questions. Check whether the reader, without guidance from the author, can recover the core claim, main result, and concrete significance from the title, abstract, and introduction. In the whole-manuscript trace, inspect whether they distinguish observed facts, supported interpretations, and untested mechanisms. Use documented responses and source positions. Describe the reader as an Agent when an Agent performed the test.

Lead the final report with the core proposition, evidence status, and the confirmed real-world implication. Then show the W decisions and coverage, both directions of findings, the actual independent reader result, L/Q/G decisions, and what each unresolved finding requires. Stop revision when the applicable gates pass. Reopen a closed finding only when revised manuscript or evidence changes the basis of its decision.

## 7. Economic Judgment & Scholarly Taste Committee

For a new full economics review, arrange an independent final qualitative judgment after the technical findings. The committee records a first reading before seeing earlier scores or demands, then uses the verified record to judge the contribution and earlier requests. Examine importance, new knowledge, mechanism, proportionate methods and evidence, narrative, practical meaning, and grounds to stop. Use existing issue IDs and formal gates. The committee can recommend retaining effective passages or withdrawing a request that adds no substantive value. Report READY, TARGETED REVISION, HOLD, or REFRAME as a recommendation separate from formal acceptance and existing scores. See the Skill's `references/scholarly-taste.md`.

For V1.1, use the complete selected cases in the Skill's `references/nobel-calibration.md` library after recording the initial reading and CP. Compare one to three cases by economic problem, mechanism, or evidence strategy. If none fits, explain why and use closer primary research. Record the reference, its applicable lesson and limits, the manuscript's independent contribution, and a focused repair or reason to stop. T01–T08 are qualitative directions. Judge novelty and readiness under the applicable recorded rules.
