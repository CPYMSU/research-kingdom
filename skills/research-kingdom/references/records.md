# Review, language and portfolio records

Run from the Skill directory with Python 3.10 or newer. The script reads UTF-8 JSON and, for language reviews, CSV records. It writes a JSON result. Invalid input reports a field or reason and exits with code 2.

```sh
python scripts/audit.py review assets/examples/rain-garden-review.json
python scripts/audit.py portfolio assets/examples/rain-garden-portfolio.json
python scripts/audit.py language assets/examples/rain-garden-language
```

## Review record

Current research assessments record the locked manuscript, proposition status, requested and assessed scopes, actual qualitative specialist findings and the lead’s synthesis in the dispatch record. Use the [Three-Institute workflow](three-institutes.md) for current overall scoring. The JSON and arithmetic below support historical V2.5 and earlier replays.

```json
{
  "rubric_version": "2.4",
  "review_depth": "R0",
  "scope": "passage",
  "criteria": {
    "A01": {"score": 77, "location": "p. 2, Research question", "reason": "The question specifies the intervention and response."}
  },
  "novelty": {
    "criteria": {"N01": {"score": null, "reason": "Prior work section unavailable."}},
    "search_scope": "Supplied excerpt only"
  },
  "visuals": {"status": "not_inspected"},
  "gates": {
    "G1": {"status": "hold", "reason": "Calibration log unavailable."}
  }
}
```

- `review_depth` is `R0`, `R1`, `R2`, or `R3`. `R0` is incomplete. `R1` covers the full main document and available visuals. `R2` adds checks of needed appendices, core reasoning, result and source consistency, and representative provenance. `R3` adds an independent rerun of the core computation or independent verification of the proof. The reviewer records what was checked and how.
- `scope` is optional. Use `full_document`, `passage`, `abstract`, `visual`, or `mixed`. At `R1` and above, an omitted scope uses the full-document scoring rules.
- Preserve the recorded `rubric_version`, `framework_version` and source versions for historical reviews. V2.1 through V2.5 use novelty-based weighted calculation; V2.0 uses direct A02.
- To replay a V2.6 full-work record pinned to weighted V2.5, run `python scripts/audit.py review REVIEW.json --agent-record PLAN.json` using its original plan, manuscript and confirmed proposition hashes. The current interpretation-only plan leads to `institute_review.py` for its own sealed holistic score.
- In V2.2 through V2.5 full-document reviews and defense assessments at `R1` or higher, record one paragraph in `core_proposition`. In a current review, use the exact approved wording and apply Markdown bold to the opening claim and closing implication for this field. Provide `core_proposition_checks` with `CP01` through `CP06` for claim, method, evidence, mechanism, limits, and value. Use `SUFFICIENT`, `PARTIAL`, `MISSING`, or `NE` for each `status`. `SUFFICIENT` and `PARTIAL` require a `location`. `MISSING` and `NE` require a `reason`. For `R0` and scoped reviews such as visual inspection, use the fields when there is enough material. The audit returns these fields separately from weighted scores. [Complete example](../assets/examples/rain-garden-review.json)
- In V2.1 through V2.5, `criteria` accepts `A01` and `A03`–`A05` as numbers from 0 to 100. For every score, record the exact `location` and a short `reason`. A criterion may be omitted, set to `null`, or supplied with `score: null` and available context. Zero is a scored judgment and carries the criterion's weight.
- In V2.1 through V2.5, `novelty.criteria` accepts `N01`–`N05` with the same score, location, and reason fields. A scored N01 requires a `novelty.comparators` entry with `reference` and `location`. Include `prior_result`, `advance`, `limits`, and `testable_difference` as available. Record `search_scope` and `search_date` in the novelty object. Complete novelty supplies A02. Optional `novelty.minimum_score` applies a local threshold to the exact novelty score and returns a separate gate. A missing total leaves that gate on hold.
- `visuals.status` accepts `inspected`, `not_inspected`, or `not_applicable`. `visuals.criteria` accepts `V01`–`V05` as numbers from 0 to 100 after inspection. A directly observed table or diagram can provide the visual evidence. The calculator derives `A06` from the complete visual rubric. Unobserved and inapplicable visuals leave `A06` unscored.
- For an optional thesis defense, provide `defense.criteria` with `E01`–`E16` as integers from 0 to 5. Use the same location, reason, and missing-evidence fields. Defense scores summarize the defense record independently of the document's review depth.
- `gates` maps an identifier to `pass`, `fail`, or `hold` with a `reason` and evidence `location`. Use `hold` for the rubric's UNKNOWN status. A hold can omit its location when evidence is unavailable. The result preserves these gate judgments separately from rubric scores and review depth.

