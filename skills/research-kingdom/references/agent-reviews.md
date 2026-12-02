# Running a review with research agents

The Skill coordinates the review. At the start of each new assessment, record its scope, rubric revision, actual inputs, and the coordinator's host session identifier. Use the applicable specialist roles. A narrowly requested finding can be reported on its own. The numerical audits retain their existing rubrics and historical record formats.

A Skill-only installation includes a fictional rain-garden manuscript and completed example records under `assets/examples/`. Use them to try the review, language and portfolio calculators or to run the regression suite locally.

| Requested work | Plan profile | Evidence each Agent inspects |
| --- | --- | --- |
| Full article, thesis or change between drafts | `article`, `thesis`, `comparison` | Question and significance (CP01/06, A01/03), methods (CP02/04, A05), evidence (CP03/05, A04), originality (N and A02), visuals (V and A06), language (L/Q), blind reader, and council synthesis. For comparison supply both identified drafts. |
| Thesis or defense readiness | `thesis` | The same roles inspect the relevant E01–E16 items, chapter tasks, formal abstract, slides and applicable local defense requirements. Use the existing thesis scale and inspect the actual chapters. Within a project that has chapter-specific rubrics, record the relevant chapter-level checks as well. |
| Submission readiness | `submission-readiness` | Full academic and text review plus the publication specialist's inspection of the actual venue instructions and submission records. |
| Core proposition | `core-proposition` | Question, methods and evidence specialists each trace their CP findings to the work. The coordinator returns the requested proposition and its six checks. |
| Originality or displays | `novelty`, `visuals` | Originality compares the closest source and the new claim. Visuals opens the figure, table or diagram and checks displayed quantities and boundaries. |
| Methods, evidence or gates | `methods`, `evidence`, `academic-gates` | Trace the derivation, observation or citation. Gates use methods, evidence, originality and council findings on G1–G5, with unresolved sources identified. |
| Whole-manuscript L, targeted passage, or Q | `language`, `passage`, `statement-validity` | Whole L includes a separate blind reader. The passage specialist reports only the inspected units. For Q the language and evidence Agents examine meaning, inference, sources and function in the locked text. |
| Publication or portfolio | `publication`, `portfolio` | Publication verifies primary receipts and matching versions. For a portfolio, evidence and council also check the individual assessments, work IDs, duplicates, relationships, and authorization for decisions. |
| Generate or recalibrate a discipline profile | `discipline-calibration` | Discipline researches external sources and drafts anchors first. A separate council Agent checks the proposal and benchmark evidence before the owner can approve the exact version. Use a scope brief as the first source. [Calibration workflow](discipline-calibration.md) |
| Final qualitative judgment on economics research | `scholarly-taste` | A separate committee first reads the locked work without old scores or demands. It then checks verified findings, decides what is worth preserving or changing, and advises whether substantive editing should stop. [Committee workflow](scholarly-taste.md) |

## Issue and collect real assignments

From the Skill directory, create a private record for the relevant profile. The first source is the primary manuscript or portfolio ledger. Each source is identified by its SHA-256. Additional sources may include a previous version, authorized comparison material, or slides. The plan lists assignments. It does not execute them.

```sh
python scripts/agent_review.py plan evidence --source draft.pdf --out agent_review.json
python scripts/agent_review.py plan article --source draft.pdf --questions questions.json --key key.json --readers 2 --out article_agents.json
python scripts/agent_review.py plan discipline-calibration --source field-brief.md --out calibration-agents.json
```

1. Before dispatch, freeze the inputs, scope and roster. For a blind test, also freeze six prompts and a separate answer key. Preserve this initial plan with the assessment.
2. Invoke each role in the plan through the host's delegation mechanism. When the host has no named role, create a distinct Agent session and supply the corresponding role instructions from `agents/research_<role>.toml` bundled in the installed Skill. Assign the specific work and review units to inspect. Start council synthesis after the relevant specialist replies arrive. If separate sessions are unavailable, mark the affected assignments pending.
3. Preserve each specialist's original UTF-8 response and observed run identity. Record its assigned role, primary source hash, response path and byte hash, and a source locator from that response. The coordinator reviews each finding in context, records disagreements, and applies the pinned rubric. Each response identifies the check, the source location, what the evidence supports, and what remains unverified.
4. For each blind reader, start a separate fresh-context Agent with no writing, revision, question-design or earlier review role. Give it only the locked reader manuscript, necessary same-version supplements, its reader role and six prompts. Withhold the key, prior reviews, other answers, and this coordination record. Request six original answers in JSON keyed Q1–Q6. The coordinator or language reviewer scores each response separately against the frozen key.
5. In V2.5 complete the [W evidence trace](economic-narrative.md) from the Auditor's ledger into the final draft. Run `audit.py language` to determine joint L/Q/W text acceptance. Use the applicable academic and portfolio calculations as well. A pinned project rubric uses its own specified calculators and records.
6. For a new full review, have the council finish the [final manuscript review](final-review.md) using the same sources and original reader results. Run `python scripts/agent_review.py check agent_review.json --require-final`. Use the same check without the flag for scoped or historical records. Report workflow completeness and the separate evidence, numerical, and readiness decisions.

## Record fields

`plan` writes an empty slot per role plus one per registered reader. For each slot fill `run_id` with the actual host run ID, `source_sha256` with the primary source digest, and `reply` with `{"path":"relative/original-reply.txt","sha256":"…"}`. Specialist slots also need a `locator` reproduced in the original response. Set `coordinator_run` to the actual coordinator identity. Relative paths resolve from the manifest directory.

For full comprehension tests, `questions.json` maps Q1–Q6 to six distinct prompt strings. `key.json` maps the same IDs to objects with `topic`, `expected`, `location`, and Boolean `critical`. Use each topic once: `claim`, `evidence`, `indicator`, `mechanism`, `limits`, `significance`. Mark claim, indicator and limits critical. Each reader slot records `independent`, `fresh_context` and `blind_inputs_only` as true only when observed, plus `questions_sha256` and `grades`. Each grade contains an integer `score` (0, 1, or 2) and an evidence-based `reason`. The retained reader response is the original JSON object mapping all six IDs to its own answers.

A project can retain an original response in its established JSON envelope if the six original strings are stored in an `answers` object. Every registered reader must independently reach 11/12 and earn 2/2 on each critical question. Record each result. A verified failure blocks comprehension clearance. If no verified failure exists and any reader lacks qualifying evidence, report UNKNOWN. For multiple readers keep the full panel alongside the individual language calculator records. A complete workflow can document failed gates or a manuscript that needs revision. The verifier checks byte hashes, identities as recorded and structure. The coordinator must also substantiate the identities, actual handoffs, reading and semantic judgments from the host and source material.

Records stay in the researcher's authorized workspace. An external publication, status change, or nomination remains governed by the project's existing permissions.
