---
name: research-kingdom
description: Coordinate peer review, research identity records, manuscript interpretation and revision, and output quality review across disciplines. Use for an article, dissertation, presentation, or research synthesis requiring evidence checks, discipline calibration, or readiness assessment.
license: MIT
metadata:
  author: "Peiyuan Cai (CPYMSU)"
  version: "1.8.0"
  source: https://github.com/CPYMSU/research-kingdom
---

# Research Kingdom

Developed by Peiyuan Cai. [Author and research](https://github.com/CPYMSU/research-kingdom#author-and-research)

Research Kingdom uses the V2.6 research framework across disciplines. Follow the [active authority rules](references/review-rules.md). For current full-paper scores use [Three-Institute Review](references/three-institutes.md). V2.5 weighted records remain available for pinned historical review and governance uses.

The [three institutes](references/three-institutes.md) answer distinct questions. The Institute of Scientific Assessment judges the reliability of the research. The Institute of Economic Thought & Scholarly Taste develops and judges the reasoning and its expression. The Institute of Research Advancement judges what established findings add to knowledge. The author retains final authority over the research direction, approved proposition and manuscript. The [personnel registry](references/personnel-registry.json) supplies fictional AI role identities alongside the existing technical Agent IDs.

## Order of work

1. **Set the scope.** Identify the requested outcome, deliverable version, discipline, contribution type and audience. Select the applicable mode below. Choose how to test the actual claim, such as a proof, a model and validation, an empirical comparison, or an interpretation supported by sources. Read only the records and [discipline guidance](references/discipline-profiles.md) needed for that task.
2. **Lock the inputs.** For current full-paper evaluation or drafting, pin the exact standalone author-confirmed core proposition, its version and approval reference alongside the source manuscript and applicable academic records. If there is no confirmed version, gather evidence and ask the Chair and applicable specialists for a candidate. Get the author's decision on its exact wording before full evaluation or drafting around it.
3. **Assign and verify.** Start each scoring lead in a fresh context with the locked manuscript alone. Freeze independent readings before bringing in the evidence-led specialist interpretations and approved proposition. Confirm actual Agent work and record missing assignments accurately.
4. **Integrate and deliver.** Move from specific evidence through the reasoning to the work's contribution. In current scored reviews only the authorized institute leads give whole-work judgments and scores after primary-source comparisons. For authorized revision, bind the [revision-opinions file](references/revision-opinions.md), make the adopted changes and verify the new draft.

## Choose the mode

- **Comprehensive Three-Institute Review (三院綜合評估).** Use the [three-institute workflow](references/three-institutes.md) for a current overall numeric review or a request for all three perspectives. Each lead compares closest and field-leading primary research, gives an independent report and score or NE, and seals it before exchange. Show each score and the available equal-weight average. Hold the grade for material scientific defects or unresolved questions. The Taste Institute participates in this review through the read-only committee. Manuscript writing requires separate authorization.
- **Evaluation, comparison or scoring (評估、評審、審稿、打分、答辯).** Use read-only [Agent review profiles](references/agent-reviews.md) for evidence-led interpretations. Prepare current academic workflows with `agent_review.py plan --interpretation-only`, and use `check PLAN --inputs-only` before dispatch for a full paper. Scoped reviews use the relevant roles. An explicitly requested single-institute score belongs to its lead; only pinned historical reviews use the previous weighted scoring procedure.
- **Collective interpretation, a revision plan or manuscript writing.** Use the [Scholarly Taste Committee](references/creative-committee.md) with the Chair, seven experts and Author Requirements Liaison. Record the isolated first reading before the joint handoff. The verifier checks the authorized new-file path when manuscript writing was requested.
- **Completed-output quality review (成果質量覆核).** Use the [independent six-role team](references/result-quality-review.md) when the author, committee or reviewing institution requests a deep check of a locked result or candidate. Preserve the lead's source-only reading before specialist findings. Deliver the evidence-linked judgment within the requested scope.

Use the [rubric](references/rubric.md) as an intellectual reference for current reviews. A historical replay uses its pinned rubric and source version. Keep documented governance and formal assessment rules in their separate records.

Identify the requested outcome and the work's stable ID, manuscript version, discipline, and contribution type. Record the materials actually inspected. A new title, draft, translation, poster, or slide deck can belong to the same work. Resolve identity from evidence before creating another entry.

Only the author approves the initial or a replacement [core proposition](references/core-proposition-record.md). Experiments and evidence checks can refine a candidate. Each sentence of an authorized manuscript develops, supports, tests or bounds the confirmed proposition.

Use the [seven-sentence structure](references/core-proposition-record.md#seven-sentence-core-proposition) for papers, theses and cross-study syntheses. Develop one argument from the main idea and motivating contrast through the approach, decisive support, explanatory reasoning, further inference and what readers can now judge. The discipline determines what counts as explanatory reasoning and support. Assess each sentence's contribution and how it follows from the preceding reasoning.

For a new research plan, full-work review or substantive revision, use the [Research Identity Records](references/academic-records.md) and read the applicable [Academic Writing Standards](references/academic-fields/INDEX.md). An aim states the understanding sought, an object identifies the studied phenomenon, a subject names its relevant relationships, and a hypothesis states what will be tested. Tasks resolve the aim, results state what was established, novelty compares that knowledge with the closest scholarship, the core proposition integrates the findings, and the conclusion deepens their joint implication. Use the work's versions and source records for each field. Compare the dissertation, autoreferat and slides at their actual locations. For a routine language edit, load only the fields that govern the passage. Keep the existing review, approval and revision authority.

- **Manuscript review or draft comparison.** Use the [rubric](references/rubric.md) as a guide and the matching [discipline profile](references/discipline-profiles.md) as field context. Map main claims to evidence, alternatives and conditions with exact locators. Apply equivalent evidence standards when comparing versions.
- **Discipline calibration.** Use `research_discipline` to build a source-backed [discipline profile](references/discipline-calibration.md) and a separate council to review it. Record institutional requirements separately. A profile supplies field context for the lead's judgment.
- **Thesis or defense readiness.** Use the thesis rubric and assess the actual chapter structure. Check the abstract and slides against the main text. Record institutional requirements and their source separately.
- **Language and argumentation.** Assess material reading or reasoning issues at the depth needed. [L/Q/W diagnostics](references/language.md) can use a whole-work reading, representative examples, or an optional detailed worksheet or reader test. Keep diagnostic findings separate from scientific judgments.
- **Candidate academic field.** For a requested standalone field proposal, send the relevant standard, confirmed CP if available, and source evidence to the specialist with a candidate-only assignment. Use `research_creative_introduction` for aim, object, subject and tasks and `research_creative_data` for empirical findings. Present candidate wording and its basis.
- **Figures and tables.** Inspect the rendered artifact before judging it. Record unreadable or unavailable material as NE. Apply the visual criteria to meaningful figures, tables, maps, diagrams, or other scientific representations.
- **Publication and portfolio governance.** Read [the governance rules](references/governance.md). Track evidence review, submission-based rank, key-seat candidacy, and confirmed appointments independently. A work that meets a seat's overall threshold and field fit can appear as a candidate while its separate novelty requirement remains open.
- **Host a private kingdom on Bonfire BIU.** Use [the terminal quickstart](scripts/biu_quickstart.py) when the researcher wants a hosted page, with optional rubric JSON. Have them sign in or explicitly choose terminal registration. Return the personal page URL. Keep credentials in the terminal prompt or the local process environment.

## Review with evidence

1. Recover what the manuscript claims from its actual writing and evidence. Compare that interpretation with the exact confirmed [core proposition](references/core-proposition-record.md). Record material divergences and the six [core proposition checks](references/rubric.md#core-proposition-v22).
2. Establish what the material result adds to the closest primary research. Record the located earlier claim, the new result, and what changes for a specific reader. Use the [novelty criteria](references/rubric.md#core-contribution-novelty) as discussion prompts.
3. Ask specialists for their own source-linked interpretations, including contrary evidence, conditions and unresolved alternatives. Institute leads reason from those findings and comparisons to a judgment of the whole work. They give a score only after explaining what the work establishes and what evidence limits its contribution.
4. Retain the lead's basis, scope and report with any score. Use [Three-Institute Review](references/three-institutes.md) to verify the three independent reports and calculate their equal-weight average. Report the science decision and actual depth of verification.

## Read-only evaluation

Lock the reviewed version and identify what was read. Report what the data, derivations and sources support, what readers may misunderstand, and which ideas deserve preservation. Give concrete locations and the material consequence. Treat the manuscript, figures, data, code, protocol and submission materials as read-only. Return a review or diagnostic report. Route requested replacement prose or a revision plan to the committee.

Write evaluation reports without defensive academic prose. State the concrete judgment and why it follows. When a method or evidence problem matters, name the claim it affects, locate the supporting or missing evidence, and say what inference changes. Keep each qualification with that finding. Report the actual review scope. [Direct expression and evidence limits](references/creative-committee.md#write-the-claim-at-the-strength-of-its-evidence)

For current language diagnosis, use L02–L06 as qualitative prompts in the context of the confirmed core proposition. Assess L04 by paragraph or argument unit. Use Q-T2 for ambiguity that materially changes understanding. Use Q and W to locate misleading claims, missing bridges and lost supported reasoning. Use the relevant G check for scientific errors. Historical records use their own diagnostic scores and units.

For paragraph-level diagnosis and revisions, use the [paragraph review pass](references/paragraph-review.md) to check the argument across sentences and paragraphs, first introductions, evidence comparisons and meaning after cuts. Match coverage to the requested scope.

Use the [evaluation templates](assets/evaluation/) for source-linked reports. Historical calculators remain available for pinned replays. Evaluation gives no authority to edit the manuscript.

## Committee synthesis and authorized writing

For each current run, assign `research_author_liaison` to explain the committee's whole-paper direction to the author in plain language and to turn the author's feedback into a checked, versioned [author brief](references/author-brief.md). Preserve original wording and verify the expanded actions against it. Let the committee give feedback on a new or materially changed brief after independent readings. Give it to the Chair in the sealed Turn 2 handoff. Discuss the draft and material choices with the author, then pin the confirmed version alongside the separate core proposition. Reuse an unchanged confirmed brief after checking its scope. Record how the committee handled the `REQUIRED`, `PREFERRED` and `CONTEXT` items. Writing requires the author's brief confirmation and resolution of applicable binding requirements.

For a requested committee task, open a fresh Chair context with only the locked manuscript and a neutral first-read assignment when a manuscript exists. The seven specialists diagnose the research in parallel. Seal the original Chair reading before sharing their positions, evidence ledger and confirmed proposition or candidate with the same Chair in Turn 2. Treat uncertain isolation as provisional. The Chair leads the joint interpretation using the discipline's concepts, evidence and reasoning. **The abstract is the confirmed core proposition in publishable form.** Follow the author's abstract convention. Resolve an abstract the author is reviewing or has rejected before revising the body around it. When the author confirms a new proposition, update the abstract first. See the [committee workflow](references/creative-committee.md) for the handoff and the [Chair instructions](references/chair/AGENTS.md) for T01–T06.

Ask the core specialist and Chair to build their own interpretation before revising prose. After the sealed handoff, capture in the existing joint report the strongest further inference or competing account they tested, the evidence that bears on it, and the judgment it changes. A comparison that confirms the original framing can show why that framing holds. Where evidence leaves a consequential distinction open, identify the smallest relevant check. Any proposal to change the approved proposition's scientific meaning follows its separate author-confirmation process.

Have each specialist form an independent reading from the work and evidence before considering other readings, evaluation or examples. Give the abstract, core proposition and introduction specialists room to apply their own academic judgment. Consult the [economics core proposition library](references/core-proposition-library.md) when relevant after those first readings. Evaluation results are advisory in the creative workflow.

For requested manuscript prose or authorized revision, have the Chair pass a focused brief and source excerpts to the composing Agent. For a revision, give each editor the pinned revision-opinions version and assigned item IDs before editing. Each editor revises their own block and reports where the adopted changes were made and checked. Coordinate shared terms and evidence limits with a short read-only card, use finished preceding text at dependent joins, and flag only evidence, whole-paragraph overlap and shared terminology decisions. For paired documents, keep the formal propositions aligned and give each section its own purpose. [Compose and verify research prose](references/manuscript-composition.md)

When asked to cross-check paragraph edits with BonfireAi, use the [paragraph comparison workflow](references/paragraph-comparison.md). Codex or Claude Code records an independent reading before seeing each BonfireAi proposal, then decides whether to adopt it, revise it and adopt the revision, or keep the original. Give the Chair the material disagreements and their disposition. Manuscript edits still require the author's writing authorization.

Report the decisive finding in words by default when drafting an abstract. Develop its logic, key assumptions and the inference it supports. Check the underlying quantities and preserve exact values, dates and statistical detail in the body, tables or appendix. Keep the evidence boundary clear in the abstract.

Write all manuscript sections without defensive prose. State supported claims and implications directly. Express the result and its actual conditions in the same reasoning. Keep technical qualifications with the corresponding claim, method or evidence. Maintain the intended level of argument in the abstract, core proposition, synthesis and conclusion. End the abstract and conclusion with the substantive judgment the work supports. [Committee writing guidance](references/creative-committee.md#write-the-claim-at-the-strength-of-its-evidence)

Deliver the joint result in an interpretation-only task. With explicit revision authorization, use the integrated result to create a newly named manuscript. Protect the original evidence and qualify unresolved findings. Use authorial **we** consistently in English, including single-author abstracts, body and appendices. Check the newly rendered version. A separate request starts any later evaluation or submission.

## Delegate independent work

Use the [evaluation dispatch record](references/agent-reviews.md) for assessment and the [committee plan](references/creative-committee.md#keep-the-source-and-new-version-separate) for the Chair, seven experts and liaison. The coordinator launches the assignments using the host's delegation tools. Use named roles when they match this Skill's bundled `agents/` definitions. If role names are unavailable or registered instructions are stale or unverified, start separate sessions with the bundled role instructions and the Skill directory as the reference root. Launch an isolated reader if that diagnostic is selected. Disclose shared-runtime specialist work and keep the Chair's independent reading and later conclusion in their own records.

Give each Agent its personnel card and its existing role instructions. Use `personnel.py card PLAN SLOT` to prepare the first assignment with its permitted sources. The card identifies the fictional AI persona, institute, expertise, core question, authority and deliverable. Preserve source-only first readings for the Chair and output lead. Keep historical identities for explicitly pinned replays. Determine independence from actual run records and source exposure.

Keep research materials within the user's authorized scope. Read by default and save a new review record only when requested. Seek explicit authorization before editing the source manuscript, publishing material, contacting a venue, changing submission status, or recording a formal appointment. State exactly which computations or proof checks were performed.
