# Economics Scholarly Taste Committee · MK V2.5 final

Use the committee for explicitly requested collective interpretation, writing plans, or authorized rewriting. Read-only academic assessment is a separate task. The complete committee result is the source of academic content for a revised manuscript. [Role authority](review-rules.md) · [V1.1 Nobel research library](nobel-calibration.md)

## Assign the specialists

| Role in the committee | Agent | Responsibility |
| --- | --- | --- |
| 核心論點 | `research_creative_core` | Establish a common core proposition, identify its strongest evidence and limits, chair synthesis. |
| 摘要 | `research_creative_abstract` | Shape the title and abstract around the actual finding, evidence, and meaning. |
| 介紹 | `research_creative_introduction` | Explain the problem, closest scholarship, gap, and actual contribution. |
| 理論 | `research_creative_theory` | Explain the actors, constraints, economic mechanism, and its boundary. |
| 模型 | `research_creative_model` | Verify applicable mathematics, assumptions and identification. Explain what the model establishes. |
| 數據 | `research_creative_data` | Check measurements, results and figures. Select representative evidence and counterevidence. |
| 結論 | `research_creative_conclusion` | Explain the transferable insight and keep the conclusion consistent with the abstract and CP. |

1. Register the exact manuscript and its evidence. Core reads the full work and prepares the initial CP from the manuscript and facts. Give the six other roles the same manuscript, initial CP, and applicable materials. Each role reads the full manuscript and tests its own interpretation before the discussion. Run the six roles in parallel when the host supports it. Record which runs were independent. If the host cannot delegate, complete separate role passes and label the shared-runtime mode.
2. Experts may consult the evaluation or choose relevant Nobel cases and closer research after their initial interpretation. Apply personal academic judgment to any suggestion. Evaluate how the condition, mechanism or evidence would transfer. Treat the work's own research evidence as the basis of its claims. Report the material limits, without a prescribed number of analogies, citations, paragraphs, or comments.
3. Reconcile theory, model and data. Distinguish theoretical implications from measured outcomes. Check title, abstract and conclusion against what the paper actually establishes. Invite the relevant experts to resolve differences. The core expert explains the final shared interpretation and records consequential dissent. If the findings refute the initial CP, revise the CP. Use an explicit conditional interpretation or HOLD where an important point remains uncertain.
4. Deliver one integrated result of the appropriate scope. It can explain the work, propose a revised chapter or manuscript, or recommend preserving current text. Include the shared CP, findings and boundaries, role contributions, model and data verification, surviving differences, and the integrated narrative. Use the findings and practical impact to decide whether further work adds value. [Optional joint report](../assets/evaluation/committee-consensus.md)

## Keep the source and new version separate

Use the report for a consultation. For an explicitly authorized revision, verify the joint conclusion, permission scope, source version and new destination before the integration step. Material errors or unresolved evidence that the proposed text relies on require correction, verification, or a narrower claim. Use the complete committee result to write a new version. Open the destination exclusively and preserve the original and research evidence. Verify equations, figures, tables, quotations and cross-references after rendering, and link to the version in the handoff.

```sh
python scripts/committee_review.py plan --source draft.docx --out committee.json
python scripts/committee_review.py check committee.json
python scripts/committee_review.py check committee.json --for-write draft-revised.docx
```

Use `--evidence FILE` for each supporting artifact. Use `--mode ROLE_PASSES` for shared-runtime role work. Record each role's actual run and reply SHA-256 and bind the final joint report to all seven responses. Keep source evidence, the final report and permission records in the authorized workspace. The last command checks the retained authorization and that the output path is vacant. It performs verification only. Formal submission, research changes, and another assessment depend on separate author instructions.
