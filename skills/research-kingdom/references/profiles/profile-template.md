# Discipline profile template

Use this template after [discipline calibration](../discipline-calibration.md). Store the proposal and approval record separately. The profile version applies to the discipline scale. Record any institution and venue profile independently.

## Identity and scope

Record the profile ID, version, state, check date, discipline, jurisdiction, subfield, degree level, research types and exclusions. Explain the evidence used to choose the field for interdisciplinary work.

## Sources

For each source, record its ID, authority, title, role, URL, locator, date checked and material actually inspected. Assign official classification, field standards and representative work to the discipline layer. Assign rules or scholarly practices specific to an institution or venue to the readiness layer.

## Criteria

| Criterion | Scientific value and evidence | Universal mapping | Sources |
|---|---|---|---|
| Criterion ID and label | Observable claim, methods accepted for that contribution type and limits | A or E rubric IDs that use related evidence | Relevant source IDs and locators |

For each criterion, define six anchors.

| Score | What the reviewer observes |
|---:|---|
| 0 | The criterion fails on inspected evidence |
| 1 | A limited qualifying element is shown |
| 2 | Part of the requirement is supported |
| 3 | The field requirement is met within an identified scope |
| 4 | The contribution is well supported across important conditions or alternatives |
| 5 | The exceptional contribution is demonstrated, with meaningful limits |

Replace these generic descriptions with specific research evidence and consequences. Record NE separately when the relevant material cannot be evaluated. Keep criteria scores separate from universal points. Specify any approved aggregation and incomplete-evidence rules.

## External calibration

Record at least two external studies or documents using different approaches or evidentiary strengths. Use passages, tables, calculations, proofs or artifacts as appropriate. Explain why the anchors distinguish the cases. Record which judgments stayed pending, disagreements, changes and the evidence for each change.

## Institution and venue

Give each readiness profile its own identity, version and applicability date. Record the applicable authority, exact requirement, applicability and evidence. Mark demonstrated scholarly preferences as advisory and identify their sources. Record remaining gaps for the actual committee, degree and submission stage.

## Machine-readable records

The checker accepts JSON with the following fields.

| Record | Required fields for formal use |
|---|---|
| Profile | `profile_id`, `version`, `status`, `scope`, `sources`, `criteria`, `calibration` |
| Scope | `discipline`, `jurisdiction`, `degree_level`, `research_types`, with subfield and exclusions where applicable |
| Source | `id`, `role`, `url`, `checked_on` (ISO date), `locator`. Use the role `classification`, `discipline_standard`, `representative_research`, `institution` or `venue` |
| Criterion | `id`, `label`, `universal` (IDs such as `A01` or `E05`), `anchors` (keys `"0"` through `"5"`), `source_ids` |
| Calibration case | `case_id`, `source_id`, `locator`, `relation: "external"`, `results` (criterion IDs scored 0 through 5 or `"NE"`), `finding` |
| Approval | `profile_id`, `version`, `profile_sha256`, and `council_review` and `owner_approval` with their recorded `evidence_id` and `decision: "approve"` |

Draft records can omit unverified content. Record the open source, calibration or ownership decision and the affected criteria. Preserve the final byte hash and decision references when the owner approves a version.
