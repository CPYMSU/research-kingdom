---
name: mk-research-synthesis
description: Find shared theories across studies, reconcile mathematical models and contradictory findings, design isolated theory tests, and plan a thesis or monograph. Use for MK portfolios, 跨论文共同理论、科研成果整合、数学模型统一、系统理论盲测、学位论文或专著规划. Standalone or invoked by Research Kingdom.
---

# MK Research Synthesis

Work in the researcher's language. A successful synthesis gives a person familiar with every paper a new, testable inference. Preserve source texts and dissent. Work in a fresh private directory outside the checkout. Distinguish assessment, planning and authorized computation. Never infer permission to change a manuscript, grade, approve or publish.

1. Set scope and version. Select relevant profiles from agents/*.toml. Give each permitted worker its developer_instructions, bounded inputs, output path and test. Use fresh independent contexts where available and permitted. Record actual runs and disclose shared-context work. Never count a simulated reader. No global agent installation is needed.
2. knowledge_architect and evidence_auditor lock evidence before any target theory is disclosed. Use [evidence and synthesis](references/discovery.md) and the portfolio example. Split papers into findings. Preserve every source restriction, negative result and repeated witness.
3. scientific_synthesizer and rival_theorist first infer mechanisms independently. Run scripts/synthesis.py discover, then compare their proposals with the graph. contradiction_analyst and system_theorist examine tensions, feedback and the result of removing each witness. Draft a joint claim, its strongest rival and an observation that decides between them. Without a joint gain return the narrower findings and the next missing study.
4. mathematical_integrator follows [model checks](references/models.md). Only explicitly compatible conditional algebra may be carried forward. Run scripts/theory.py on the filled theory record. Keep any hold visible. Use [handoffs and commands](references/replay.md) for $mk-research-compute and $mk-academic-figure. Neither is required to start.
5. For whole-theory tests follow [the isolation protocol](references/blind.md). Send only the short reader brief and a single reviewed packet to each fresh blind_reviewer. Never give them this skill, private run, source paths or prior context. Use a separate custodian for unseen outcomes. If isolation is unavailable, report pending. Keep discovery, internal checks and external confirmation distinct.
6. research_planner orders open tests. monograph_architect returns the proof map and reading order separately. Send the report to $research-kingdom if requested. Use its thesis or monograph route for final joins and fresh whole-manuscript readings. Do not recursively invoke synthesis on unchanged inputs.

Return the joint proposition and what each paper alone cannot establish, strongest competing explanation, necessary assumptions, retained and excluded findings, incompatible models, evidence and code versions, actual reader status, prediction errors, unresolved gaps and the next decisive study. Separate candidate inference from author-approved wording. No automatic clearance.

Quick start from this folder with Python 3.10+ and the standard library.

```sh
python scripts/synthesis.py discover examples/portfolio.json /tmp/new-synthesis-run
python -m unittest discover -s tests -v
```

The [worked example](references/replay.md) is fictional and deliberately includes a blocked path.
