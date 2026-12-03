# Research Output Quality Review Team

The author, Scholarly Taste Committee, or reviewing institution may initiate an independent `result-quality-review` of a substantive deliverable. Eligible outputs include a proposition, theory, research conclusion, chapter, paper, portfolio synthesis or committee judgment. Record who initiated the review, its scope, and the intended recipients. Apply existing access and disclosure permissions. Suitable occasions include a new core proposition, a synthesis of several studies, an important thesis chapter, preparation for submission, and a concern about the quality of a deliverable. Ordinary editing, formula corrections and routine version updates stay in their own workflows.

Review the value of the finished argument. Determine whether it uses the relevant findings, gets the conceptual distinctions right, connects evidence to mechanisms at the appropriate scale, and supports a judgment the intended reader could not make before. Deliver one advisory [research output quality report](../assets/evaluation/result-quality-report.md) to the recipients authorized for the review. Keep manuscripts, data, protocols, results, approved propositions and historical assessments read-only. Route material scientific defects to the corresponding evidence, methods or integrity review. The author retains authority over any manuscript or approved proposition change.

## Assign the team

| Role | Agent | Contribution |
| --- | --- | --- |
| Research archive and index | `research_quality_index` | Identify the reviewed output and relevant works, exact applicable versions, source relationships, and access or version gaps. |
| Scientific findings | `research_quality_findings` | Identify what the reviewed studies establish, their decisive limitations, and the relevant findings missing or weakened in the output. |
| Literature and discipline | `research_quality_literature` | Compare the closest original scholarship and applicable discipline sources. Explain the level of contribution and what the comparison can establish. |
| Concepts and theory | `research_quality_concepts` | Test materially different meanings, theoretical conditions, inference and links between levels of analysis. |
| Synthesis and value | `research_quality_synthesis` | Determine what the findings establish together and what new judgment they support beyond individual studies. |
| Output quality lead | `research_quality_lead` | Read the output independently, then reconcile the evidence, disagreements and practical significance in one report. |

Use registered roles or start distinct Agent sessions with the bundled role instructions. The lead must be independent of the output's principal creators, including the Chair who integrated it. Record actual run identities, materials inspected and any partial or shared execution. If a fresh, isolated context is unavailable, identify the resulting first reading as provisional. Keep any personal research sources and review materials in the author's authorized workspace.

## Collect sources and read independently

1. **Lock the output.** Identify the exact version, scope, contribution type and intended audience. Register the approved core proposition if applicable and available. Review a candidate as the actual version submitted. Distinguish it from any approved version and from the wider work it represents.
2. **Start parallel intake.** In a fresh context, give the lead only the exact locked deliverable and a neutral first-read instruction. Ask the lead to locate the actual claim, supporting argument, and most important interpretive gaps. Retain the actual first reply before any handoff. In parallel, have the index specialist record stable research identities, applicable dates or versions, source paths and coverage. Prefer original manuscripts, approved propositions, original results and protocols applicable to the reviewed version. Note accessed sources separately from indexed or unavailable sources. A compendium can locate evidence and support an explicitly scoped reading of its summaries. Record the primary evidence still needed for stronger findings. Keep ambiguous or conflicting versions unresolved.
3. **Check the substance.** Pass the output and relevant index to the findings, literature and concept specialists. They work independently on their remit and can examine sources in parallel. Give the synthesis specialist the exact output and key source findings and scope when available. Ask which research findings are used, omitted, weakened or misapplied. The literature specialist uses closest primary research and relevant official disciplinary or degree guidance when applicable. Give an exact locator and access depth for each important source. Bound originality judgments by the comparisons actually made, including the author's earlier work when relevant.
4. **Test what the findings establish together.** Explain a specific economic connection, with the result each study supports and the assumptions or evidence linking each step. Ask how a condition changes feasible choices, whose response changes someone else's situation, and what outcome follows at the scale of the research question. For a national or discipline-level claim, show the bridge from the actors and measured outcomes to that claim. Distinguish observed evidence, model implications, and proposed mechanisms. Test whether the synthesis makes an inference possible that a single finding could support only in part. Report the most valuable unrealized connection and the reader judgment it could change. Locate comparisons and contrary findings that materially affect that inference.
5. **Complete the report.** Send the preserved first reading, source index and actual specialist contributions to the same lead. The lead inspects the substantive points against the sources, resolves disagreements where justified, records important remaining disagreements, and gives the qualitative disposition and reasons. Provide the strongest idea to retain, the most consequential defect, the valuable evidence underused, and a focused direction for deeper work. Identify the first and last claims and any effects on reader understanding when judging expression. Use direct academic prose and put material limitations with the claims they affect.

