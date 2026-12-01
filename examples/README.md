# Worked example

This example uses an invented civil engineering study, two invented prior-work excerpts, and an invented submission ledger. [Study and prior-work excerpts](rain-garden-study.md) · [Governance record](governance-record.md)

## Mini-review

- **Question and core idea.** On one pair of bench-scale rain garden cells, how does routing the inlet to the shallower cell change overflow relative to a fixed split? The archived log and reading-log chronology support independent formulation within the case. [Study and dated design log](rain-garden-study.md#study)
- **Originality.** Parker and Iles documented the same routing rule, threshold, and comparison in 2023. The plausible contribution is a new set of measurements from this apparatus. Tran's study supplies ecological context for paired cells and measures ponding duration. The source review covers the two supplied excerpts. [Earlier work excerpts](rain-garden-study.md#earlier-work-excerpts)
- **V2.1 novelty assessment.** The five novelty criteria give this case 40.0 out of 100. That score supplies the originality dimension, worth 20% of the paper assessment. The overall score is 67.3. [Scored evidence record](rain-garden-review.json)
- **Evidence and visuals.** Table 1 compares paired overflow values in litres at each inflow volume. The four differences sum to -14 L and the mean is -3.5 L. Column labels, row order, and the caption make the comparison traceable. Meter uncertainty is unavailable. [Results and Table 1](rain-garden-study.md#results)
- **Verification `R1` and gate `G1`.** The review inspected the full synthetic study and its table and recomputed the displayed summary. The provenance gate is on hold pending the flowmeter calibration records and a meter uncertainty estimate. [Methods](rain-garden-study.md#methods)

## Governance

- Both version receipts refer to the same active submission under `SYN-014`. The portfolio counts one work and one active submission. [Submission receipts](governance-record.md#submission-receipt-r1)
- General of Stormwater Experiments is a suggestion awaiting eligibility verification and owner approval. Minister of Civil Infrastructure is a formal vacancy. The portfolio counts zero appointments. [Suggestion and vacancy](governance-record.md#advisory-suggestion)

## Run the audits

From the repository root, run these commands with Python 3.

```sh
python .agents/skills/research-kingdom/scripts/audit.py review examples/rain-garden-review.json
python .agents/skills/research-kingdom/scripts/audit.py portfolio examples/rain-garden-portfolio.json
```
