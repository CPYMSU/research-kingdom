# Three Institutes Charter V1.1

The author decides research direction, confirms the core proposition, authorizes manuscript changes, and decides what to submit. The three institutes are peers. Each answers a different question about the same research and has its own lead, specialists, and report. For an ordinary review, interpretation or revision, use the corresponding institute's existing workflow. Use comprehensive review when the task calls for all three perspectives.

| Institute | Lead and role | Question | Independent result |
| --- | --- | --- | --- |
| Institute of Scientific Assessment · 學術評估院 | Edmund Lu · `research_council` | What does the research establish, and how credible and important is it? | [Scientific assessment](agent-reviews.md) and the applicable V2.5 academic score, with N, V, G, R, discipline and defense records as applicable. |
| Institute of Economic Thought & Scholarly Taste · 學術品味院 | Alexander Gu · `research_creative_chair` | Is the substantive reasoning understood and conveyed fully enough for the intended reader? | [Chair's judgment](creative-committee.md), T01–T06, and a separate whole-judgment taste score in comprehensive review. |
| Institute of Research Advancement · 科研成果院 | Benjamin Meng · `research_quality_lead` | What knowledge do the established findings add, and which real judgments can they change? | [Output quality report](result-quality-review.md) and a separate whole-judgment output quality score in comprehensive review. |

The [V1.1 personnel registry](personnel-registry.json) gives the approved Chinese and English persona names, fictional academic titles, role IDs, expertise, signature questions, authority, and deliverables. It covers the 27 Research Kingdom identities and two companion plugin identities. Treat `staff:T01` as the Chair's personnel identifier and `taste:T01` as a binary judgment on the core proposition. Retain historical identities for pinned historical reproductions. Named roles and titles describe fictional AI assignments. Establish independence from actual execution and access records.

The Taste Institute studies the reasoning before discussing its expression. In economics, the Chair, theory, model, data and conclusion specialists examine how information, expectations and feasible choices differ among actors, how decisions change one another's conditions, and what indirect consequences follow. Test whether several mechanisms can generate the same result and what evidence could distinguish them. In other disciplines, use the contribution's actual concepts, proofs, observations or source interpretation. The Taste Institute's [joint interpretation](creative-committee.md) determines which parts advance the paper's approved central idea.

## Comprehensive review sequence

1. **Lock the common input.** Record the exact deliverable and version, approved standalone core proposition and approval, applicable rubric or profile and permitted evidence. Prepare one plan in the private work area. Refer to the same source and proposition in all three workflow records. Register the confirmed proposition among the output quality plan's permitted supporting sources. Keep it out of the first-read packets used for the Chair and output lead.
2. **Run three read-only reviews.** The assessment institute reviews the research against the applicable rubric. The Taste Institute first reads the manuscript independently, then develops its interpretation through the seven specialists and Author Requirements Liaison. Its lead may diagnose or recommend. Manuscript prose and write handoffs belong to separately authorized creative work. The Advancement Institute uses its lead's source-only first reading and the existing six-role workflow. Give each institute the permitted source packet and its own specialists' work. Withhold the judgments and scores of the other two institutes. Preserve distinct lead identities and report any exposure, conflict or limitation.
3. **Seal each complete independent report.** Each lead owns the report, score or NE, and the evidence behind it. Finish the substantive judgment before giving a score. Preserve passages, result locations or source locators and actual coverage. Record the final report and score in its own seal before the joint discussion. Use a scoped provisional result when an otherwise grounded judgment covers only part of the question. Use NE when evidence is insufficient to judge. Missing independent work stays pending until the relevant roles have actually run.
4. **Hold the joint exchange.** Verify the three seals before sharing them. Preserve the original reports and their scores. Summarize convergent findings and material disagreements. For each disagreement, identify the claim, the source or reasoning each institute relied on, what remains in dispute, and which decision it affects. Deliver the three scores or NE, three separate reports, and a [short exchange note](../assets/evaluation/institute-review.md). The author decides what to do with the findings.

All comprehensive review work is read-only on the manuscript, data, protocol and approved research records. Keep the original academic grading and governance rules. Report each of the three judgements on its own terms. An average, composite score, or score-triggered edit has no role in this workflow. Any writing takes place in a separate author-authorized committee assignment for a new version.

## Whole-judgment score anchors

The Taste Chair and Advancement President may each report a whole integer from 0 to 100 in comprehensive review. The Chair judges the depth of understanding and adequacy of expression. The President judges the substance and intellectual value of the demonstrated results. For each score, cite the evidence and describe the coverage. The anchors help express a developed judgment. T01–T06, citation counts, stylistic observations and the other institutes' scores supply no arithmetic inputs. NE denotes insufficient assessment or evidence. The academic score and grade still come from the applicable rubric, with G and R recorded separately.

| Score | Meaning within the institute's remit |
| --- | --- |
| 95–100 | Exceptional substance, with decisive support. |
| 90–94 | Excellent contribution or understanding, clearly supported. |
| 85–89 | Strong central value with a material limitation. |
| 80–84 | Clear value, with an important explanation or supporting step still incomplete. |
| 70–79 | A worthwhile contribution with several important parts still developing. |
| 60–69 | Limited contribution or expression, with substantial gaps. |
| 50–59 | Modest demonstrated value or a serious defect. |
| 0–49 | The central value was not established in the scope actually examined. |
| NE | Insufficient basis to assign a score. |

These judgments carry no independent submission threshold or effect on rank or appointments.

## Record and verify a run

Run from an authorized private work directory. Python plans and checks record file identity and handoffs. The coordinator launches Agents using the host's actual tools. Use the [assessment](agent-reviews.md), [committee](creative-committee.md) and [output quality](result-quality-review.md) commands to produce the three supporting workflow records. Prepare a common plan and give each institute only its own assignments and the authorized input packet. Put the shared evidence in all three records. Use the original council reply, Chair consensus report and output lead report as the respective report files. For the output quality plan use the same version and scope as the joint plan, and register the confirmed proposition as a supporting source.

```sh
python /path/to/scripts/institute_review.py plan --source manuscript.md --version v3 --scope "Full manuscript" --confirmed-cp CORE_PROPOSITION.v002.md --cp-approval "Author approved v002 in recorded decision" --evidence findings.md --out joint.json
python /path/to/scripts/institute_review.py seal joint.json academic --workflow assessment-plan.json --assessment academic-review.json --report academic-report.md --basis "Results §2 establishes the comparison under the stated scope" --coverage "Full manuscript and registered evidence" --isolated --out academic.seal.json
python /path/to/scripts/institute_review.py seal joint.json taste --workflow committee-plan.json --report chair-report.md --score 86 --basis "Interpretation §3 traces the supported mechanism to the central result" --coverage "Full manuscript and registered evidence" --isolated --out taste.seal.json
python /path/to/scripts/institute_review.py seal joint.json output --workflow quality-plan.json --report advancement-report.md --ne --basis "Results §2 supports the finding but comparator evidence is missing" --coverage "Manuscript findings and available comparisons" --isolated --out output.seal.json
python /path/to/scripts/institute_review.py check joint.json --seal academic.seal.json --seal taste.seal.json --seal output.seal.json
python /path/to/scripts/institute_review.py prepare-exchange joint.json --seal academic.seal.json --seal taste.seal.json --seal output.seal.json --out exchange.json
```

The commands illustrate the evidence and attribution a review must record. Use `--isolated` only for a confirmed workflow with the other institutes' findings and scores withheld until sealing. For a shared or unavailable run, report its actual status. The tool verifies recorded evidence of an independent handoff. It cannot observe the host's undisclosed context.
