# Discipline-adaptive evaluation

Use this workflow to create or revise a discipline-specific rubric. The output of a complete manuscript review has three independently reported parts. [Layer selection](discipline-profiles.md)

| Layer | Result | Examples of evidence |
|---|---|---|
| Universal Research Rubric | Pinned academic score and decisions on evidence, integrity, language and statement validity | Manuscript, calculations, data, close prior work, independent reader |
| Discipline-Specific Rubric | Field contribution on the approved 0–5 criteria, with scope and coverage | Official classification and field standards, representative research and boundary cases |
| Institution and Venue Profile | Formal preparation or submission readiness, with outstanding requirements | Applicable degree rules, official committee remit, author instructions and submission requirements |

Reuse source evidence across layers where appropriate. Count the university, journal, or discipline result separately from universal academic points. Keep the universal weights and the applicable method, evidence and integrity gates in force. A scholarly preference can inform preparation advice. Establish its scope before applying it and cite the applicable formal rule for any readiness decision.

The [benchmark](benchmark.md) of the field is a separate record. It holds the works and the proof that set the bar, and every plan needs one. A profile holds the criteria of an institution or a degree and is optional. While a profile is being drafted, use the works of the benchmark for D05 and D08.

## Run the calibration before scoring

Give `research_discipline` a field brief that names the question, claimed discipline, degree level, jurisdiction and research type. The brief can be written without circulating the target manuscript. Start a separate `research_council` session after receiving the profile and calibration records. The council checks the exact proposal intended for approval. [Agent plan and records](agent-reviews.md)

| Step | Required output |
|---|---|
| D01 Identify the scope | Primary field, relevant subfields, jurisdiction, degree level, contribution types and exclusions |
| D02 Locate the official sources | Applicable taxonomy, passport, professional standard or degree rules, with authority, locator and date checked |
| D03 Map the discipline | Core objects of study, questions and boundaries supported by the sources |
| D04 Define evidence | Recognized theory, designs and evidence for each contribution type, including tests and limits |
| D05 Inspect representative work | Published papers, theses or other primary contributions that illustrate multiple credible approaches |
| D06 Identify field value | What a contribution can change within the field and how reviewers can observe it |
| D07 Draft the scale | Observable anchors from 0 through 5 for every criterion, with links to universal dimensions and source evidence |
| D08 Calibrate externally | Apply the draft anchors to external works, include a boundary or contrast case where possible, and record disagreement and resulting anchor revisions |
| D09 Review and freeze | Independent council recommendation and explicit owner approval of the exact version and SHA-256 |

An official classification can establish scope or eligibility. Judgments about valuable methods and contributions also need representative primary research. Use the classification system and source authorities that actually apply in the jurisdiction. Record the level of access to each source. A title or abstract can support a statement about topic and stated scope. Claims about methods or results need the relevant primary text. For institution and venue checks, distinguish current binding rules from older instructions and from public research interests. Cite the source near the criterion it supports.

Keep target results, scores and any desired grade out of benchmark selection and anchor revision. For each benchmark, keep its provenance, the precise material inspected, criterion findings and unresolved differences. If strict comparison across drafts matters, review both using the same frozen profile.

## Records and approval

Use the [profile template](profiles/profile-template.md) for a human-readable proposal and the separate machine-readable JSON. Keep sensitive manuscripts, assessments and owner approval records in the authorized workspace. See the scoped World Economy 5.2.5 pilot. [Profile narrative](profiles/world-economy-5.2.5.md) · [Draft JSON](profiles/world-economy-5.2.5.json)

Proceed with the common review while a field profile remains a draft. Give source-linked qualitative findings against applicable field standards and record the profile’s status. Use field anchors to inform the lead’s judgment. Reproduce a pinned historical numeric profile with its originally approved criteria, evidence and missing-data treatment.

To freeze a profile, prepare the exact release candidate with its profile ID, version and `status: "frozen"` and calculate its SHA-256. A separate approval record must reference that digest and link the council's recommendation and the owner's explicit approval. Preserve the approved bytes and the decision evidence together. Until both decisions are available, treat the record as a draft. Changes to scope, anchors, evidence standards or score mapping require a new version and approval, with earlier assessments still linked to their original profile.

```sh
python scripts/discipline_profile.py check profile.json
python scripts/discipline_profile.py check profile.json --approval approval.json
python scripts/discipline_profile.py compare older-profile.json newer-profile.json --approval approval.json
```

The checker validates record structure and matching digests. The coordinator verifies that the cited decisions occurred and refer to those exact bytes. For an assessment, record the discipline profile ID, version and digest alongside the universal rubric version, manuscript SHA-256 and separate institution or venue profile pin. For a direct comparison, `compare` checks the profile artifacts pinned by both assessments. Repeat assessments on a common approved version when the profiles differ.
