# Institute of Research Advancement

[Research opportunity report](question-discovery.md) · Seal the result judgment before requesting independent discovery. Use the assessed deliverable and scope.

The Institute of Research Advancement runs the Research Output Quality Review Team. Its independent lead judges the knowledge added by established findings. Excellence of expression matters here where it changes the interpretation of a finding or obscures evidence. Attribute the work to the actual AI roles and describe the materials and checks on which the judgments depend.

The author, Scholarly Taste Committee, or reviewing institution may initiate an independent `result-quality-review` of a substantive deliverable. Eligible outputs include a proposition, theory, research conclusion, chapter, paper, portfolio synthesis or committee judgment. Record who initiated the review, its scope, and the intended recipients. Apply existing access and disclosure permissions. Suitable occasions include a new core proposition, a synthesis of several studies, an important thesis chapter, preparation for submission, and a concern about the quality of a deliverable. Ordinary editing, formula corrections and routine version updates stay in their own workflows.

Review the intellectual quality of the finished output itself. Determine what is established, which conceptual distinctions carry the inference, what the closest scholarship already explains, and what the intended reader can understand or decide from this result. Use proofs, experiments, empirical evidence, or source interpretations according to the contribution. Deliver one advisory [research output quality report](../assets/evaluation/result-quality-report.md) to the recipients authorized for the review. Keep manuscripts, data, protocols, results, approved propositions and historical assessments read-only. Route material scientific defects to the corresponding evidence, methods or integrity review. The author retains authority over any manuscript or approved proposition change.

## Assign the team

| Role | Agent | Contribution |
| --- | --- | --- |
| Research archive and index | `research_quality_index` | Identify the reviewed output and relevant works, exact applicable versions, source relationships, and access or version gaps. |
| Scientific findings | `research_quality_findings` | Identify what the reviewed studies establish, their decisive limitations, and the relevant findings missing or weakened in the output. |
| Literature and discipline | `research_quality_literature` | Compare the claims, conditions and evidence of the closest original scholarship. Explain what the reviewed output adds and where the comparison ends. |
| Concepts and theory | `research_quality_concepts` | Test materially different meanings, theoretical conditions, inference and links between levels of analysis. |
| Synthesis and value | `research_quality_synthesis` | Determine what the proof steps, studies or lines of evidence establish together and what judgment requires their combination. |
| Output quality lead | `research_quality_lead` | Read the output independently, then reconcile the evidence, disagreements and substantive significance in one report. |

Use registered roles or start distinct Agent sessions with the bundled role instructions. The lead must be independent of the output's principal creators, including the Chair who integrated it. Record actual run identities, materials inspected and any partial or shared execution. If a fresh, isolated context is unavailable, identify the resulting first reading as provisional. Keep any personal research sources and review materials in the author's authorized workspace.

## Collect sources and read independently

1. **Lock the output.** Identify the exact version, scope, contribution type and intended audience. Register the approved core proposition if applicable and available. Review a candidate as the actual version submitted. Distinguish it from any approved version and from the wider work it represents.
2. **Start parallel intake.** In a fresh context, give the lead only the exact locked deliverable and a neutral first-read instruction. Ask the lead to locate the actual claim, supporting argument, and most important interpretive gaps. Retain the actual first reply before any handoff. In parallel, have the index specialist record stable research identities, applicable dates or versions, source paths and coverage. Prefer original manuscripts, approved propositions, original results and protocols applicable to the reviewed version. Note accessed sources separately from indexed or unavailable sources. A compendium can locate evidence and support an explicitly scoped reading of its summaries. Record the primary evidence still needed for stronger findings. Keep ambiguous or conflicting versions unresolved.
3. **Check the substance.** Pass the output and relevant index to the findings, literature and concept specialists. They work independently on their remit and can examine sources in parallel. Identify the decisive findings, derivations or interpretations used, omitted, weakened or misapplied. Compare the closest primary scholarship and the output at the same level of claim, method and conditions. Use relevant official discipline or degree guidance when it bears on the judgment. Give an exact locator and access depth for each important source. Bound originality by the comparisons actually made, including the author's earlier work when relevant.
4. **Test what the parts establish together.** Give the synthesis specialist the exact output and the underlying source findings within scope. Follow the steps that support the integrated judgment and identify what combining them changes. For a theorem, trace which lemmas establish the guarantee and where it fails under a changed assumption. For an engineering result, connect the design and validation to the intended operating conditions. For empirical work, check whether results at different scales or settings jointly support the stated inference. For a historical or interpretive result, trace how the sources and their provenance jointly support the reading, including tensions among them. For an economic mechanism, trace how constraints shape choices, how responses affect other actors and what outcome follows at the scale of the claim. Compare the combined explanation with what a single finding or the closest prior work already establishes. Identify the assumption, contrary result or missing evidence that would change the conclusion and the judgment that the intended reader can make.
5. **Complete the report.** Send the preserved first reading, source index and actual specialist contributions to the same lead. The lead inspects the substantive points against the sources, resolves disagreements where justified, records material dissent, and gives a qualitative disposition and reasons. Explain what the evidence and reasoning jointly establish, what the output adds to the closest work, and what an intended reader can infer or apply within the supported scope. Identify the strongest idea to retain, underused evidence when material, and the most consequential issue with a focused next check. Discuss expression when the ordering or wording changes what the reader understands. Give each material limitation with the claim it affects.

