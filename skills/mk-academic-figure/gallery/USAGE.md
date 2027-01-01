# Reuse a case

Use Python 3.10+ in this directory. Choose by the economic contrast. Search by case ID, journal, method or Chinese label. The source field in index.json is a zero-based position in sources.json. Each article link refers to the inspected version. Where styles differ, the associated figure is a conceptual reference. The examples do not reproduce published estimates.

1. Compare the design with a rival from [the selection guide](../references/cases.md). Record the unit, sample, identification, reference, transformations and interval definition. Choose the smallest suitable panel set.
2. Copy the corresponding JSON outside the checkout. Export all arrays from verified result tables. Replace the English title, units, note and series names. Set synthetic to false only for actual data, and replace source with a versioned evidence identifier. Preserve the mapping to code, keys, sample flow, exclusions, source hashes and interval construction separately. Keep raw and transformed data separate. Do not send private sources to GitHub.
3. Run `python engine.py event_study --data /path/to/verified.json --out /path/to/new-run`. Omit --data only for the teaching example. Use --png-only for fast iteration. The default also emits SVG and PDF. Existing files are protected. PNG previews are 160 dpi. Use vector output for publication and inspect the final print size and glyphs.
4. Each plots/NAME.py exports draw(fig, axes, panels) and imports the shared engine. Load it through engine.py. To adapt to different panel counts, currencies, ratios, languages or figure widths, keep a versioned copy of the module, engine and schema and update tests. Install appropriate fonts and configure Matplotlib for non-Latin labels. Do not remove validation to force a mismatch through.
5. Compare plotted values with the original result. Run the [scientific audit](../references/science.md). Re-estimation, interval calculation, geocoding, inference and author approval are separate tasks.

## Data fields

The example file specifies required keys and series counts. Arrays can change length together. Keep every value finite. Do not fill unobserved periods with zeros or connect gaps without disclosure.

| Field | Meaning |
|---|---|
| id, synthetic, source | Case ID, Boolean teaching flag and source reference |
| title, note | Display text and statistical definition |
| panels | Ordered array of panels with xlabel, ylabel and x |
| series | Array of names and y values. Ordered curves need ascending support. |
| lo, hi | Absolute interval endpoints in plotting units. Supply both. |
| fit | Fitted values aligned to x. Supply estimates from the analysis. |
| vline, hline | Reference in axis units. Check eligibility and omitted periods. |
| labels | Unique category names in the same order as forest estimates |
| matrix, x, y, scale | Regular grid with rows running south to north and columns west to east. The scale is the colour legend. |
| boundary | One east coordinate for each north coordinate. Real polygons need a geographic renderer. |

## Compute and independent reading

For MK Research Compute first reconcile original keys, manifest, estimator, intervals and sample. Use its release-approved result as input to a documented conversion script. For adjacent-year sign counts use the existing panel adapter. Preserve the evidence path and conversion digest. JSON schema validation alone does not verify scientific meaning.

Run a separate `python engine.py event_study --data /path/to/verified.json --neutral --out /path/to/screen` for a private PNG without the gallery header, title and note. Check remaining labels, reference marks and legend for leaks. Restore necessary statistical definitions in the neutral sheet, including an explicit synthetic warning for any teaching run. Keep the normal figure for comparison. Never give a reader the gallery, filenames, article references, original caption, source or template ID.

Use [external mode](../references/replay.md) to bind the screened PNG, evidence file and editable source archive to a private contract. Include engine, case module, inputs and versions in the archive. Only distribute the renamed clean packet. Retain two independent responses and audit disagreement. A preview or smoke test cannot stand in for a blind reading.
