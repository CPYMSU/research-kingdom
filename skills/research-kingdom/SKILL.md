---
name: research-kingdom
description: Review academic papers and theses for research quality, language, argumentation, statement validity, and submission or defense readiness. Use for peer review, core propositions, draft comparisons, novelty and evidence checks, or auditing portfolio and publication records.
license: MIT
metadata:
  author: CPYMSU
  version: "0.2.6"
  source: https://github.com/CPYMSU/research-kingdom
---

# Research Kingdom

Identify the requested outcome and the work's stable ID, manuscript version, discipline, and contribution type. Record the materials actually inspected. A new title, draft, translation, poster, or slide deck can belong to the same work. Resolve identity from evidence before creating another entry.

- **Manuscript review or draft comparison.** Read [the rubric](references/rubric.md) and the matching [discipline profile](references/discipline-profiles.md). Use the same rubric revision for comparisons. Map each main claim to evidence, boundary conditions, and a precise manuscript or source location.
- **Thesis or defense readiness.** Use the thesis rubric and assess the actual chapter structure. Check the abstract and slides against the main text. Record institutional requirements and their source separately.
- **Academic language, argumentation, statement validity, or readiness.** Read [the L-V1.0 workflow](references/language.md) and [the Q-V1.0 statement validity rules](references/statement-validity.md). Apply both alongside the academic rubric for a full V2.4 review. For an excerpt or a targeted review, report the inspected scope and the findings it supports.
- **Figures and tables.** Inspect the rendered artifact before judging it. Record unreadable or unavailable material as NE. Apply the visual criteria to meaningful figures, tables, maps, diagrams, or other scientific representations.
- **Publication and portfolio governance.** Read [the governance rules](references/governance.md). Track evidence review, submission-based rank, key-seat candidacy, and confirmed appointments independently. A work that meets a seat's overall threshold and field fit can appear as a candidate while its separate novelty requirement remains open.
- **Host a private kingdom on Bonfire BIU.** Use [the terminal quickstart](scripts/biu_quickstart.py) when the researcher wants a hosted page, with optional rubric JSON. Have them sign in or explicitly choose terminal registration. Return the personal page URL. Keep credentials in the terminal prompt or the local process environment.

## Review with evidence

1. Begin a full article or thesis review with a [core proposition](references/rubric.md#core-proposition-v22). Write one self-contained paragraph with a bold opening claim and closing significance. Record the six completeness checks independently of the scores. Use the same proposition to guide the novelty assessment and the language trace.
2. Compare the core contribution with the closest prior work. Record where you checked it and what changed in the claim, result, mechanism, or method. Apply the [novelty criteria](references/rubric.md#core-contribution-novelty) to derive A02. Use NE where comparison evidence is missing.
3. Give each score a reason and source location. Use NE when a dimension lacks sufficient evidence. Report scope, review depth, missing items, and gate status. Keep a major contradiction open until a corrected artifact is checked. A failed hypothesis can be a sound research result when disclosed and interpreted accurately.
4. Use [the record format](references/records.md) and run the bundled script for weighted arithmetic or portfolio counts. Report the strongest contribution, the most consequential limitation, and the smallest concrete check that would change the assessment.

## Assess internal readiness in V2.4

Lock the manuscript version and SHA-256, map claims and evidence to the core proposition, and build the complete sentence, link, paragraph, chapter, and claim inventory. Apply the six Q-V1.0 tests to each sentence or proposition-bearing unit and record the basis for each finding. Resolve every confirmed Q defect, including P2 or P3, before clearing readiness. Use a faithful rewrite only when the original meaning can be verified. Keep unresolved judgments UNKNOWN. Use the bundled [review templates](assets/language-review/) with `python skills/research-kingdom/scripts/audit.py language REVIEW_DIR [--output FILE]`.

Report all seven L-V1.0 dimensions and coverage, main chapter diagnostics, located defects, semantic fidelity, and the reader test. Full L PASS requires verified coverage, traceability, fidelity, cross-document consistency, an actual independent human reader test, and the numerical and defect thresholds. AI reader exercises leave the human test UNKNOWN. Use the audit to check arithmetic and recorded structure. Report Q, L and their combined language readiness, plus the independent academic gates, scores, submission status, and appointment decisions. Give an internal READY or finalization recommendation only after Q, L, and all applicable academic checks pass. Escalate underlying research defects to the relevant academic gates.

## Delegate independent work

When tools support subagents, assign the smallest independent tasks needed. Use `research_language` to lead the L-V1.0 and Q-V1.0 checks and collect findings from the question, originality, methods, evidence, and visuals agents. The publication agent verifies the documented status and version. The council reconciles readiness and governance findings. Give agents the same work ID, manuscript version, SHA-256, and assigned artifacts and scope. Keep disputed findings visible until evidence settles them. If subagents are unavailable, perform the requested checks in a single session.

Keep research materials within the user's authorized scope. Read by default and save a new review record only when requested. Seek explicit authorization before editing the source manuscript, publishing material, contacting a venue, changing submission status, or recording a formal appointment. State exactly which computations or proof checks were performed.