## Give a qualitative disposition

| Disposition | Use when |
| --- | --- |
| `ACCEPT` | The output's argument, integration and evidence serve its stated academic purpose. |
| `TARGETED_DEVELOPMENT` | The argument holds and a specific missing explanation, application or concept needs development. |
| `RESYNTHESIZE` | The available research reveals a stronger organizing argument or the current synthesis leaves its main inference unresolved. |
| `HOLD_FOR_VERIFICATION` | The judgment depends on a material version, source or research finding still to verify. |

Ground every material judgment in a location in the artifact, evidence or literature and say what inference or decision it affects. Discuss completeness, concept accuracy, theoretical depth, integration, disciplinary value, originality, application and expression as they matter to the output. Use the depth needed for the issue. Record coverage gaps and the effect on the disposition. A case run on a short excerpt can establish problems in the excerpt and show the direction of a deeper review. This advisory disposition accompanies the existing V2.6 workflows. Use the [evaluation workflow](agent-reviews.md) for requested academic scoring and the [committee workflow](creative-committee.md) for collective interpretation or writing.

In [comprehensive Three-Institute Review](three-institutes.md), the Advancement President first develops the substantive report from independent specialist interpretations and compares it with the closest and field-leading primary work. Then give your own whole-judgment score or NE, with exact basis and scope, and seal it before hearing from the other institutes. Set the score with the [institute scores](institute-scores.md). A standalone output review concludes qualitatively unless the author explicitly requests this President's score.

When the locked output is a core proposition, use the [seven-sentence review](core-proposition-record.md#seven-sentence-core-proposition). Give a judgment on each sentence and identify the transitions that carry the evidence through the reasoning to the research implication and the judgment it changes.

For a formal academic statement or a cross-artifact synthesis, locate the relevant [academic record versions](academic-records.md) and [field standards](academic-fields/INDEX.md). Keep them outside the lead's independent first reading. During synthesis, compare the statement's academic function, its support and the meaning conveyed at the affected manuscript, autoreferat or slide locations. Record an unresolved source or field status in the existing qualitative report.

## Optional run record

Use the quality commands in `scripts/agent_review.py` to retain the output hash, exact first read, actual Agent replies and report in a private work area. Current quality plans record `framework_version: "2.6"`. The coordinator executes the assignments with the host's tools. The verifier checks file identity and recorded workflow facts. The lead and the specialists evaluate the research.

Run these examples from a private review directory with the script path adjusted for the installation. Use `INDEPENDENT` only for an observed isolated lead and distinct Agent runs. `--missing-source` records known scope gaps. Use the real run identities and record the handoff after sending the five saved replies to the same lead.

```sh
python /path/to/scripts/agent_review.py quality-plan --deliverable candidate.md --version draft-7 --scope "Chapter argument" --source findings-ledger.md --mode INDEPENDENT --out quality.json
python /path/to/scripts/agent_review.py quality-seal quality.json --lead-run lead-id --first-read lead-first.md --deliverable-only
python /path/to/scripts/agent_review.py quality-finish quality.json --reply index index-id index.md --reply findings findings-id findings.md --reply literature literature-id literature.md --reply concepts concepts-id concepts.md --reply synthesis synthesis-id synthesis.md --lead-saw-findings
python /path/to/scripts/agent_review.py quality-finish quality.json --reply lead lead-id report.md --report report.md
python /path/to/scripts/agent_review.py quality-check quality.json
```

`FINAL` describes a complete independent run record within its reported scope. The report states the academic disposition, including material verification still open. `SHARED`, `PROVISIONAL` and `PARTIAL` describe the actual review record when it has less support for an independent completed run. Keep the record and source paths private. Give the authorized recipients the report as the main deliverable.
