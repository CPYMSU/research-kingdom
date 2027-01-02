# Running a review with research agents

**Coordinator.** Follow the [central dispatcher](orchestration.md) for new assignments. Use `scoped` for this stage. Resume existing work before claiming more. Parallel assignments may run in sequence under the same isolation rules. Verify original replies before releasing dependent work. Keep the queue outside every reader context.

[Research opportunity report](question-discovery.md) · Seal eight independent idea approaches before selecting candidates for the six blind tests. Each completed scoped profile, including a one-section review, needs the independent opportunity report on that scope.

Use the V2.6 evaluation workflow for current evidence-led interpretations. Record the scope, contribution type, readers, actual inputs and coordinator's host identity. Specialists provide situated research judgments without numeric marks. Use the [Three-Institute workflow](three-institutes.md) for current overall numeric assessments. Use the [V2.5 rubric](rubric.md) as an intellectual reference and reproduce pinned assessments with their original arithmetic and sources.

For current reviews of formal academic fields, pin the relevant [academic records](academic-records.md), versions and source locations with the artifact inputs. Assign each Agent the [standards](academic-fields/INDEX.md) that cover its remit. For example, the question specialist checks the relationship among problem, aim, object and subject. The methods and evidence specialists distinguish a proposed hypothesis and task from what the study actually established. The originality specialist connects a specific novelty claim to its closest literature and supporting result. Use available primary sources if a field record is absent and preserve its unverified status.

For a complete-paper assessment, use the [Three-Institute Review](three-institutes.md) unless the requester specifies a narrower or unscored task. Use the Agent review profiles for explicit scopes. Record any confirmed [core proposition](core-proposition-record.md) and approval source, or mark it candidate or absent. The specialists and leads reconstruct the manuscript's actual claim and the strongest supported interpretation. Current plans default to qualitative interpretation. Pinned historical formats retain their recorded scoring rules.

A Skill-only installation includes fictional rain-garden materials under `assets/examples/` for training and replaying historical rubric calculations.

## Assign a standard of support to each central claim

In a normal article review, give each specialist the contribution type, its decisive claims or research tasks, and the authorized material needed to judge them. Use the evidence appropriate to each claim in mixed work. These examples guide the existing assignments.

| Contribution | What the specialists examine |
| --- | --- |
| Formal theorem, model or algorithmic guarantee | Match the statement's quantifiers and domain to its definitions, assumptions and full proof. Follow the decisive lemma or reduction, check boundary or counterexample cases, and compare the guarantee and conditions with the closest theorem. Report which step was checked and what follows if a premise is relaxed. |
| Engineering design, artifact or benchmark | Trace the design choice to its claimed function or performance. Inspect the version, test configuration, baselines, metrics, operating conditions and failure cases that bear on the claim. Check whether comparisons use comparable resources and workloads. State where a practitioner could use the result and what still depends on deployment conditions. |
| Empirical observation, prediction or causal estimate | Identify the measured quantity or estimand, comparator, population or sample, and analysis that links evidence to the result. Match validation, identification assumptions, uncertainty and contrary results to the actual inference. State what the evidence changes at the scale observed and which conditions govern transfer. |
| Historical, textual or interpretive argument | Inspect the provenance, selection and context of the corpus or sources. Follow the cited passage, transcription or source comparison to the interpretation. Check credible contrary readings or evidence and trace what the result changes for an informed reader within the supported period or corpus. |

Use [Research Identity Records](academic-records.md) to trace tasks, findings, novelty and implications when those records apply. Keep what the study establishes distinguishable from what it adds to the closest scholarship and what an intended reader can infer or decide. The council integrates the decisive findings into an account of the contribution, the material boundary that changes its interpretation, and the strongest work to retain. For an independently commissioned deep review of a locked result, use the [Research Output Quality Review Team](result-quality-review.md). A request to develop the interpretation or draft prose uses the [committee workflow](creative-committee.md).

| Requested work | Plan profile | Evidence each Agent inspects |
| --- | --- | --- |
| Scoped article, thesis or draft comparison, including requested unscored reviews | `article`, `thesis`, `comparison` | Question and significance, methods, evidence, originality, relevant scientific displays, proportionate language diagnosis, and read-only council synthesis. Assess the proof, evidence or argument appropriate to each material claim. A blind reader is optional. For comparison supply both identified drafts. |
| Thesis or defense readiness | `thesis` | The roles inspect the thesis argument, chapter tasks, formal abstract, slides and applicable local defense requirements. Use E01–E16 as prompts unless reproducing a pinned scale. Record the actual passages that change a readiness judgment. |
| Submission readiness | `submission-readiness` | Full academic and text review plus the publication specialist's inspection of the actual venue instructions and submission records. |
| Core proposition | `core-proposition` | Question, methods and evidence specialists each trace their CP findings to the work. The coordinator returns the requested proposition and its six checks. |
| Originality or displays | `novelty`, `visuals` | Originality compares the precise contribution with the closest primary source. Visuals opens the actual display and checks that it conveys the result with its relevant conditions. |
| Methods, evidence or gates | `methods`, `evidence`, `academic-gates` | Trace the derivation, observation or citation. Gates use methods, evidence, originality and council findings on G1–G5, with unresolved sources identified. |
| Whole-manuscript L, targeted passage, or Q | `language`, `passage`, `statement-validity` | Add an isolated reader to whole-manuscript L with `--readers` when that diagnostic would add evidence. The passage specialist reports only the inspected units. For Q the language and evidence Agents examine meaning, inference, sources and function in the locked text. |
| Publication or portfolio | `publication`, `portfolio` | Publication verifies primary receipts and matching versions. For a portfolio, evidence and council also check the individual assessments, work IDs, duplicates, relationships, and authorization for decisions. |
| Generate or recalibrate a discipline profile | `discipline-calibration` | Discipline researches external sources and drafts anchors first. A separate council Agent checks the proposal and benchmark evidence before the owner can approve the exact version. Use a scope brief as the first source. [Calibration workflow](discipline-calibration.md) |
| Requested collective interpretation or revision | `committee_review.py` | Use the separate seven-expert workflow and its authorized new-file handoff. [Committee workflow](creative-committee.md) |
| Deep quality review of a completed output or candidate, initiated by the author, committee, or reviewing institution | `result-quality-review` | Six independent roles inspect relevant research, sources, concepts and how the output combines them. Retain one qualitative report and use the optional quality record commands for provenance. [Output quality workflow](result-quality-review.md) |

