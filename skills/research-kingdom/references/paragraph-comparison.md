# Compare BonfireAi and a terminal editor by paragraph

Use this workflow when the author requests independent BonfireAi and Codex or Claude Code readings of the same prose. The assigned terminal editor makes local expression decisions after comparing both readings with the source. The Chair decides questions that affect the integrated argument. A comparison can produce an editorial report. Applying any text to a manuscript requires separate writing authorization.

## Pin the source and assign the work

Use the authorized Bonfire research project and its saved refinement draft. Identify the project, file and exact draft revision. Confirm which natural paragraphs are in scope before queuing the run. Pin the manuscript version and the approved proposition and author brief that apply. Use the [shared card](paragraph-review.md#coordinate-local-edits) and evidence locations from the writing handoff. Give BonfireAi and the terminal editor the same source paragraph and applicable constraints, with the neighboring text needed to follow the argument. Include the [zero-tolerance revision rule](paragraph-review.md#remove-defensive-prose) in the shared assignment. Assign the terminal pass by coherent section so editors can work independently and still read each paragraph in context.

Keep original text, proposals and decisions in the authorized workspace. Use the existing Bonfire Research CLI identity and server configuration. Check whether the connected server and CLI support `paragraph-control`. Where that integration or disclosure authorization is unavailable, work with independent results supplied under the existing permissions, or report which side is missing. Report any first reading exposed to the other proposal as provisional.

## Seal the independent reading and compare

1. Read the source, evidence and relevant neighbors before seeing the BonfireAi proposal. Record each paragraph's job, a concrete issue or reason to preserve the wording, and independent replacement text when warranted. Record the terminal Agent that made the reading. Send the first pass with its stable `block_id` and `source_sha256`. This reveals the corresponding BonfireAi result when that work is ready.
2. Read the original and both readings together. Locate any difference that affects the reader, the claim's strength, its material condition, a technical term or the next paragraph. Check disputed wording against the locked source and evidence. If both readings agree, check that the shared judgment follows from the evidence. A failed or pending BonfireAi result leaves that comparison unresolved. Retry failed work when useful and retain the terminal first pass.
3. Give every paragraph a decision, including paragraphs kept as written. Read the chosen text for defensive prose before submitting the decision. Recast any meaningful reservation as a precise condition or warranted implication and remove empty wording. Check joins against the preceding finished text when they depend on it. If a material `EVIDENCE`, `OVERLAP` or `TERM` decision remains open, send the Chair the locator, the relevant difference, its evidence and the decision needed. Resolve that issue before committing the affected wording. Continue comparing independent paragraphs in parallel.

## Record the terminal decision

| Decision | Resulting text |
| --- | --- |
| `adopt` | Use the exact BonfireAi proposal when it meets the paragraph standard. |
| `revise_and_adopt` | Use the terminal editor's final text, including a change to the BonfireAi proposal or the terminal editor's own independently supported wording. Supply `final_text`. |
| `keep_original` | Use the exact locked original when it meets the paragraph standard and the proposals offer no material gain. |

Give a specific `reason` for each decision. Identify the consequential agreement or divergence and why the chosen wording best serves this paragraph. If both supplied versions still contain defensive prose in editable text, use `revise_and_adopt` for the terminal editor's corrected wording and preserve any material condition. Apply the existing rules for direct quotations and exact approved wording. Give the source or evidence location when it resolves the disagreement. Link the original, sealed first pass, BonfireAi proposal, final text and decision by draft revision, `block_id` and `source_sha256`. A changed source requires comparison against the new revision.

Give the Chair the run reference, totals by decision and any unresolved coverage. For consequential disagreements, put the original excerpt, independent terminal reading, BonfireAi proposal and chosen wording side by side, with the paragraph locator, evidence and reasoning. Include flags that need a Chair decision. Routine wording choices remain in the paragraph record. Reconcile recorded decisions against every in-scope paragraph ID and resolve outstanding comparisons before integrating the batch. Report pending or failed comparisons explicitly. One integrator checks the authorized draft against the pinned revision and paragraph hashes and uses the chosen text in a separately named version. Stop editing when the result communicates the research argument naturally, accurately and in full.

## Bonfire Research CLI

Use these commands with a connected server that supports paragraph control. Specify `--block-ids @paragraphs.json` for a selection, using a JSON array of stable paragraph IDs. Omit the option to compare all eligible paragraphs in the pinned revision.

```sh
bonfire-research paragraph-control start --project PROJECT --file FILE --expected-revision REV --card-file card.md
bonfire-research paragraph-control status --project PROJECT --file FILE --run RUN
bonfire-research paragraph-control results --project PROJECT --file FILE --run RUN --limit 100
bonfire-research paragraph-control first-pass --project PROJECT --file FILE --run RUN --items @first-pass.json
bonfire-research paragraph-control results --project PROJECT --file FILE --run RUN --limit 100
bonfire-research paragraph-control decide --project PROJECT --file FILE --run RUN --decisions @decisions.json
```

In `results`, follow `next_after` using `--after` until all pages are read. Read `source_text`, `preceding_text` and `source_sha256` for the independent pass. Fetch the results again after sealing first passes to see the completed `candidate` entries. Check the `source_revision`, `source_version_id` and `stale` status before using finished text. Use `retry` with `--project`, `--file` and `--run` for failed work.

`first-pass.json` is an array of objects with `block_id`, `source_sha256`, `assessment` and, when applicable, `proposed_text` and `terminal_agent`. `decisions.json` is an array with `block_id`, `source_sha256`, `decision`, `reason` and `final_text` for `revise_and_adopt`. Sealed readings and decisions are immutable in a run. Check the evidence and applicable joins before submitting the decision. Exact retries can replay the same submission. Keep these files private and verify that the recorded decisions and remaining counts match the submitted paragraphs.
