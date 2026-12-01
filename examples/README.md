# Worked example

This example uses an invented civil engineering study, two invented prior-work excerpts, and an invented submission ledger. [Study and prior-work excerpts](rain-garden-study.md) · [Governance record](governance-record.md)

## Mini-review

### Rain garden study｜Core Proposition

**Routing inflow by water depth was associated with lower recorded overflow on the tested bench apparatus.** The study alternated run order and compared depth-based routing against a fixed split on the same two cells at four inflow volumes. Total recorded overflow was 34 L with depth-based routing and 48 L with the fixed split. The controller sends inflow to the shallower cell, where more storage may be available. The measurements cover one reused apparatus, and flowmeter uncertainty is unknown. **The paired observations justify calibrated tests on independent cell pairs before the result is used for field design.**

- **Completeness checks.** The source record locates the claim and method, records the evidence and mechanism as partial, and traces the limits and next test to the study. [Six-layer review record](rain-garden-review.json)
- **Originality.** Parker and Iles documented the same routing rule, threshold, and comparison in 2023. The plausible contribution is a new set of measurements from this apparatus. Tran's study supplies ecological context for paired cells and measures ponding duration. The source review covers the two supplied excerpts. [Earlier work excerpts](rain-garden-study.md#earlier-work-excerpts)
- **Novelty assessment.** The five novelty criteria give this case 40.0 out of 100. That score supplies the originality dimension, worth 20% of the paper assessment. The overall score is 67.3. [Scored evidence record](rain-garden-review.json)
- **Evidence and visuals.** Table 1 compares paired overflow values in litres at each inflow volume. The four differences sum to -14 L and the mean is -3.5 L. Column labels, row order, and the caption make the comparison traceable. Meter uncertainty is unavailable. [Results and Table 1](rain-garden-study.md#results)
- **Verification `R1` and gate `G1`.** The review inspected the full synthetic study and its table and recomputed the displayed summary. The provenance gate is on hold pending the flowmeter calibration records and a meter uncertainty estimate. [Methods](rain-garden-study.md#methods)

## Governance

- Both version receipts refer to the same active submission under `SYN-014`. The portfolio counts one work and one active submission. [Submission receipts](governance-record.md#submission-receipt-r1)
- General of Stormwater Experiments is a suggestion awaiting eligibility verification and owner approval. Minister of Civil Infrastructure is a formal vacancy. The portfolio counts zero appointments. [Suggestion and vacancy](governance-record.md#advisory-suggestion)

## Language and statement validity

The V2.4 example reviews the three sentences below Table 1 using L-V1.1 and Q-V1.0. It links their claims to the measurements and study limitations, and identifies one wording improvement. The excerpt scores 99.2 on L, and its sentences have evidence for all six Q checks. The reader test is `UNKNOWN` because this example has no independent Agent run. The partial inventory also leaves full-text readiness `UNKNOWN`. The example records the source hash for the LF-encoded Git file. [Worked records](rain-garden-language) · [Language review rules](../skills/research-kingdom/references/language.md)

If a revision concluded that the gate reduces overflow in real storms, it would fail Q-T4. The four bench runs do not establish the result in the field. Record the unsupported inference as Q03 with the affected sentence or edge. The open issue blocks finalization regardless of the L score. [Statement validity rules](../skills/research-kingdom/references/statement-validity.md)

## Run the audits

From the repository root, run these commands with Python 3.

```sh
python skills/research-kingdom/scripts/audit.py review examples/rain-garden-review.json
python skills/research-kingdom/scripts/audit.py portfolio examples/rain-garden-portfolio.json
python skills/research-kingdom/scripts/audit.py language examples/rain-garden-language
```
