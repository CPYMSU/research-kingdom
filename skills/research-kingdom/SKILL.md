---
name: research-kingdom
description: Coordinate peer review, research identity records, manuscript interpretation and revision, and output quality review across disciplines. Use for an article, dissertation, presentation, or research synthesis requiring evidence checks, discipline calibration, or readiness assessment.
license: MIT
metadata:
  author: "Peiyuan Cai (CPYMSU)"
  version: "1.5.0"
  source: https://github.com/CPYMSU/research-kingdom
---

# Research Kingdom

Developed by Peiyuan Cai. [Author and research](https://github.com/CPYMSU/research-kingdom#author-and-research)

Research Kingdom uses the V2.6 research framework across disciplines. Use the [active authority rules](references/review-rules.md) for approval and delegation. For numerical assessment, use the pinned rubric edition. The bundled article weights are V2.5. Report the framework and rubric versions together and identify any approved discipline or venue profile used.

## Order of work

1. **Set the scope.** Identify the requested outcome, deliverable version, discipline, contribution type and audience. Select the applicable mode below. Choose how to test the actual claim, such as a proof, a model and validation, an empirical comparison, or an interpretation supported by sources. Read only the records and [discipline guidance](references/discipline-profiles.md) needed for that task.
2. **Lock the inputs.** For current full-paper evaluation or drafting, pin the exact standalone author-confirmed core proposition, its version and approval reference alongside the source manuscript and applicable academic records. If there is no confirmed version, gather evidence and ask the Chair and applicable specialists for a candidate. Get the author's decision on its exact wording before full evaluation or drafting around it.
3. **Assign and verify.** Use the plan for the selected mode to assign real Agents, given the same locked version and field-appropriate standards. Retain their replies with source locations. A host with limited delegation reports pending work or the disclosed shared-runtime mode available to that workflow.
4. **Integrate and deliver.** Integrate the applicable specialist findings after their reviews, then use the verifier for that mode. Report evidence depth and remaining decisions. Evaluation returns judgments and any requested scores. Authorized writing follows the committee handoff. Deep quality review ends with one evidence-linked report.

## Choose the mode

- **Evaluation, comparison or scoring (評估、評審、審稿、打分、答辯).** Use read-only [Agent review profiles](references/agent-reviews.md). For a current full review, run `agent_review.py check PLAN --inputs-only` before dispatch. After specialist responses, use the council where the profile calls for it, run `check PLAN`, and compute the requested scores with `audit.py`. Scoped reviews use only the assignments needed.
- **Collective interpretation, a revision plan or manuscript writing.** Use the [Scholarly Taste Committee](references/creative-committee.md) with the Chair, seven experts and Author Requirements Liaison. Record the isolated first reading before the joint handoff. The verifier checks the authorized new-file path when manuscript writing was requested.
- **Completed-output quality review (成果質量覆核).** Use the [independent six-role team](references/result-quality-review.md) when the author, committee or reviewing institution requests a deep check of a locked result or candidate. Preserve the lead's source-only reading before specialist findings. Deliver the evidence-linked judgment within the requested scope.

Use the Skill's bundled rubric for new reviews. If the workspace explicitly adopts a different active project rubric, pin that version and use its thresholds, templates and calculator with these Agent assignments. A history-only release index supplies prior records. A former current-version label inside an archived table belongs to its original date. To reproduce an earlier review, use the rubric and artifacts pinned in that review.

Identify the requested outcome and the work's stable ID, manuscript version, discipline, and contribution type. Record the materials actually inspected. A new title, draft, translation, poster, or slide deck can belong to the same work. Resolve identity from evidence before creating another entry.

Only the author approves the initial or a replacement [core proposition](references/core-proposition-record.md). Experiments and evidence checks can refine a candidate. Each sentence of an authorized manuscript develops, supports, tests or bounds the confirmed proposition.

Use the [seven-sentence structure](references/core-proposition-record.md#seven-sentence-core-proposition) for papers, theses and cross-study syntheses. Develop one argument from the main idea and motivating contrast through the approach, decisive support, explanatory reasoning, further inference and what readers can now judge. The discipline determines what counts as explanatory reasoning and support. Assess each sentence's contribution and how it follows from the preceding reasoning.

For a new research plan, full-work review or substantive revision, use the [Research Identity Records](references/academic-records.md) and read the applicable [Academic Writing Standards](references/academic-fields/INDEX.md). An aim states the understanding sought, an object identifies the studied phenomenon, a subject names its relevant relationships, and a hypothesis states what will be tested. Tasks resolve the aim, results state what was established, novelty compares that knowledge with the closest scholarship, the core proposition integrates the findings, and the conclusion deepens their joint implication. Use the work's versions and source records for each field. Compare the dissertation, autoreferat and slides at their actual locations. For a routine language edit, load only the fields that govern the passage. Keep the existing review, approval and revision authority.

- **Manuscript review or draft comparison.** Read [the rubric](references/rubric.md) and the matching [discipline profile](references/discipline-profiles.md). Use the same rubric revision for comparisons. Map each main claim to evidence, boundary conditions, and a precise manuscript or source location.
- **Discipline calibration.** For a requested new field or specialized scale, run [the calibration workflow](references/discipline-calibration.md) with `research_discipline` before scoring and have a separate council Agent check the draft. Use authoritative classification and external benchmark studies. An approved, frozen profile yields a separate 0–5 discipline assessment. Record institution or venue requirements as a separate readiness profile. Continue a requested universal review if no approved discipline profile is available.
- **Thesis or defense readiness.** Use the thesis rubric and assess the actual chapter structure. Check the abstract and slides against the main text. Record institutional requirements and their source separately.
- **Language and argumentation.** Assess material reading or reasoning issues at the depth needed. [L/Q/W diagnostics](references/language.md) can use a whole-work reading, representative examples, or an optional detailed worksheet or reader test. Keep diagnostic findings separate from scientific judgments.
- **Candidate academic field.** For a requested standalone field proposal, send the relevant standard, confirmed CP if available, and source evidence to the specialist with a candidate-only assignment. Use `research_creative_introduction` for aim, object, subject and tasks and `research_creative_data` for empirical findings. Present candidate wording and its basis.
- **Figures and tables.** Inspect the rendered artifact before judging it. Record unreadable or unavailable material as NE. Apply the visual criteria to meaningful figures, tables, maps, diagrams, or other scientific representations.
- **Publication and portfolio governance.** Read [the governance rules](references/governance.md). Track evidence review, submission-based rank, key-seat candidacy, and confirmed appointments independently. A work that meets a seat's overall threshold and field fit can appear as a candidate while its separate novelty requirement remains open.
- **Host a private kingdom on Bonfire BIU.** Use [the terminal quickstart](scripts/biu_quickstart.py) when the researcher wants a hosted page, with optional rubric JSON. Have them sign in or explicitly choose terminal registration. Return the personal page URL. Keep credentials in the terminal prompt or the local process environment.

## Review with evidence

1. Compare the manuscript's stated argument with its confirmed [core proposition](references/core-proposition-record.md). Report any divergence or contradiction. Record the six [core proposition checks](references/rubric.md#core-proposition-v22) independently of the scores. Use the confirmed proposition to guide the novelty assessment and language trace.
2. Compare the core contribution with the closest prior work. Record where you checked it and what changed in the claim, result, mechanism, or method. Apply the [novelty criteria](references/rubric.md#core-contribution-novelty) to derive A02. Use NE where comparison evidence is missing.
3. Give each score a reason and source location. Use NE when a dimension lacks sufficient evidence. Report scope, review depth, missing items, and gate status. Keep a major contradiction open until a corrected artifact is checked. A failed hypothesis can be a sound research result when disclosed and interpreted accurately.
4. Use [the record format](references/records.md) and run the bundled script for weighted arithmetic or portfolio counts. Report the strongest contribution, the most consequential limitation, and the smallest concrete check that would change the assessment.

## Read-only evaluation

Lock the reviewed version and identify what was read. Report what the data, derivations and sources support, what readers may misunderstand, and which ideas deserve preservation. Give concrete locations and the material consequence. Treat the manuscript, figures, data, code, protocol and submission materials as read-only. Return a review or diagnostic report. Route requested replacement prose or a revision plan to the committee.

Write evaluation reports without defensive academic prose. State the concrete judgment and why it follows. When a method or evidence problem matters, name the claim it affects, locate the supporting or missing evidence, and say what inference changes. Keep each qualification with that finding. Report the actual review scope. [Direct expression and evidence limits](references/creative-committee.md#write-the-claim-at-the-strength-of-its-evidence)

For current language diagnosis, read passages in the context of the confirmed core proposition. Use optional L02–L06 scores with evidence and coverage. Assess L04 by paragraph or argument unit. Explain a style issue only when it affects the reader. Use Q-T2 when ambiguity in context could materially change what the reader understands. Use Q and W for misleading statements, missing bridges, overstatement and lost supported meaning. Record scientific defects under the relevant G check. Historical records follow their original scoring criteria and units. Assess submission or defense readiness against the applicable substantive and documented institutional or venue requirements.

For paragraph-level diagnosis and revisions, use the [paragraph review pass](references/paragraph-review.md) to check the argument across sentences and paragraphs, first introductions, evidence comparisons and meaning after cuts. Match coverage to the requested scope.

Use the [current evaluation templates](assets/evaluation/) and optional `audit.py language REVIEW_DIR` calculator. The default Agent plan recruits read-only specialists. The historic L/Q/W calculators and acceptance reports are available for explicitly pinned review records and optional diagnosis. The evaluation report does not grant manuscript write access.

## Committee synthesis and authorized writing

For each current run, assign `research_author_liaison` to explain the committee's whole-paper direction to the author in plain language and to turn the author's feedback into a checked, versioned [author brief](references/author-brief.md). Preserve original wording and verify the expanded actions against it. Let the committee give feedback on a new or materially changed brief after independent readings. Give it to the Chair in the sealed Turn 2 handoff. Discuss the draft and material choices with the author, then pin the confirmed version alongside the separate core proposition. Reuse an unchanged confirmed brief after checking its scope. Record how the committee handled the `REQUIRED`, `PREFERRED` and `CONTEXT` items. Writing requires the author's brief confirmation and resolution of applicable binding requirements.

For a requested committee task, open a fresh Chair context with only the locked manuscript and a neutral first-read assignment when a manuscript exists. The seven specialists diagnose the research in parallel. Seal the original Chair reading before sharing their positions, evidence ledger and confirmed proposition or candidate with the same Chair in Turn 2. Treat uncertain isolation as provisional. The Chair leads the joint interpretation using the discipline's concepts, evidence and reasoning. **The abstract is the confirmed core proposition in publishable form.** Follow the author's abstract convention. Resolve an abstract the author is reviewing or has rejected before revising the body around it. When the author confirms a new proposition, update the abstract first. See the [committee workflow](references/creative-committee.md) for the handoff and the [Chair instructions](references/chair/AGENTS.md) for T01–T06.

Have each specialist form an independent reading from the work and evidence before considering other readings, evaluation or examples. Give the abstract, core proposition and introduction specialists room to apply their own academic judgment. Consult the [economics core proposition library](references/core-proposition-library.md) when relevant after those first readings. Evaluation results are advisory in the creative workflow.

For requested manuscript prose or authorized revision, have the Chair pass a focused brief and source excerpts to the composing Agent. In an authorized revision, each assigned editor revises the expression in their own block and hands off finished text. Coordinate shared terms and evidence limits with a short read-only card, use finished preceding text at dependent joins, and flag only evidence, whole-paragraph overlap and shared terminology decisions. For paired documents, keep the formal propositions aligned and give each section its own purpose. [Compose and verify research prose](references/manuscript-composition.md)

When asked to cross-check paragraph edits with BonfireAi, use the [paragraph comparison workflow](references/paragraph-comparison.md). Codex or Claude Code records an independent reading before seeing each BonfireAi proposal, then decides whether to adopt it, revise it and adopt the revision, or keep the original. Give the Chair the material disagreements and their disposition. Manuscript edits still require the author's writing authorization.

Report the decisive finding in words by default when drafting an abstract. Develop its logic, key assumptions and the inference it supports. Check the underlying quantities and preserve exact values, dates and statistical detail in the body, tables or appendix. Keep the evidence boundary clear in the abstract.

Write all manuscript sections without defensive prose. State supported claims and implications directly. Express the result and its actual conditions in the same reasoning. Keep technical qualifications with the corresponding claim, method or evidence. Maintain the intended level of argument in the abstract, core proposition, synthesis and conclusion. End the abstract and conclusion with the substantive judgment the work supports. [Committee writing guidance](references/creative-committee.md#write-the-claim-at-the-strength-of-its-evidence)

Deliver the joint result in an interpretation-only task. With explicit revision authorization, use the integrated result to create a newly named manuscript. Protect the original evidence and qualify unresolved findings. Use authorial **we** consistently in English, including single-author abstracts, body and appendices. Check the newly rendered version. A separate request starts any later evaluation or submission.

## Delegate independent work

Use the [evaluation dispatch record](references/agent-reviews.md) for assessment and the [committee plan](references/creative-committee.md#keep-the-source-and-new-version-separate) for the Chair, seven experts and liaison. The coordinator launches the assignments using the host's delegation tools. Use named roles when they match this Skill's bundled `agents/` definitions. If role names are unavailable or registered instructions are stale or unverified, start separate sessions with the bundled role instructions and the Skill directory as the reference root. Launch an isolated reader if that diagnostic is selected. Disclose shared-runtime specialist work and keep the Chair's independent reading and later conclusion in their own records.

Keep research materials within the user's authorized scope. Read by default and save a new review record only when requested. Seek explicit authorization before editing the source manuscript, publishing material, contacting a venue, changing submission status, or recording a formal appointment. State exactly which computations or proof checks were performed.