## Give a qualitative disposition

| Disposition | Use when |
| --- | --- |
| `ACCEPT` | The output's argument, integration and evidence serve its stated academic purpose. |
| `TARGETED_DEVELOPMENT` | The argument holds and a specific missing explanation, application or concept needs development. |
| `RESYNTHESIZE` | The available research reveals a better organizing argument or the current synthesis leaves its main economic connection unresolved. |
| `HOLD_FOR_VERIFICATION` | The judgment depends on a material version, source or research finding still to verify. |

Ground every material judgment in a location in the artifact, evidence or literature and say what inference or decision it affects. Discuss completeness, concept accuracy, theoretical depth, integration, disciplinary value, originality, real-world explanation and expression as they matter to the output. Use the depth needed for the issue. Record coverage gaps and the effect on the disposition. A case run on a short excerpt can establish problems in the excerpt and show the direction of a deeper review. This workflow adds no score or approval gate.

When the locked output is a core proposition, use the [seven-sentence review](core-proposition-record.md#seven-sentence-core-proposition). Give a judgment on each sentence and identify the transitions that carry the evidence through the mechanism to a theoretical inference and a practical judgment.

For a formal academic statement or a cross-artifact synthesis, locate the relevant [academic record versions](academic-records.md) and [field standards](academic-fields/INDEX.md). Keep them outside the lead's independent first reading. During synthesis, compare the statement's academic function, its support and the meaning conveyed at the affected manuscript, autoreferat or slide locations. Record an unresolved source or field status in the existing qualitative report.

## Optional run record

Use the quality commands in `scripts/agent_review.py` to retain the output hash, exact first read, actual Agent replies and report in a private work area. The coordinator executes the assignments with the host's tools. The verifier checks file identity and recorded workflow facts. The lead and the specialists evaluate the research.

Run these examples from a private review directory with the script path adjusted for the installation. Use `INDEPENDENT` only for an observed isolated lead and distinct Agent runs. `--missing-source` records known scope gaps. Use the real run identities and record the handoff after sending the five saved replies to the same lead.

```sh
python /path/to/scripts/agent_review.py quality-plan --deliverable candidate.md --version draft-7 --scope "Chapter argument" --source findings-ledger.md --mode INDEPENDENT --out quality.json
python /path/to/scripts/agent_review.py quality-seal quality.json --lead-run lead-id --first-read lead-first.md --deliverable-only
python /path/to/scripts/agent_review.py quality-finish quality.json --reply index index-id index.md --reply findings findings-id findings.md --reply literature literature-id literature.md --reply concepts concepts-id concepts.md --reply synthesis synthesis-id synthesis.md --lead-saw-findings
python /path/to/scripts/agent_review.py quality-finish quality.json --reply lead lead-id report.md --report report.md
python /path/to/scripts/agent_review.py quality-check quality.json
```

`FINAL` describes a complete independent run record within its reported scope. The report states the academic disposition, including material verification still open. `SHARED`, `PROVISIONAL` and `PARTIAL` describe the actual review record when it has less support for an independent completed run. Keep the record and source paths private. Give the authorized recipients the report as the main deliverable.
