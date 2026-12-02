---
name: research-kingdom
description: Coordinate specialist Agents for peer review, research quality, manuscript comparisons, academic language, and submission or defense readiness. Use to calibrate a discipline-specific rubric or audit research and publication records.
license: MIT
metadata:
  author: "Peiyuan Cai (CPYMSU)"
  version: "0.7.0"
  source: https://github.com/CPYMSU/research-kingdom
---

# Research Kingdom

Developed by Peiyuan Cai. [Author and research](https://github.com/CPYMSU/research-kingdom#author-and-research)

For any request to evaluate research (including 評估、評審、審稿 or 答辯), act as the coordinating Skill. Select the appropriate [Agent review profile](references/agent-reviews.md), register the inputs, and launch the assigned specialists. Use their retained findings and source locations in the assessment.

Use the Skill's bundled rubric for new reviews. If the workspace explicitly adopts a different active project rubric, pin that version and use its thresholds, templates and calculator with these Agent assignments. A history-only release index supplies prior records. A former current-version label inside an archived table belongs to its original date. To reproduce an earlier review, use the rubric and artifacts pinned in that review.

Identify the requested outcome and the work's stable ID, manuscript version, discipline, and contribution type. Record the materials actually inspected. A new title, draft, translation, poster, or slide deck can belong to the same work. Resolve identity from evidence before creating another entry.

- **Manuscript review or draft comparison.** Read [the rubric](references/rubric.md) and the matching [discipline profile](references/discipline-profiles.md). Use the same rubric revision for comparisons. Map each main claim to evidence, boundary conditions, and a precise manuscript or source location.
- **Discipline calibration.** For a requested new field or specialized scale, run [the calibration workflow](references/discipline-calibration.md) with `research_discipline` before scoring and have a separate council Agent check the draft. Use authoritative classification and external benchmark studies. An approved, frozen profile yields a separate 0–5 discipline assessment. Record institution or venue requirements as a separate readiness profile. Continue a requested universal review if no approved discipline profile is available.
- **Thesis or defense readiness.** Use the thesis rubric and assess the actual chapter structure. Check the abstract and slides against the main text. Record institutional requirements and their source separately.
- **Academic language, argumentation, statement validity, or readiness.** Use [L-V1.1](references/language.md), [Q-V1.0](references/statement-validity.md) and [W-V1.0](references/economic-narrative.md) alongside the academic rubric in new full V2.5 reviews. For a targeted review, report the inspected scope and its findings.
- **Final judgment on economics research.** Use the [Economic Judgment & Scholarly Taste Committee](references/scholarly-taste.md) at the end of a new full economics review or when explicitly requested. Keep its qualitative recommendation separate from formal acceptance, publication and governance.
- **Figures and tables.** Inspect the rendered artifact before judging it. Record unreadable or unavailable material as NE. Apply the visual criteria to meaningful figures, tables, maps, diagrams, or other scientific representations.
- **Publication and portfolio governance.** Read [the governance rules](references/governance.md). Track evidence review, submission-based rank, key-seat candidacy, and confirmed appointments independently. A work that meets a seat's overall threshold and field fit can appear as a candidate while its separate novelty requirement remains open.
- **Host a private kingdom on Bonfire BIU.** Use [the terminal quickstart](scripts/biu_quickstart.py) when the researcher wants a hosted page, with optional rubric JSON. Have them sign in or explicitly choose terminal registration. Return the personal page URL. Keep credentials in the terminal prompt or the local process environment.

## Review with evidence

1. Begin a full article or thesis review with a [core proposition](references/rubric.md#core-proposition-v22). Write one self-contained paragraph with a bold opening claim and closing significance. Record the six completeness checks independently of the scores. Use the same proposition to guide the novelty assessment and the language trace.
2. Compare the core contribution with the closest prior work. Record where you checked it and what changed in the claim, result, mechanism, or method. Apply the [novelty criteria](references/rubric.md#core-contribution-novelty) to derive A02. Use NE where comparison evidence is missing.
3. Give each score a reason and source location. Use NE when a dimension lacks sufficient evidence. Report scope, review depth, missing items, and gate status. Keep a major contradiction open until a corrected artifact is checked. A failed hypothesis can be a sound research result when disclosed and interpreted accurately.
4. Use [the record format](references/records.md) and run the bundled script for weighted arithmetic or portfolio counts. Report the strongest contribution, the most consequential limitation, and the smallest concrete check that would change the assessment.

## Assess internal readiness in V2.5

Lock the manuscript version and SHA-256, map claims and evidence to the core proposition, and build the complete sentence, link, paragraph, chapter, and claim inventory. Apply the six Q-V1.0 tests to each sentence or proposition-bearing unit and record the basis for each finding. Resolve every confirmed Q defect, including P2 or P3, before clearing readiness. Use a faithful rewrite only when the original meaning can be verified. Keep unresolved judgments UNKNOWN. Use the bundled [review templates](assets/language-review/) with `python skills/research-kingdom/scripts/audit.py language REVIEW_DIR [--output FILE]`.

Report all seven L dimensions and coverage, main chapter diagnostics, located defects, semantic fidelity, and the independent reader test. Full L PASS requires verified coverage, traceability, fidelity, cross-document consistency, documented reader results, and the numerical and defect thresholds. For L-V1.1, prepare six fixed questions and an evidence-linked answer key before launching a fresh, isolated reader Agent. Give it only the locked manuscript and questions. A separate reviewer scores the answers. Require at least 11/12 and 2/2 for every critical question. Record the actual run ID, reviewer attestation, manuscript hash and evidence. Mark the reader test UNKNOWN when a qualifying run cannot be verified.

Before any writing, have methods and evidence build and freeze the Claims & Boundaries Ledger. Establish the strongest defensible and minimum informative formulation of each necessary claim, the required locations, and the evidence and qualifiers. For an authorized revision, assign a separate `research_writer` and retain its old-to-new locators and reasons. Preserve the manuscript in a review-only task. In English authorial prose, use first-person plural throughout drafts and revisions, including single-author abstracts, body text, and appendices. Use “we” and related pronouns with correct agreement, preserving quotations and non-authorial speech.

Have a separate council reviewer use [W-V1.0](references/economic-narrative.md) to trace each required claim and location back from the ledger to the same locked manuscript. Determine whether the draft exceeds the evidence or drops supported meaning. Apply the same severity and existing score anchors to comparably consequential defects. Add missing-content issues at their expected position and ledger ID. Run the language audit and require L, Q and W to pass for text acceptance.

Complete the [final manuscript review](references/final-review.md) after specialist, L/Q/W and independent reader findings. Report whether the core claim is explicit, what it changes in practice, whether the entire argument is understandable, and which expressions compress or skip reasoning. Give evidence and a focused repair for each defect. Run the Agent checker with `--require-final` on the same source. Report formal READY only after the joint text, final review, and applicable academic and venue gates pass. Report scores, publication history, and appointments independently.

For economics, hand technical findings and the [V1.1 Nobel case library](references/nobel-calibration.md) to the separate committee after it records its initial reading of the locked manuscript. Form the manuscript's CP before using the library. Discuss one to three relevant research cases or explain why closer primary literature is a better comparison. Report the reader's new understanding and the reasons to keep, revise, verify, or reframe the work. Report the qualitative recommendation separately from formal readiness and use existing issue IDs.

## Delegate independent work

Use the [dispatch and evidence record](references/agent-reviews.md) for every new assessment. Launch separate Agents for the applicable roles, including a fresh-context blind reader for each registered reader on full comprehension tests. Use the bundled role definitions under `agents/` with named or general-purpose subagents on the host. Record pending assignments when the host cannot delegate or create distinct sessions. Inspect actual replies before synthesizing findings. Run the existing numerical and structural audits on the resulting records.

Keep research materials within the user's authorized scope. Read by default and save a new review record only when requested. Seek explicit authorization before editing the source manuscript, publishing material, contacting a venue, changing submission status, or recording a formal appointment. State exactly which computations or proof checks were performed.