The academic rubric uses weights of 25, 20, 20, 15, 10, and 10 for `A01`–`A06`. The visual weights for `V01`–`V05` are 25, 20, 25, 20, and 10. The defense weights for `E01`–`E16` are 8, 5, 7, 6, 9, 8, 8, 7, 6, 8, 5, 6, 4, 5, 5, and 3.

Each output section gives `assessed_weight`, `unscored_weight`, and `weighted_points`. A scored criterion contributes its weight multiplied by the score as a fraction of the criterion's maximum. `partial_score` reports the points earned at the original weights and is `null` when no criteria are scored. The academic `score`, `raw_score`, and `grade` require all academic criteria and full-document coverage at `R1` or higher. The novelty, visual, and defense sections report their own scores when all their criteria are scored. V2.1 through V2.5 novelty and academic totals display one decimal place. The other scores display up to two. `raw_score` gives the exact total used to assign the grade.

| Grade | Minimum raw score, inclusive |
| --- | ---: |
| 1 | 95 |
| 2 | 90 |
| 3 | 85 |
| 4 | 80 |
| 5 | 75 |
| 6 | 70 |
| 7 | 60 |
| 8 | 50 |
| 9 | 0 |

When requested, cite the version of the approved [discipline profile](discipline-calibration.md) used for its own 0–5 assessment. Record venue or institutional readiness against the documented version of each applicable requirement. Keep both results independently traceable alongside any universal score.

## Current language diagnostics

For a current language review, record the actual reading scope and give located qualitative L02–L06 findings. In L04 explain how a paragraph or argument unit helps or obstructs the confirmed core proposition. Preserve historical `MK-V2.5-2026-12-03-L3`, L2 and earlier files with their own scores, units and calculation rules.

Use `q_observations` and `w_observations` with `location`, `finding` and optional `code`. For Q-T2, state a material contextual ambiguity and how it affects the reader. Use the applicable G finding for a substantive scientific defect. Keep the original calculation if replaying a pinned language record.

## Historical language review directory

The [historical text worksheets](../assets/language-review) support locked draft-era V2.5 records with `rubric_version: "V2.5"`, `language_rubric_version: "L-V1.1"` and no active `evaluation_policy`. Preserve those records on their original terms. Their calculations can also be consulted for an optional detailed diagnosis. Keep the review identity, manuscript version and SHA-256, inventory and [W records](economic-narrative.md) together.

- In `reader_test.csv`, freeze `Q1` through `Q6` with their questions, expected answers, and manuscript locations before the Agent run. Mark the core proposition, key measure or concept, and evidence boundary questions with `critical` set to `YES`. Save the reader's actual answers and cited passages. Record the scoring reviewer's reasons and scores of 0, 1, or 2.
- In `review.json`, record `reader_kind` as `AGENT`, `reader_agent` as the reader's role or name, `reader_run_id` as the actual run or session identifier, `reader_date` as the run date, and `reader_evidence` as a locator for the retained run evidence. Set `reader_manuscript_sha256` to the SHA-256 of the manuscript provided to the reader and verify that it matches `sha256`. Mark `reader_independent` and `reader_isolated` as `PASS` after verifying from the run evidence that the fresh reader was independent of the work and received only the locked manuscript and fixed questions. The reader gate stays `UNKNOWN` in the absence of a qualifying run on the current manuscript. [Reader procedure](language.md#conduct-the-independent-reader-test)

