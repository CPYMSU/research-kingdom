# Commands and handoffs

From the installed skill root use Python 3.10+ and a fresh private directory. No network or additional Python package is required for the local checks.

```sh
WORK=$(mktemp -d)
python scripts/synthesis.py discover examples/portfolio.json "$WORK/run"
python scripts/theory.py examples/portfolio.json examples/theory.json "$WORK/check.json"
# The fictional exercise deliberately returns 1 (hold).
python scripts/blind.py freeze examples/plan.json "$WORK/sealed"
python -m unittest discover -s tests -v
```

Read report.md, synthesis.json and theory-draft.json. The example uses five fictional notes with explicitly assumed equations in portfolio.json. Inspect examples/theory.json for a filled candidate. The held-out values in this repository are public teaching inputs. They cannot support an independent prediction claim.

For an actual run, fill and lock the private project as described in [the protocol](blind.md). After independent sessions and release by the custodian run

```sh
python scripts/blind.py judge "$WORK/sealed" "$LOCK" "$RESPONSES" "$HOLDOUT" "$WORK/judgment.json"
```

Use the externally recorded LOCK and actual paths. Both judge and theory return 1 on hold. Invalid input raises an error and produces no valid disposition. A zero exit calls for independent semantic review. Discover can complete with blocked models. Inspect each status. Keep a separate record of actual vs planned checks, errors and skipped tools.

## Research Kingdom

Return kingdom.json and the completed theory record to the coordinator only. Map each retained finding to the source quotation, kind, restrictions, rival and branch. For a thesis derive claims for defence, achieved or target, and for a book chart what changes in the reader's understanding. Keep the proof order apart from the reading order. Populate the existing long_form.py card from original study files. Use OPEN for missing evidence, READY for unwritten supported reasoning and WRITTEN only for an actual author passage. Never substitute kingdom.json for a completed card. Recheck the assembled manuscript through the parent workflow.

## MK Research Compute

Resolve the installed skill by exact name mk-research-compute. Read its protocol. compute.json names unresolved contrasts. Add authorized input paths, hashes, units, population, exclusions, method, split, seed, tolerance, environment, budget and destination. Send no expected answer or holdout to discovery. Retain the returned manifest, sample flow, estimates, dependence assumptions, uncertainty, contradictions and replication status. Block unsupported equations. For non-panel designs verify original result mappings separately.

## MK Academic Figure

For authorized figures resolve mk-academic-figure. Pass the scoped claim, units, verified result files, actor and arrow ledger, conditions, competing predictions and print width to its coordinator. Use the gallery only for design. The following executable adapter is limited to the adjacent-year sign-count example. Set COMPUTE and FIGURE to the two installed roots. Figure rendering needs its own dependencies.

```sh
python "$COMPUTE/scripts/panel.py" --demo --out "$WORK/states"
python scripts/synthesis.py panel "$WORK/states" "$WORK/counts.json"
python "$FIGURE/scripts/figure.py" panel "$WORK/states" "$WORK/counts.json" "$WORK/plot"
```

Never use counts as evidence for the hypothetical recovery model. For other models supply the verified estimate table or an external editable diagram with hashes and provenance. Use different readers and anonymous packets for figure and theory tests. Missing companions leave those checks pending and do not prevent a standalone synthesis.
