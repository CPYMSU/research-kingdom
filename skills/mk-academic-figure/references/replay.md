# Replay and handoff

Use a fresh private working directory per attempt. Run commands from this skill with Python 3.10+, Matplotlib >=3.7 and Pillow. Record Python, package versions, backend, fonts, seed, source version, working directory and exact commands. Never execute untrusted plotting code. Examples use synthetic data.

## Inputs

* `build` reads the exact header in examples/estimates.csv. Export the rows programmatically from a verified result. Bind the original evidence, transformation script and sample log to the contract by digest. Use one common sample, unit and interval definition. This renderer assumes finite two-sided intervals containing each estimate. Use external for other designs. Set focal to the exact label, null to the reference, and direction and interval relative to that reference. Use examples/estimates.json as the required field template. Fill source_sha256 from the frozen CSV before review. Never update a digest merely to make a failed comparison pass.
* `panel` reads the installed MK Research Compute panel.py outputs. Use the documented eligible adjacent-year state counts only. Comparison is always increase count versus decrease count. Set n and source_sha256 from the verified manifest. Keep exclusions, skipped engines and demo flag in the report. Other Python, Julia, Rust, SQL or R designs export the estimate table or use external. Match original result-to-script mapping, sample flow, assumptions, robustness, contrary evidence and replication status before conversion.
* `external` takes a neutral PNG of an existing chart or diagram and the same contract. Set source_sha256 to the PNG digest and include evidence_sha256 and editable_sha256 for the original evidence and editable source. Remove focal if inapplicable. Archive both originals and verify those two hashes separately. External runs check file identity and packet integrity. Manual evidence and rendering checks remain mandatory.

```sh
python scripts/figure.py build examples/estimates.csv examples/estimates.json "$WORK/run"
# Optional integration test with the installed compute skill root in COMPUTE
python "$COMPUTE/scripts/panel.py" --demo --out "$WORK/states"
python scripts/figure.py panel "$WORK/states" examples/panel.json "$WORK/counts"
# Alternative for a custom plot
python scripts/figure.py external "$WORK/preview.png" "$WORK/spec.json" "$WORK/custom" "$WORK/evidence.csv" "$WORK/drawing.svg"
```

## Isolation

1. Inspect every visible label and neutral definition for answer leakage, author identifiers, hidden hints or confidential data. Retain necessary units, method, reference and sample meaning. Remove finding titles, narrative captions, file paths, annotations giving away conclusions and suggestive filenames. For external previews flatten transparency onto white first. If redaction changes the evidence, stop and disclose. Store the printed lock digest and time in an independent append-only record before recruiting readers. A local hash alone does not prove timing.
2. With LOCK set to the recorded value, run `python scripts/figure.py packet "$WORK/run" "$LOCK" "$WORK/clean"`. Inspect the actual two files. Give each fresh reader only copies of those files, their printed hashes, a neutral session identifier and references/reader.md. Use separate empty workspaces without shared history, parent directory access, network, tools exposing private files or the other report. Never pass a link to the parent folder. If isolation is unavailable, mark pending or exploratory. Reader assertions cannot prove isolation.
3. Keep both original responses, session provenance, model versions and timestamps. Seal each before the other is revealed. Record a reader-to-reader comparison before unsealing. Then run `python scripts/figure.py compare "$WORK/run" "$LOCK" "$WORK/report.json" "$WORK/a.json" "$WORK/b.json"`. A nonzero exit blocks release. A zero exit still requires manual semantic review in science.md. No threshold substitutes for a claim audit.
4. Archive the contract, source and environment manifest, plotted rows, editable scripts, SVG/PDF/PNG where applicable, caption, lock, original reports and signed disposition. Keep this archive private. Rebuild in a new directory if inputs change. Compare numeric rows and visual content on replay, since PDF dates may differ.

Run `python -m unittest discover -s tests -v` for synthetic regression tests. They exercise comparison logic without providing independent reader evidence.