- In `sentences.csv`, set `q_t1` through `q_t6` to `PASS`, `FAIL`, or `UNKNOWN` for Q-T1 through Q-T6. In `q_basis`, separate the six test-labeled entries with pipes, as in `Q-T1: basis | Q-T2: basis`. Supply specific evidence for each judgment and identify the missing evidence for an unresolved test. A PASS or FAIL without a substantive basis leaves the test UNKNOWN. [Statement validity tests](statement-validity.md)
- In `issues.csv`, use `Q01` through `Q08` in `code` for confirmed Q defects. Tie the issue to inventoried sentence, edge, or claim IDs in `unit_id`, separated by semicolons for multiple IDs. Record the original wording, defect and located evidence, severity, action, and status. A located `OPEN`, `IN_PROGRESS`, or `RECHECK` Q issue blocks Q PASS at any severity. A completed rewrite or deletion needs verified closure.
- For a Q issue marked `CLOSED`, use the `verification` format `REV03: sha256=<reviewed manuscript SHA-256>; <located recheck evidence>`. Separate multiple revision IDs before the colon with semicolons. Supply `reviewer` and an ISO date (`YYYY-MM-DD`). Each referenced `revisions.csv` record must cover the issue unit through `old_ids`, `new_ids`, or `affected_ids`. Preserve the old and new wording and identify current `new_ids` where applicable. Set `fidelity_status` and `recheck_status` to `PASS` with a reviewer and an ISO date on or before the issue verification date. For `DELETE`, preserve the removed ID and wording in `old_ids` and `old_text`, leave `new_ids` and `new_text` empty, and record at least one current affected or adjacent unit in `affected_ids` for the recheck.

The language audit reports each dimension and chapter, records partial diagnostic scores, and lists validation errors and pending checks. In V2.4, `language.base_gate` gives the decision for the recorded L version, `statement_validity.gate` gives Q-V1.0, and `language.gate` and `language_readiness` give the combined decision. `language.reader_test` reports its `gate`, reader kind and run provenance, critical questions, and pending checks or confirmed failures. `language.reader_total` gives the qualified total. `language.reader_scores` and `language.recorded_reader_total` give worksheet scores for diagnosis. Confirm the recorded flags, scores, and provenance against the actual artifacts. [Language review rules](language.md)

Keep historical V2.3 and V2.4 L-V1.0 records under their original versions. They use `reader_kind` of `HUMAN`, verified independence, a reader date, and actual human reader evidence. V2.3 retains its L-only output.

Draft-era V2.5 keeps the individual L and Q decisions, adds `narrative.gate`, and calculates joint `text_acceptance` (also `language_readiness`) from L, Q, and W. These fields reproduce that historical protocol.

`statement_validity` reports `sentence_tests` and `sentence_coverage` (`registered`, `fully_assessed`, and `fully_passed`). It lists `open_issues`, `verified_closed_issues`, `structural_errors`, `pending`, and `known_failures`, and gives `inventory_and_scope_confirmed`. `open_issue_counts_by_code` gives the observed counts for Q01 through Q08. With incomplete scope, a zero count applies only to the reviewed records.

## Current economics capacity ledger

The V2.7 [CRS-V1.0](comprehensive-research-score.md) capacity record uses the [six-row review template](../assets/evaluation/capacity-review.json). The fixed rubric is documented in the protocol, not user-adjustable. Retain the three /4 lead judgments with their exact assigned crs_rows; run the assessment script against the locked manuscript and seals. The [portfolio template](../assets/evaluation/capacity-portfolio.json) starts a current economics ledger. Populate works and events as below, then add capacity_records entries with record, manuscript, joint_plan and seals (paths relative to the portfolio ledger; absolute private paths are supported). For a shared diagnostic record omit joint_plan and seals; it will not qualify. Use a single current capacity record for each work.

For example, the new fields are:

```json
{"governance_protocol":"CRS-V1.0","capacity_records":[{"record":"study-01-capacity.json","manuscript":"study-01-v2.docx","joint_plan":"joint.json","seals":["academic.seal.json","taste.seal.json","output.seal.json"]}]}
```

Each current appointment includes the same legacy identity, submission, matching and approval fields shown below, plus manuscript_sha256 matching the reviewed source and a fixed charter object such as:

```json
{"qualification":{"seat_profile":"specialist","overall_minimum":90,"dimension_minima":{"CR04":85},"novelty_minimum":85}}
```

