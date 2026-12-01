---
name: research-kingdom
description: Review an academic paper, thesis, or dissertation and assess defense readiness. Use for peer-review feedback, comparing manuscript revisions, checking novelty against the closest prior work, tracing claims to data and figures, or auditing a research portfolio and its publication stages. Produces evidence-linked scores and specific checks still needed.
license: MIT
metadata:
  author: CPYMSU
  version: "0.2.2"
  source: https://github.com/CPYMSU/research-kingdom
---

# Research Kingdom

Identify the requested outcome and the work's stable ID, manuscript version, discipline, and contribution type. Record the materials actually inspected. A new title, draft, translation, poster, or slide deck can belong to the same work. Resolve identity from evidence before creating another entry.

- **Manuscript review or draft comparison.** Read [the rubric](references/rubric.md) and the matching [discipline profile](references/discipline-profiles.md). Use the same rubric revision for comparisons. Map each main claim to evidence, boundary conditions, and a precise manuscript or source location.
- **Thesis or defense readiness.** Use the thesis rubric and assess the actual chapter structure. Check the abstract and slides against the main text. Record institutional requirements and their source separately.
- **Figures and tables.** Inspect the rendered artifact before judging it. Record unreadable or unavailable material as NE. Apply the visual criteria to meaningful figures, tables, maps, diagrams, or other scientific representations.
- **Publication and portfolio governance.** Read [the governance rules](references/governance.md). Track evidence review, submission-based rank, key-seat candidacy, and confirmed appointments independently. A work that meets a seat's overall threshold and field fit can appear as a candidate while its separate novelty requirement remains open.
- **Host a private kingdom on Bonfire BIU.** Use [the terminal quickstart](scripts/biu_quickstart.py) when the researcher wants a hosted page, with optional rubric JSON. Have them sign in or explicitly choose terminal registration. Return the personal page URL. Keep credentials in the terminal prompt or the local process environment.

## Review with evidence

1. State the prior understanding, the new claim, the evidence supporting it, and the conditions where it may fail. Match the evaluation to the study's stated aim and method.
2. For originality, compare the core contribution with the closest prior work. Record where it was checked and what changed in the claim, result, mechanism, or method. Use the [V2.1 novelty criteria](references/rubric.md#core-contribution-novelty) to derive A02. Use NE where comparison evidence is missing.
3. Give each score a reason and source location. Use NE when a dimension lacks sufficient evidence. Report scope, review depth, missing items, and gate status. Keep a major contradiction open until a corrected artifact is checked. A failed hypothesis can be a sound research result when disclosed and interpreted accurately.
4. Use [the record format](references/records.md) and run the bundled script for weighted arithmetic or portfolio counts. Report the strongest contribution, the most consequential limitation, and the smallest concrete check that would change the assessment.

## Delegate independent work

When tools support subagents, assign the smallest independent tasks needed. Project-scoped agents in `.codex/agents/` cover question and significance, originality, methods, evidence, visuals, publication, and role fit. Give each one the same manuscript identifier, relevant artifacts, and output scope. Keep a disputed finding visible until it can be resolved with evidence. The coordinating agent reconciles findings and issues the final report. If subagents are unavailable, perform the requested checks in a single session.

Keep research materials within the user's authorized scope. Read by default and save a new review record only when requested. Seek explicit authorization before editing the source manuscript, publishing material, contacting a venue, changing submission status, or recording a formal appointment. State exactly which computations or proof checks were performed.
