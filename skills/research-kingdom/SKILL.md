---
name: research-kingdom
description: Evaluate evidence and arguments in research, trace the support for a claim, plan or verify manuscript revisions, respond to peer review, and assess journal fit. Use for scholarly articles, theses, presentations and research portfolios.
license: MIT
metadata:
  author: "Peiyuan Cai (CPYMSU)"
  version: "2.7.1"
  source: https://github.com/CPYMSU/research-kingdom
---

# Research Kingdom

## Order of work

1. Identify the requested deliverable, discipline, audience and version. Lock the relevant inputs. Distinguish a read-only question from an authorized edit. Keep private material in the authorized workspace. Editing, new research, sending and publication have separate authority.
2. State the exact claim under review and trace its necessary premises to the evidence. Ask what would change the conclusion. Preserve uncertainty, counterexamples, excluded cases and inconclusive results. Separate a measured association, an explanation and an intervention. Use the [support check](references/claim-support.md) when this distinction affects the work.
3. Preserve the original research classification and comparison basis. Record the [proposition](references/core-proposition-record.md) as approved, candidate or absent. Review the actual work even without approval. Only the author can activate exact initial or replacement wording. Settle the abstract before rewriting the body around it. Keep a new proposal separate from the current claim.
4. Use only the matching route below and the specific records it calls for. With independent reviewers, protect manuscript-only first readings before sharing expected answers or other opinions. See [assignments](references/agent-handoff.md). Apply the relevant [authority rules](references/review-rules.md) and preserve pinned historical reviews under their original versions and scope.
5. State what was checked, where it appears and which inference it changes. Verify the assembled version, including retained evidence and affected joins. Keep scientific support, approval and delivery status separate. Avoid defensive prose.

**Before any internal manuscript clearance**, use the [strict six-question review](references/readiness.md). Every assigned reviewer must independently give Yes or Can be improved on all six questions with located evidence. One Must be improved, a missing judgment or an unsupported necessary inference prevents clearance. No averaging. Preserve other scientific holds. A scoped comment or score alone cannot grant passage.

**Every delivered sentence has to work for a reader who has only that document.** Leave a point out rather than clip a sentence. Under a length limit, plan the space first. Compare each change with what it replaced. A finding closes when someone who did not edit the text confirms that the problem is gone. Reports to the author meet the same standard. Use the [sentence check](references/sentence-check.md).

## Choose the mode

For a combined request use the relevant routes in task order. A request about a sentence, a greeting or one result stays scoped. Read a large guide by heading when a single operation is sufficient. `python scripts/guide.py route reply` lists the files for that route. `python scripts/guide.py read reviewer-responses.md` returns bounded text with a continuation command. Follow it through the applicable instructions. Resume after interruption from the last verified part or reopen a changed source. Do not load the entire library. When a reviewer repeats an objection or doubts the claim itself, settle the claim first with [reviewer-acceptance](https://github.com/CPYMSU/research-kingdom/tree/main/skills/reviewer-acceptance).

- `claim` What are we establishing, how many supporting steps, which experiments matter? Use [claim support](references/claim-support.md). For the complete core proposition use the [seven moves](references/core-proposition-record.md#seven-sentence-core-proposition). The number of evidentiary steps follows the argument.
- `reply` 回覆審稿人或編輯. Use the actual [reports and checked draft](references/reviewer-responses.md). Give courteous thanks and answer each recipient directly. Preserve all other text for opening-only work.
- `revision` External comments or minimal changes. Bind the [revision decisions and four questions](references/revision-opinions.md#check-each-highlight). Check [earlier decisions across versions](references/revision-scope.md) when an analysis might reappear or disappear. Also use `writing` for composition and `reply` for letters. When available, use [surgical-revision](https://github.com/CPYMSU/research-kingdom/tree/main/skills/surgical-revision) for minimal Word edits.
- `writing` Joint interpretation, revision plans or authorized writing. Use the [Chair, seven experts and liaison](references/writing-work.md). Keep the confirmed brief separate from the proposition. Save edits in a new file. Use authorial **we** in English manuscripts. Check [every sentence](references/sentence-check.md) and the [assembled work](references/delivery-review.md).
- `readiness` 逐人六項審核. Lock the roster, claim maps, rendering and evidence for the [six decisions](references/readiness.md). Check every cell on the exact version and recheck after changes.
- `assessment` 評估論文. Default to read-only [assessment](references/assessment-work.md) by [three independent institutes](references/three-institutes.md) on one locked source. Use the [economics capacity rules](references/comprehensive-research-score.md) for full economics scores and [governance](references/governance.md) for portfolios. Use [scoped assignments](references/agent-reviews.md) for a named section, institute or unscored question.
- `language` Readability, argument or closeout. Inspect [openings](references/reading-path.md) and use the [paragraph pass](references/paragraph-review.md), [sentence check](references/sentence-check.md) and [L/Q/W guidance](references/language.md). Give locations, reader consequences and minimal repairs. Omit separate L01 and L07 scores. Apply L04 to the paragraph in context and Q-T2 only to material ambiguity. Keep historical scoring separate.
- `english` Full English quality audit or full English submission preparation. Use [ELQA](references/english-language-quality.md) with A07 for the inventory, offline scan, contextual adjudication and score. Audit the final version again. Keep coverage and language findings separate from scientific scores.
- `fields` Aim, object, subject, tasks, hypotheses, results or novelty. Check [academic records](references/academic-records.md) and the [relevant standards](references/academic-fields/INDEX.md). For a candidate field use the introduction specialist for aims and tasks or the data specialist for empirical results. For disciplinary calibration use [field profiles](references/discipline-calibration.md).
- `journal` Target-journal fit or simulated screening. Use [JOM](references/journal-submission-strategy.md) with the journal specialist and review [referee objections](references/referee-objections.md). Verify official rules and fit, then test an authorized new version with fresh screening. Keep venue input out of independent scoring.
- `quality` Requested deep review of a locked result. Use the [six-role team](references/result-quality-review.md). Preserve the lead’s initial reading.
- `study` Pre-manuscript plans, replication and resumed experiments use [Research Protocol](https://github.com/CPYMSU/research-kingdom/tree/main/skills/research-protocol). Keep the private research record separate from permission to publish.
- `hosting` A requested hosted page uses the [BIU quickstart](scripts/biu_quickstart.py). Keep credentials in the local process or terminal prompt.
