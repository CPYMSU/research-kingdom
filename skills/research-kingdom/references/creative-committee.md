# Economics Scholarly Taste Committee · MK V2.6

Use the committee for explicitly requested collective interpretation, writing plans, or authorized rewriting. Read-only academic assessment is a separate task. The complete committee result is the source of academic content for a revised manuscript. [Role authority](review-rules.md) · [V1.1 Nobel research library](nobel-calibration.md)

## Assign the specialists

| Role in the committee | Agent | Responsibility |
| --- | --- | --- |
| 主席（獨立於七位專家） | `research_creative_chair` | Read independently, issue the final whole-work judgment, and decide the integrated academic expression. |
| 核心論點 | `research_creative_core` | Establish the provisional CP, coordinate expert evidence and send the shared proposition to the Chair. |
| 摘要 | `research_creative_abstract` | Shape the title and abstract around the actual finding, evidence, and meaning. |
| 介紹 | `research_creative_introduction` | Explain the problem, closest scholarship, gap, and actual contribution. |
| 理論 | `research_creative_theory` | Explain the actors, constraints, economic mechanism, and its boundary. |
| 模型 | `research_creative_model` | Verify applicable mathematics, assumptions and identification. Explain what the model establishes. |
| 數據 | `research_creative_data` | Check measurements, results and figures. Select representative evidence and counterevidence. |
| 結論 | `research_creative_conclusion` | Explain the transferable insight and keep the conclusion consistent with the abstract and CP. |

1. Register the exact manuscript and its evidence. Start the Chair's own reading and retain it before sharing prior opinions. In parallel, the core specialist reads the full work and prepares the initial CP. Give the six other roles the same manuscript, initial CP, and applicable materials. Each role reads the full manuscript and develops its own interpretation. Run the six roles in parallel when the host supports it. If the host cannot delegate the experts independently, record separate role passes and disclose the shared runtime. Keep the Chair in a distinct run. An interpretation without an independent Chair stays provisional.
2. Experts may consult the evaluation or choose relevant Nobel cases and closer research after their initial interpretation. Apply personal academic judgment to any suggestion. Evaluate how the condition, mechanism or evidence would transfer. Treat the work's own research evidence as the basis of its claims. Report the material limits, without a prescribed number of analogies, citations, paragraphs, or comments.
3. The core expert reconciles the seven positions and records dissent. Send the provisional CP, contributions and supporting evidence to the Chair. The Chair reconsiders the whole phenomenon, real actors and readers from its own interpretation. It may retain the existing text, set aside a specialist's proposal, or revise the CP if evidence refutes it.
4. The independent Chair delivers its own whole-work academic judgment and final CP, audience, actors and mechanisms, what to keep or develop, six YES/NO indicators and reasons (Unassessed when needed), integrated narrative, and qualitative disposition. Preserve consequential reservations. The chosen report layout may vary. [Chair instructions](chair/AGENTS.md) · [Optional joint report](../assets/evaluation/committee-consensus.md)

## Keep the source and new version separate

Use the report for a consultation. For an explicitly authorized revision, verify the joint conclusion, permission scope, source version and new destination before the integration step. Material errors or unresolved evidence that the proposed text relies on require correction, verification, or a narrower claim. Use the complete committee result to write a new version. Open the destination exclusively and preserve the original and research evidence. Verify equations, figures, tables, quotations and cross-references after rendering, and link to the version in the handoff.

```sh
python scripts/committee_review.py plan --source draft.docx --out committee.json
python scripts/committee_review.py check committee.json
python scripts/committee_review.py check committee.json --for-write draft-revised.docx
```

Use `--evidence FILE` for each supporting artifact, including an earlier draft when used for comparison. Use `--mode ROLE_PASSES` for shared-runtime specialist work. In protocol `creative-committee/2`, record the seven expert replies and hashes, the distinct `chair.run_id` and its `first_read` file descriptor. Set `chair.prior_exposure` to `WITHHELD`, `VISIBLE`, or `UNKNOWN`. Bind the Chair's final judgment in `consensus.chair` to that run. Record readership, actors, conclusion, the qualitative `disposition`, and T01–T06 in `findings` with an `answer` of `true`, `false`, or `null` for Unassessed, plus a located `basis` for each. The complete prose report stays in `consensus.document`. The checker reports the six individual results and uses the existing scientific status, permission and new path to verify writing scope. Historical `creative-committee/1` records retain their original checks. Formal submission, research changes and re-evaluation depend on separate author instructions.
