# Running a review with research agents

The Skill coordinates the review. At the start of each new assessment, record its scope, rubric revision, actual inputs, and the coordinator's host session identifier. Use the applicable specialist roles. A narrowly requested finding can be reported on its own. The numerical audits retain their existing rubrics and historical record formats.

For current reviews of formal academic fields, pin the relevant [academic records](academic-records.md), versions and source locations with the artifact inputs. Assign each Agent the [standards](academic-fields/INDEX.md) that cover its remit. For example, the question specialist checks the relationship among problem, aim, object and subject. The methods and evidence specialists distinguish a proposed hypothesis and task from what the study actually established. The originality specialist connects a specific novelty claim to its closest literature and supporting result. Use available primary sources if a field record is absent and preserve its unverified status.

For a current full-paper review, find and pin the [exact author-confirmed core proposition](core-proposition-record.md) first. If it is absent, use the `core-proposition` profile to gather evidence. Have the [Chair and applicable specialists](creative-committee.md) develop the candidate and get the author's confirmation of its exact wording before starting the full review. Record the actual manuscript claim separately when it diverges. In a plan with a confirmed proposition, pass the manuscript first and the CP file as an additional `--source`. Retain the author's approval reference in the report. Historical reviews use their original inputs.

A Skill-only installation includes a fictional rain-garden manuscript and completed example records under `assets/examples/`. Use them to try the review, language and portfolio calculators or to run the regression suite locally.

| Requested work | Plan profile | Evidence each Agent inspects |
| --- | --- | --- |
| Full article, thesis or change between drafts | `article`, `thesis`, `comparison` | Question and significance, methods, evidence, originality, visuals, proportionate language diagnosis, and read-only council synthesis. A blind reader is optional. For comparison supply both identified drafts. |
| Thesis or defense readiness | `thesis` | The same roles inspect the relevant E01–E16 items, chapter tasks, formal abstract, slides and applicable local defense requirements. Use the existing thesis scale and inspect the actual chapters. Within a project that has chapter-specific rubrics, record the relevant chapter-level checks as well. |
| Submission readiness | `submission-readiness` | Full academic and text review plus the publication specialist's inspection of the actual venue instructions and submission records. |
| Core proposition | `core-proposition` | Question, methods and evidence specialists each trace their CP findings to the work. The coordinator returns the requested proposition and its six checks. |
| Originality or displays | `novelty`, `visuals` | Originality compares the closest source and the new claim. Visuals opens the figure, table or diagram and checks displayed quantities and boundaries. |
| Methods, evidence or gates | `methods`, `evidence`, `academic-gates` | Trace the derivation, observation or citation. Gates use methods, evidence, originality and council findings on G1–G5, with unresolved sources identified. |
| Whole-manuscript L, targeted passage, or Q | `language`, `passage`, `statement-validity` | Add an isolated reader to whole-manuscript L with `--readers` when that diagnostic would add evidence. The passage specialist reports only the inspected units. For Q the language and evidence Agents examine meaning, inference, sources and function in the locked text. |
| Publication or portfolio | `publication`, `portfolio` | Publication verifies primary receipts and matching versions. For a portfolio, evidence and council also check the individual assessments, work IDs, duplicates, relationships, and authorization for decisions. |
| Generate or recalibrate a discipline profile | `discipline-calibration` | Discipline researches external sources and drafts anchors first. A separate council Agent checks the proposal and benchmark evidence before the owner can approve the exact version. Use a scope brief as the first source. [Calibration workflow](discipline-calibration.md) |
| Requested collective interpretation or revision | `committee_review.py` | Use the separate seven-expert workflow and its authorized new-file handoff. [Committee workflow](creative-committee.md) |
| Deep quality review of a completed output or candidate, initiated by the author, committee, or reviewing institution | `result-quality-review` | Six independent roles inspect relevant research, sources, concepts and how the output combines them. Retain one qualitative report and use the optional quality record commands for provenance. [Output quality workflow](result-quality-review.md) |

## Issue and collect real assignments

From the Skill directory, create a private record for the relevant profile. The first source is the primary manuscript or portfolio ledger. Each source is identified by its SHA-256. Additional sources may include a previous version, authorized comparison material, or slides. The plan lists assignments. It does not execute them.

```sh
python scripts/agent_review.py plan evidence --source draft.pdf --out agent_review.json
python scripts/agent_review.py plan article --source draft.pdf --source CORE_PROPOSITION.v001.md --out article_agents.json
python scripts/agent_review.py plan discipline-calibration --source field-brief.md --out calibration-agents.json
```

1. Before dispatch, freeze the inputs, scope and roster. For a blind test, also freeze six prompts and a separate answer key. Preserve this initial plan with the assessment.
2. Invoke each role in the plan through the host's delegation mechanism. Use a registered name only when its definition matches this Skill version. Otherwise, start a distinct Agent session with the role instructions from the bundled `agents/` directory and the Skill directory as its reference root. Assign the specific work and review units to inspect. Start council synthesis after the relevant specialist replies arrive. If separate sessions are unavailable, mark the affected assignments pending.
3. Preserve each specialist's original UTF-8 response and observed run identity. Record its assigned role, primary source hash, response path and byte hash, and a source locator from that response. The coordinator reviews each finding in context, records disagreements, and applies the pinned rubric. Each response identifies the check, the source location, what the evidence supports, and what remains unverified.
4. For a few reviews an optional reader test adds useful evidence. Set `--readers` explicitly and give each fresh reader only the locked materials and fixed questions. Keep the key and previous reviews private until the real responses are recorded. Use the results to describe where comprehension broke down.
5. Run `python scripts/agent_review.py check agent_review.json`. Use `audit.py review`, `portfolio`, or the optional [language diagnostic record](records.md#current-language-diagnostics) as requested. Report the scope and substantive findings. For a review spanning dissertation, formal autoreferat and presentation, cite each discrepant page, section or slide and specify the affected record or inference. Match the check to the documents and institutional profile actually supplied. The evaluation is read-only with respect to all research files, including field records and candidates.
6. For a historical protocol explicitly requiring the earlier reader or FR checks, preserve its record and run the corresponding version or use `plan --legacy` for a new record on that historical protocol. [Historical final review](final-review.md)

## Record fields

`plan` writes an empty slot per role plus one per registered reader. For each slot fill `run_id` with the actual host run ID, `source_sha256` with the primary source digest, and `reply` with `{"path":"relative/original-reply.txt","sha256":"…"}`. Specialist slots also need a `locator` reproduced in the original response. Set `coordinator_run` to the actual coordinator identity. Relative paths resolve from the manifest directory.

For full comprehension tests, `questions.json` maps Q1–Q6 to six distinct prompt strings. `key.json` maps the same IDs to objects with `topic`, `expected`, `location`, and Boolean `critical`. Use each topic once: `claim`, `evidence`, `indicator`, `mechanism`, `limits`, `significance`. Mark claim, indicator and limits critical. Each reader slot records `independent`, `fresh_context` and `blind_inputs_only` as true only when observed, plus `questions_sha256` and `grades`. Each grade contains an integer `score` (0, 1, or 2) and an evidence-based `reason`. The retained reader response is the original JSON object mapping all six IDs to its own answers.

A project can retain the original strings in an `answers` object. Record incomplete runs accurately. In current assessment reader totals are diagnostic. The historical reader rules used 11/12 and 2/2 on each critical question for records pinned to that protocol. The verifier checks byte hashes, recorded identities, and structure. The coordinator verifies the actual handoffs and judgments using the host and the source material.

Records stay in the researcher's authorized workspace. An external publication, status change, or nomination remains governed by the project's existing permissions.
