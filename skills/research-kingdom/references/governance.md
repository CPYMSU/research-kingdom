# Research portfolio governance

The kingdom metaphor gives researchers a way to name responsibilities across a portfolio. A team can use ordinary role names. Keep a role charter that states each seat's responsibility, minimum standards, capacity, and approving authority.

| Record | Track |
|---|---|
| Assessment | Current manuscript, rubric revision, score, review depth, gates, evidence and open questions |
| Submission | Work ID, receipt or timestamped authorized confirmation, venue, known submitted version, status and source |
| Nomination | Proposed seat, research fit, score threshold, relevant manuscript version and remaining checks |
| Appointment | Evidence of approval by the portfolio owner, named seat, qualifying review, matching submitted version and effective date |

## V2.7 economics portfolio policy

For current economics portfolio assessments use [CRS-V1.0](comprehensive-research-score.md) rather than the historical numeric ledger. Declare governance_protocol: CRS-V1.0 and use research_capacity.py portfolio (or audit.py portfolio with that protocol). Register one current capacity record per work, referencing the actual manuscript, current /4 plan and seals. The verifier recomputes the AQS/CRS and checks the same manuscript SHA-256; do not trust imported grades or an arbitrary assessment.overall_score. Keep the historical ledger separate. Rank only formal full-scope CRS from the common ECONOMICS profile; a tie is a tie, not a new scientific distinction. Report pending and provisional works separately. Preserve actual submission ranks independent of this academic qualification.

Every seat charter specifies qualification.seat_profile (comprehensive or specialist), overall_minimum, dimension_minima (required nonempty for specialist), and optional novelty_minimum (CR02). For comprehensive seats compare exact CRS; for specialist seats use exact AQS plus the stated relevant dimension minima, after a complete formal CRS review and scientific clearance. Use identical rules for competitors for the same seat. Confirm research fit, required dimension/novelty thresholds, actual submission version and matching hash, eligibility evidence and explicit owner approval. A qualifying work below only its separate novelty threshold can retain candidate status; an unresolved or historical CRS is not current formal eligibility. No automatic promotion, demotion or appointment follows a score. Preserve original appointments until owner-authorized current decisions are recorded.

Measure portfolio capacity in each of the six dimensions with the number of verified current works, the total registered work count, verified-subset mean and all-work lower/upper bounds. Unknown works remain unknown; confirmed absent results in a verified review are zero. Bounds are not measured scores. Keep unique-work submission counts and publication states separate, and do not claim a definitive whole-portfolio strength when coverage is incomplete. See [record structure](records.md#current-economics-capacity-ledger).

## Calculate progress

Count each unique work with a confirmed continuing submission once. Group submitted and in-review records as active, and report acceptance, online-first, and issue publication separately. Keep an unconfirmed receipt pending. Withdrawals and rejections suspend this count until an active submission is confirmed. A draft update can retain the work's publication history. Verify the version linked to a formal seat separately.

Give each work a portfolio rank of formal when it has a current confirmed submission, including a work-level confirmation with no verified file version. Give the other works acting rank. Report submitted works, checked works, and occupied formal named seats separately.

## Form a council

1. Match work to a concrete responsibility before ranking candidates. In a methods seat, the relevant contribution might be reliable identification. In an applications seat, it might be a demonstrated change in decisions or practice.
2. Use unrounded scores and the seat thresholds. First consider works with a verified research fit that meet the overall minimum and all applicable gates. When a fitting work meets the overall minimum and the other nomination gates, it may be listed at the key seat as a candidate if its exact novelty score falls below the seat minimum or remains unverified. Show the novelty requirement and the outstanding check. A fully qualified nomination takes priority. Keep a vacancy when there is no fitting work at the overall minimum or a hard gate prevents nomination.
3. Use one current seat per work and one work per seat. Record a candidate as a nomination and keep the submission-based rank visible. For example, a work with an overall score of 88 and novelty of 82 can be a candidate for a fitting seat that requires 85 on both, pending novelty qualification. A formal named appointment requires the applicable review and gates, a matching submitted version, and the owner's explicit approval. Preserve earlier votes or assignments in the audit trail.
4. Recheck a seat after a material manuscript revision, withdrawal, or discovered integrity or correctness issue. Preserve the reason and history for any change.

For comparison across versions, keep original review records and show the location of changed evidence. Reuse a stable work ID across papers and versions only when the research contribution remains the same. If different versions support materially different claims, record the relationship and review them distinctly.

Use AQS scores for direct academic comparisons only when works have a [materially matched comparison basis](score-comparability.md). Current economics capacity ranking uses formal CRS under the common fixed profile; do not mix it with AQS or historical weighted scores. If a seat admits different kinds of research, explain suitability from evidence, remit and documented qualifications. Recorded historical assessments remain associated with their original protocols.

## Optional starter charter

The original metaphor suggests a council for integrity and strategy, plus three houses for ideas, applications, and methods. Teams may add roles for portfolio synthesis, field leadership, and challenges to core evidence. A baseline of 90 for a house lead and 95 for a portfolio lead can preserve meaningful vacancies where the rubric is calibrated. Label these thresholds as local policy and allow teams to use a smaller charter. They were chosen on the earlier scale. The [institute scores](institute-scores.md) are counted and run lower for the same work, so choose new thresholds before you compare candidates on that scale. A vacancy, nomination, or appointment is an internal research-management decision.

In the territorial charter, county governors and pass guardians report directly to the central council. A county represents a sustained research field and can advance from level 1 to 10. A pass represents a specific problem that blocks an important claim or identification strategy and can advance from level 1 to 5. A level-10 county governor has the same standing as a minister in the Nine Ministries. A level-5 pass guardian belongs to the same rank band, with precedence just below those ministers and level-10 governors. Record territorial seats separately in progress counts, even though they report centrally.

For passes, levels 1–3 range from a verified local solution or limit to a method that addresses a foundational problem. Level 4 requires independent verification or a reproducible proof plus robustness across representative samples or conditions. Level 5 requires a transferable solution, explicit limits, and independent checks across samples or an independently checkable proof. A team may define the disciplinary evidence it accepts at each level before evaluating a candidate.