## Issue and collect real assignments

Current diagnostic coverage and manuscript delivery are separate. For a [page reading](reading-path.md) give the reader the reduced copy before the close review. For a [delivery comprehension check](delivery-review.md) dispatch a fresh independent reader per packet with that packet alone. Keep qualitative replies separate from language scores, prior judgments, and committee and institute first readings. A completed diagnostic may report open issues.

Work in order from scope and confirmed authority to locked evidence, independent specialist readings, the lead's synthesis and verification. Current Agent review plans use interpretation-only by default. Register the manuscript as the first source and any comparison draft or supporting materials after it. Record the actual coordinator's host session ID.

```sh
python scripts/agent_review.py plan evidence --interpretation-only --source draft.pdf --coordinator-run ACTUAL_ID --out agent_review.json
python scripts/agent_review.py plan article --source draft.pdf --confirmed-cp CORE_PROPOSITION.v001.md --cp-approval "Author decision, review thread message 42" --coordinator-run ACTUAL_ID --out article_agents.json
python scripts/agent_review.py check article_agents.json --inputs-only
python scripts/agent_review.py plan discipline-calibration --interpretation-only --source field-brief.md --coordinator-run ACTUAL_ID --out calibration-agents.json
```

1. For a current full-paper evaluation, use the [Three-Institute Review](three-institutes.md) with the registered [comparison basis and evidence requirements](score-comparability.md). In a scoped Agent plan, confirm the scope and authority, lock the evidence and freeze the roster. For the optional blind test, also freeze six prompts and a separate answer key. Run `python scripts/agent_review.py check PLAN --inputs-only` before dispatch and preserve the plan.
2. Invoke each role in an actual host session. Provide its identity, academic title, office, task, authority, permitted material and expected response. Keep peer readings and examples for after the independent response. In the current Three-Institute Review, prepare each manuscript-only intake with `institute_review.py first-read-card`. Seal each independent reply and use `prepare-turn-2` to supply the approved CP when available, permitted evidence and specialist interpretations to the same lead. In a scoped or pinned Agent review, `personnel.py card PLAN council --first-read` supplies the academic council intake. Offer the [role-specific example](role-examples.md) in the later phase when it helps.
3. Retain each specialist's original response and run identity. Give each material interpretation an exact locator, the inference it supports, a credible competing account or consequential condition, and what changes for the reader or scientific claim. Specialists submit qualitative findings. A separate pinned replay may reproduce old criterion scores.
4. Add a fresh reader via `--readers` if the lead needs further evidence about how the manuscript is understood. Use fixed prompts with the locked manuscript and withhold both the key and existing assessments. Use the response to locate a gap in comprehension.
5. Run `python scripts/agent_review.py check PLAN` after the replies and synthesis are retained. For a current numeric judgment, the lead compares the closest and field-leading primary works and then seals the whole-work report and score under the [Three-Institute workflow](three-institutes.md). Use `audit.py review` only to reproduce an explicitly pinned weighted record. Retain the actual scope, version and evidence of each judgment.
6. For a historical protocol explicitly requiring the earlier reader or FR checks, preserve its record and run the corresponding version or use `plan --legacy` for a new record on that historical protocol. [Historical final review](final-review.md)

## Record fields

`plan` writes an empty slot per role plus one per registered reader. For each slot fill `run_id` with the actual host run ID, `source_sha256` with the primary source digest, and `reply` with `{"path":"relative/original-reply.txt","sha256":"…"}`. Specialist slots also need a `locator` reproduced in the original response. Set `coordinator_run` to the actual coordinator identity. Relative paths resolve from the manifest directory.

For full comprehension tests, `questions.json` maps Q1–Q6 to six distinct prompt strings. `key.json` maps the same IDs to objects with `topic`, `expected`, `location`, and Boolean `critical`. Use each topic once: `claim`, `evidence`, `indicator`, `mechanism`, `limits`, `significance`. Mark claim, indicator and limits critical. Each reader slot records `independent`, `fresh_context` and `blind_inputs_only` as true only when observed, plus `questions_sha256` and `grades`. Each grade contains an integer `score` (0, 1, or 2) and an evidence-based `reason`. The retained reader response is the original JSON object mapping all six IDs to its own answers.

A project can retain the original strings in an `answers` object. Record incomplete runs accurately. In current assessment reader totals are diagnostic. The historical reader rules used 11/12 and 2/2 on each critical question for records pinned to that protocol. The verifier checks byte hashes, recorded identities, and structure. The coordinator verifies the actual handoffs and judgments using the host and the source material.

Records stay in the researcher's authorized workspace. An external publication, status change, or nomination remains governed by the project's existing permissions.
