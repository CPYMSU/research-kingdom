# Review, language and portfolio records

Run from the repository root with Python 3.10 or newer. The script reads UTF-8 JSON and, for language reviews, CSV records. It writes a JSON result. Invalid input reports a field or reason and exits with code 2.

```sh
python skills/research-kingdom/scripts/audit.py review examples/rain-garden-review.json
python skills/research-kingdom/scripts/audit.py portfolio examples/rain-garden-portfolio.json
python skills/research-kingdom/scripts/audit.py language /path/to/language-review
```

## Review record

Use the criterion and gate definitions in the [review rubric](rubric.md).

```json
{
  "rubric_version": "2.3",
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

- `review_depth` is `R0`, `R1`, `R2`, or `R3`. `R0` is incomplete. `R1` covers the full main document and available visuals. `R2` adds checks of needed appendices, core derivations, result/source consistency, and representative provenance. `R3` adds an independent rerun of the core computation or independent verification of the proof. The reviewer establishes and records the depth.
- `scope` is optional. Use `full_document`, `passage`, `abstract`, `visual`, or `mixed`. At `R1` and above, an omitted scope uses the full-document scoring rules.
- Set `rubric_version` to `"2.3"` for new reviews. V2.1 and V2.2 records retain the novelty-based calculation. Records marked `"2.0"` or with no version retain direct A02 scoring.
- In V2.2 and V2.3 full-document reviews and defense assessments at `R1` or higher, record one paragraph in `core_proposition`. Apply Markdown bold to the opening claim and closing implication. Provide `core_proposition_checks` with `CP01` through `CP06` for claim, method, evidence, mechanism, limits, and value. Use `SUFFICIENT`, `PARTIAL`, `MISSING`, or `NE` for each `status`. `SUFFICIENT` and `PARTIAL` require a `location`. `MISSING` and `NE` require a `reason`. For `R0` and scoped reviews such as visual inspection, use the fields when there is enough material. The audit returns these fields separately from weighted scores. [Complete example](../../../examples/rain-garden-review.json)
- In V2.1 through V2.3, `criteria` accepts `A01` and `A03`–`A05` as numbers from 0 to 100. For every score, record the exact `location` and a short `reason`. A criterion may be omitted, set to `null`, or supplied with `score: null` and available context. Zero is a scored judgment and carries the criterion's weight.
- In V2.1 through V2.3, `novelty.criteria` accepts `N01`–`N05` with the same score, location, and reason fields. A scored N01 requires a `novelty.comparators` entry with `reference` and `location`. Include `prior_result`, `advance`, `limits`, and `testable_difference` as available. Record `search_scope` and `search_date` in the novelty object. Complete novelty supplies A02. Optional `novelty.minimum_score` applies a local threshold to the exact novelty score and returns a separate gate. A missing total leaves that gate on hold.
- `visuals.status` accepts `inspected`, `not_inspected`, or `not_applicable`. `visuals.criteria` accepts `V01`–`V05` as numbers from 0 to 100 after inspection. A directly observed table or diagram can provide the visual evidence. The calculator derives `A06` from the complete visual rubric. Unobserved and inapplicable visuals leave `A06` unscored.
- For an optional thesis defense, provide `defense.criteria` with `E01`–`E16` as integers from 0 to 5. Use the same location, reason, and missing-evidence fields. Defense scores summarize the defense record independently of the document's review depth.
- `gates` maps an identifier to `pass`, `fail`, or `hold` with a `reason` and evidence `location`. Use `hold` for the rubric's UNKNOWN status. A hold can omit its location when evidence is unavailable. The result preserves these gate judgments separately from rubric scores and review depth.

The academic rubric uses weights of 25, 20, 20, 15, 10, and 10 for `A01`–`A06`. The visual weights for `V01`–`V05` are 25, 20, 25, 20, and 10. The defense weights for `E01`–`E16` are 8, 5, 7, 6, 9, 8, 8, 7, 6, 8, 5, 6, 4, 5, 5, and 3.

Each output section gives `assessed_weight`, `unscored_weight`, and `weighted_points`. A scored criterion contributes its weight multiplied by the score as a fraction of the criterion's maximum. `partial_score` reports the points earned at the original weights and is `null` when no criteria are scored. The academic `score`, `raw_score`, and `grade` require all academic criteria and full-document coverage at `R1` or higher. The novelty, visual, and defense sections report their own scores when all their criteria are scored. V2.1 through V2.3 novelty and academic totals display one decimal place. The other scores display up to two. `raw_score` gives the exact total used to assign the grade.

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

## Language review directory

Copy the [blank L records](../assets/language-review) into a private review directory for a single manuscript version. The directory format identifies itself with `rubric_version: "V2.3"` and `language_rubric_version: "L-V1.0"` in `review.json`. The standalone `review` command uses the version format shown above. Link sentence, paragraph, chapter, and claim IDs across the CSVs. Keep the core proposition map, evidence, exclusions, and revisions with the review.

The language audit reports each dimension and chapter, records partial diagnostic scores, and lists validation errors and outstanding checks for readiness. Verified scores depend on whole-document inventory and review coverage. Use the source manuscript, fidelity review, and independent human reader evidence to check entries before recording a gate as cleared. [Language review rules](language.md)

## Portfolio ledger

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
