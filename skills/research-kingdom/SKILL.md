---
name: research-kingdom
description: Evaluate research, explain mechanisms, draw Mermaid mind maps, trace claims to evidence, plan or verify revisions, analyse public peer review, reply to reviewers and assess journal fit. Use for articles, theses, presentations and portfolios.
license: MIT
metadata:
  author: "Peiyuan Cai (CPYMSU)"
  version: "3.4.0"
  source: https://github.com/CPYMSU/research-kingdom
---

# Research Kingdom

## Order of work

Use [argument attribution](references/argument-review.md) in assessment, writing and clearance. Credit only supported author reasoning. Check why every paragraph belongs. Use `plan --thesis` for dissertations. Abstracts foreground subject, problem, innovation, contribution, logic and qualitative analysis.

1. Identify the requested deliverable, discipline, audience and version. Lock the relevant inputs. Separate read-only questions from authorized edits. Keep private material in the authorized workspace. Editing, new research, sending and publication have separate authority.
2. When explaining, follow the [mechanism](references/mechanism.md) from aim to conclusion. Trace [claims and premises](references/claim-support.md) to evidence. Ask what could change the answer. Keep uncertainty, counterexamples, excluded cases and inconclusive results that bear on it. Separate observation, explanation and intervention.
3. Preserve the original research classification and comparison basis. Record the [proposition](references/core-proposition-record.md) as approved, candidate or absent. Review the actual work even without approval. Only the author can activate exact initial or replacement wording. Settle the abstract before rewriting the body around it. Keep a new proposal separate from the current claim.
4. Use only the matching route and the records it calls for. With independent reviewers, protect manuscript-only first readings before sharing expected answers or other opinions. See [assignments](references/agent-handoff.md). Apply the [authority rules](references/review-rules.md) and preserve pinned historical reviews under their original versions and scope.
5. State what was checked, where it appears and which inference it changes. Verify the assembled version, including retained evidence and joins. Keep scientific support, approval and delivery status separate. Replace defensive prose with the analysis behind it. Never keep a claim and doubt it.

**Before any internal manuscript clearance**, use the [strict six-question review](references/readiness.md). Every assigned reviewer must independently give Yes or Can be improved on all six questions with located evidence. One Must be improved, a missing judgment or an unsupported necessary inference prevents clearance. No averaging. Preserve other scientific holds. A scoped comment or score alone cannot grant passage.

**Every delivered sentence has to work for a reader who has only that document.** Leave a point out rather than clip a sentence. Under a length limit, plan the space first. Compare each change with what it replaced. A finding closes when someone who did not edit the text confirms that the problem is gone. Reports to the author meet the same standard. Use the [sentence check](references/sentence-check.md).

## Choose the mode

Combine routes in task order. Keep small requests scoped. `python scripts/guide.py route reply` lists files and `guide.py read reviewer-responses.md` gives bounded text. Resume at the last verified part or reopen changed sources. To defend a contested claim, see [reviewer-acceptance](https://github.com/CPYMSU/research-kingdom/tree/main/skills/reviewer-acceptance).

- `argument` 核心論點、逐段理由與跨章推理. [Check authorship, reasoning and abstract content](references/argument-review.md).
- `claim` Trace [premises and evidence](references/claim-support.md). Explain the core proposition in [seven moves](references/core-proposition-record.md#seven-sentence-core-proposition) with the [reasoning](references/mechanism.md) that connects them.
- `mechanism` 機制與全文主線. [Explain why](references/mechanism.md) the outcome follows and when it changes.
- `mind-map` 思維導圖 / 思维导图. Draw the [mechanism](references/mechanism.md) from the [record](references/mind-map.md) in [Mermaid](references/mermaid.md).
- `public-reviews` 公開審稿與多輪修回. [Trace a review history](references/public-peer-review.md) through replies, later decisions and the paper. Transfer only applicable checks.
- `reply` 回覆審稿人或編輯，為論文辯護. Use the actual [reports and checked draft](references/reviewer-responses.md). Thank courteously and argue the authors' case. Preserve all other text for opening-only work.
- `revision` External comments or minimal changes. Bind the [revision decisions and four questions](references/revision-opinions.md#check-each-highlight). Check [earlier decisions](references/revision-scope.md) when an analysis might return or disappear. Also use `writing` for composition and `reply` for letters. Use [surgical-revision](https://github.com/CPYMSU/research-kingdom/tree/main/skills/surgical-revision) for minimal Word edits.
- `writing` Joint interpretation, revision plans or authorized writing. Use the [Chair, seven experts and liaison](references/writing-work.md). Keep the confirmed brief separate from the proposition. Save edits in a new file. Use authorial **we** in English manuscripts. Check [every sentence](references/sentence-check.md) and the [assembled work](references/delivery-review.md).
- `readiness` 逐人六項審核. Lock the roster, claim maps, rendering and evidence for the [six decisions](references/readiness.md). Check every cell on the exact version and recheck after changes.
- `assessment` 評估論文. Default to read-only [assessment](references/assessment-work.md) by [three independent institutes](references/three-institutes.md) on one locked source. Use the [economics capacity rules](references/comprehensive-research-score.md) for full economics scores and [governance](references/governance.md) for portfolios. Use [scoped assignments](references/agent-reviews.md) for a named section, institute or unscored question.
- `language` Readability, argument or closeout. Inspect [openings](references/reading-path.md) and use the [paragraph pass](references/paragraph-review.md), [sentence check](references/sentence-check.md) and [L/Q/W guidance](references/language.md). Give locations, reader consequences and minimal repairs. Omit separate L01 and L07 scores. Apply L04 to the paragraph in context and Q-T2 only to material ambiguity.
- `english` Full English quality audit or submission preparation. Use [ELQA](references/english-language-quality.md) with A07 for the inventory, offline scan, contextual adjudication and score. Audit the final version again. Keep its findings separate from scientific scores.
- `fields` Aim, object, subject, tasks, hypotheses, results or novelty. Check [academic records](references/academic-records.md) and the [relevant standards](references/academic-fields/INDEX.md). For a candidate field use the introduction specialist for aims and tasks or the data specialist for empirical results. For disciplinary calibration use [field profiles](references/discipline-calibration.md).
- `journal` Target-journal fit or simulated screening. Use [JOM](references/journal-submission-strategy.md) with the journal specialist and review [referee objections](references/referee-objections.md). Verify official rules and fit, then test an authorized new version with fresh screening. Keep venue input out of independent scoring.
- `quality` Requested deep review of a locked result. Use the [six-role team](references/result-quality-review.md). Preserve the lead's initial reading.
- `explore` 探索數據找選題. [Find a question in data](https://github.com/CPYMSU/research-kingdom/tree/main/skills/research-exploration).
- `figures` 論文插圖. [Plan and draw them](https://github.com/CPYMSU/research-kingdom/tree/main/skills/research-figures).
- `study` New studies, replication and resumed experiments use [Research Protocol](https://github.com/CPYMSU/research-kingdom/tree/main/skills/research-protocol).
- `hosting` A requested hosted page uses the [BIU quickstart](scripts/biu_quickstart.py). Keep credentials in the local process or terminal prompt.
