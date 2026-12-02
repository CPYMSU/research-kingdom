# Historical final manuscript review

FR-V1.0 reproduces the earlier council synthesis recorded for full articles, theses, comparisons, and readiness reviews. Draft-era V2.5 included W-V1.0. In current work, the substantive questions can inform an assessment at the depth needed, and the [seven-expert committee](creative-committee.md) handles requested writing or joint interpretation.

| Check | What the council must establish |
| --- | --- |
| `claim` · Explicit core proposition | Quote and locate the first passage that states the substantive claim. Compare the abstract, introduction, main analysis, and conclusion. Identify the specific relationship or contribution and its conditions. A research topic, question, list of results, or a claim reconstructed by the reviewer cannot establish that the manuscript states the proposition. |
| `significance` · Real-world meaning | Identify who can use the finding, which decision or interpretation it changes, and against what comparison. Trace the consequence to the actual results or derivation. State the conditions, limits, and uncertainty. For theoretical work, give a supported concrete example of what the claim explains or changes. A generic policy claim or unsupported extrapolation fails this check when it carries the manuscript's significance. |
| `comprehension` · Whole-manuscript understanding | Trace the argument through the main sections from question, mechanism, and evidence to conclusion and limits. Use the fresh reader's actual answers to locate where the explanation succeeds or breaks down. Check whether the title, abstract, and introduction convey the core claim, main result, and concrete significance. Check that readers can distinguish established facts, supported interpretations, and untested channels. Keep the original six answers, grades, and diagnosed gaps. Every registered reader must pass the existing threshold. |
| `expression` · Compression and logical jumps | Check the main argument section by section, especially transitions between paragraphs, equations and mechanisms, and results and conclusions. Quote the wording and locate the missing premise, unclear referent, unsupported inference, or silent change of variable, sample, time, or scope. Keep technically precise concise writing when its premises and meaning are recoverable. Diagnose observable wording and reasoning. Writing style alone cannot establish AI authorship. |

For each check give a verdict, a brief reason, and a locator from the locked manuscript or the linked reader evidence. For a failure quote the relevant wording or give the scope checked for a missing claim. Show the smallest repair, such as stating an existing claim earlier, adding a missing reasoning step, or narrowing the real-world inference. When the intended meaning or evidence is uncertain, specify what must be checked before rewriting. Report the reader's original misunderstanding if it points to the break. Summarize the highest-priority revisions before secondary wording issues.

Assess the strongest supportable formulation against the actual text in both directions. Overclaiming inflates what the evidence establishes. Underclaiming hides or materially weakens a supported result, mechanism, or practical implication. Apply the same severity to comparable consequences for the reader and the same existing scoring anchor once per applicable unit. For example, L06 applies where wording misstates the strength of evidence in either direction. L03 or L05 can capture a missing bridge or explanation. For a missing core contribution or implication, inspect the relevant CP/A/E criteria and the full argument. Preserve legitimate qualifications. The final gate uses these findings without a second numeric deduction.

- **PASS** means the work and retained evidence support the requirement.
- **FAIL** means a material defect is confirmed in the inspected work or a qualifying reader failed.
- **UNKNOWN** means evidence or coverage is insufficient for a decision. Record what is missing and the next verification.

The council's final check passes only when the four checks, both directions of claim comparison, and the supporting workflow evidence pass. Formal text acceptance in V2.5 requires L PASS, Q PASS, W PASS, and the qualifying independent reader evidence. A READY recommendation also depends on the applicable academic, venue, and institutional checks. A confirmed failure blocks readiness. An unknown result holds readiness open. A scoped excerpt supports scoped findings. A reproduced historical review uses its recorded gates. In a draft comparison, the final check applies to the primary version. Run a separate same-version test to clear the other draft.

## Record and verify the decision

For a new full review, `agent_review.py plan` adds a `final_review` record. Keep the FR version and first source SHA-256, record the council's actual `council_run_id`, and fill each of the four named `checks` and the two `claim_balance` entries (`overclaiming` and `underclaiming`). Use `status`, `locator`, `reason`, and a `next_action` for each FAIL or UNKNOWN. Each locator must appear in the retained council reply. If material is missing, cite the inspected scope or the missing record's identifier and explain the gap.

```sh
python scripts/agent_review.py check agent_review.json --require-final
```

Lead with the evidence-supported core proposition and explain its practical value. Report `final_gate`, the four decisions, the verified reader result, and any located revisions. For V2.5 include W01–W06, the required-ledger coverage, the overclaiming and underclaiming findings, and the joint text acceptance result. Give the academic and applicable readiness results. The scripts verify the recorded structure and decision rules. The council and coordinator substantiate meaning, evidence, and manuscript locators by reading the work.
