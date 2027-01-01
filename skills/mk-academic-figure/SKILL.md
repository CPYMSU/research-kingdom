---
name: mk-academic-figure
description: Design, render and audit research figures, reconcile economic estimates with MK Research Compute, and run independent blinded figure readings. Use for academic plots, mechanism diagrams, figure contracts, figure-only inference, 科研绘图、論文插圖、圖形科學審查、盲測. Standalone or called from Research Kingdom.
---

# MK Academic Figure

Use the researcher's language. Run independently. Resolve files relative to this directory. Keep private work in a new directory outside the checkout. For an assessment inspect only and write findings separately. Never edit the manuscript or trigger estimation, grading, publication or approval implicitly.

1. Choose plan, local edit, render, audit or blind test. Preserve editable sources and the author's claim status. With only an image, report visible problems and unverified data. For a local fix preserve the existing backend and inspect the affected export. For full review use [science](references/science.md).
2. Coordinate the profiles in agents/*.toml. Read selected developer_instructions and give each worker its permitted inputs, task, separate output path and acceptance criterion. Use real fresh workers where permitted. Record who actually ran. Shared-context role play may help with ordinary checks but cannot count as blind. Never give a blind worker this entry, the private run or inherited history.
3. Start scientific_editor with the question, evidence and author-supplied passage. econometrician reconciles inputs before plotting. figure_architect chooses panels using [cases](references/cases.md). mechanism_designer handles conceptual arrows. visual_designer sets physical size. plot_engineer renders. reproducibility_auditor independently replays. For a blind test dispatch figure_reviewer twice in separate isolated sessions using only the [reader instructions](references/reader.md) and clean packet. Follow [replay](references/replay.md) and [adjudication](references/science.md) before reporting.
4. For a requested calculation resolve installed `$mk-research-compute` and its protocol. Send locked units, keys, split, seed, design, tolerances and authorized paths. Keep expectations out of discovery. Accept existing evidence when no new run is authorized. For complex layout, vector placement or equilibria optionally delegate to `$research-figures`. Neither companion is required. Do not loop back to a parent.
5. Return a per-panel evidence ledger, exported files and editable source, caption, exact rerun and environment, reader records, defects and disposition. Separate visual legibility, numerical fidelity, interpretation, identification and replication. Say what remains unverified. In Research Kingdom send the report to research_visuals with claim IDs and locations. Preserve negative findings and contrary readings. A blind match carries no academic points.

## Economics gallery

For journal examples, visual references or reusable economics templates, open the [Top Five gallery](gallery/README.md). Search `python gallery/engine.py --search DID` or read gallery/index.json by question. Follow [reuse and isolation](gallery/USAGE.md). Select by estimand, inspect only matching previews and note the source figure and adaptation. Treat all supplied numbers as synthetic. Transfer verified results through a documented conversion. Render with the chosen module and inspect at print size. Use external mode for screened blind packets. Keep the gallery and paper references away from readers.

Quick start with Python 3.10+, Matplotlib 3.7+ and Pillow. From this folder run
`python scripts/figure.py build examples/estimates.csv examples/estimates.json /tmp/new-figure-run`
with a fresh destination. The example is synthetic. See [replay](references/replay.md) for compute, external plots and tests.

For $mk-research-synthesis handoffs, inspect competing mechanisms under identical axes and preserve disputed edges and uncertainty. Return separate display findings to its coordinator. Never share theory keys or use the same reader sessions across the two protocols.