Use comprehensive for a general capacity seat; its overall threshold is CRS rather than AQS. The previous raw assessment object is not trusted for current decisions. Recompute with:

```sh
python scripts/research_capacity.py portfolio /private/current-portfolio.json --out /private/portfolio-result.json
```

The output includes current formal ranking, verified-subset strength and all-work bounds, missing capacity reviews, independent submission counts and verified appointment qualifications. Preserve the legacy ledger as historical evidence rather than mixing scores or automatically changing appointments. The legacy portfolio CLI labels old records as historical replay only.

## Historical portfolio ledger

Use the role and approval records in [research portfolio governance](governance.md).

```json
{
  "works": [
    {
      "work_id": "study-01",
      "events": [
        {
          "status": "active_submission",
          "manuscript_id": "study-01-v2",
          "evidence": {"reference": "Journal portal, receipt J-42, 12 March 2026", "verified": true}
        }
      ]
    }
  ],
  "appointments": [
    {
      "name": "General of Watershed Studies",
      "kind": "general",
      "work_id": "study-01",
      "manuscript_id": "study-01-v2",
      "match_verified": true,
      "eligibility_verified": false,
      "owner_approved": false
    }
  ]
}
```

- Give each intellectual work a stable `work_id`. Versions, outlets, and submissions for that work share that ID. Use a `manuscript_id` scoped to the specific submission or version, globally unique within the ledger. Duplicate work rows merge in file order, and each stage counts a work once.
- Supply `events` in chronological order, earliest first, for each manuscript or work-level evidence stream. Supported statuses are `active_submission`, `accepted`, `online_first`, `issue_published`, `withdrawn`, and `rejected`. Each counted event requires a precise evidence `reference` and an explicit `verified: true` based on review of that evidence. Use a manuscript ID if known. For evidence that explicitly confirms only the work, omit `manuscript_id` and set `work_level: true`. Missing support appears in `holds`. A later unverified assertion in the same stream puts its current active status on hold pending verification.
- `active_submissions` counts a work if its latest event for at least one manuscript is a verified `active_submission`. `accepted`, `online_first`, and `issue_published` count independently verified and potentially overlapping historical milestones. `published` is the unique-work union of `online_first` and `issue_published`. `confirmed_submissions` counts each work with at least one manuscript whose latest event is a verified active, accepted, online-first, or issue-published record. `unique_works` includes all listed works.
- Each work reports `submission_rank` as `formal` when there is at least one current verified submission and `acting` otherwise.
- `appointments` contains named seats being considered or already approved. Use `general`, `minister`, `county_governor`, or `pass_guardian` for `kind`. County governors require a `level` of 1–10, and pass guardians require a `level` of 1–5.
- To assess a key-seat candidate, include an `assessment` object such as `{"overall_score": 88.25, "overall_minimum": 85, "novelty_score": 82, "novelty_minimum": 85, "hard_gates_passed": true, "reference": "Review of study-01-v2, council charter §3"}`. Use the exact scores and the seat's stated thresholds. Leave an unverified score as `null`. Omit `novelty_minimum` when the seat has no independent novelty gate. Set `hard_gates_passed` only once the applicable hard gates for nomination have cleared.
- A known work with a manuscript ID, `match_verified: true`, and an assessment that meets the overall threshold and clears hard gates can have `status: "candidate"` when a required novelty score is below its threshold or unverified. A fully qualified nomination for the same seat or work takes priority. If several remaining candidates share a seat or work, resolve the conflict in the nomination records. The ledger records holds with reasons for these cases.
- A formal named appointment requires a currently confirmed event for the exact `work_id` and `manuscript_id`, `match_verified: true`, `eligibility_verified: true` with an `eligibility_reference` documenting the applicable review and seat gates, and explicit `owner_approved: true`. If an `assessment` is supplied, its applicable thresholds and hard gates also need to pass. An optional `approval_reference` preserves the owner's decision location. Record vacancies in the governance notes.
- A repeated formal seat title or qualifying work assigned to two formal seats invalidates the ledger. Each appointment kind reports its own formal count.

Use the resulting evidence locators to audit the review or ledger against the source material. The program relies on the recorded inspection, verification, and owner approval.
