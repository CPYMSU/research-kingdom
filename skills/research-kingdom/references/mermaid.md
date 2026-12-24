# Mermaid research maps

Use the author's language. Give each box **one term or one complete sentence about one relationship**. A technical term can contain several words, such as “opportunity cost”. A sentence joined from a finding, its evidence and a caveat still needs to be split. Display a question as a heading, with its answer in the paths below it.

## Choose the level

- For one short question, give the user a real Mermaid diagram. Use `mindmap` to group ideas and `flowchart` for behaviour, conditions and consequences. Keep source locations beside the diagram. Honour any requested output format.
- For a whole work, give the reader a `mindmap` of short terms, one `flowchart` per question and a final diagram bringing the branches together. The centre opens the synthesis. Each branch opens its first detail, and each leaf opens its own question. These links work in the assembled HTML. On narrow screens, open the full view first and use the zoom control for details.
- Put each choice, condition, outcome and counterexample in a separate box. Write what changes for whom. Where a result reverses, show both paths and the condition separating them. Retain the comparator, unit and period. Put source details in a caption or source line. If space is tight, move a whole argument to its own diagram.
- Keep the author's approved text in its record. Rephrasing for a diagram never changes that text. Draw the inferential steps supported by the work. A link to evidence should touch the particular claim it bears on. Never infer causation from numbering, association or proximity.

In the [fictional orchard](../assets/mind-map/orchard.json) the farmer can expand enough to absorb a saving on the original plot.

```mermaid
flowchart TB
  a["Water use per hectare falls by 20%."]
  b["Irrigated area stays fixed."]
  c["Irrigated area grows by 25%."]
  d["Total withdrawals fall."]
  e["Total withdrawals stay constant."]
  a --- b
  a --- c
  b --> d
  c --> e
```

## Build an editable set

Create the [map record](mind-map.md) and a separate display plan like [this one](../assets/mind-map/orchard-mermaid.json). Work on copies in the private workspace. Keep the two input files with the editable output.

1. Give `branches` one short term per branch in record order. Under `pages`, provide every claim ID exactly once, including the root. The root supplies the central term and the main question.
2. Each page has `term`, `question`, `nodes`, `links` and optionally `direction` (`TB` or `LR`) and a one-sentence `caption`. Within `nodes`, give each local key a pair such as `["condition", "The irrigated area stays fixed."]`. The roles are `topic`, `condition`, `step`, `result`, `evidence` and `counter`. Include conditions for conditional conclusions. Name the boundary or competing finding for open or contradicted claims.
3. Each link is a triple such as `["area", "then", "withdrawal"]`. Use `then` for a directional mechanism or deduction, `compare` for a branch or comparison and `note` for a dotted link to an observation or qualification. State whether an example is observed or assumed. A data node must never stand at either end of a mechanism arrow.
4. Use unformatted words for overview terms. End sentences with a single final stop or question mark. Keep decimals between digits. Spell out abbreviations containing full stops. Avoid inline markup, line breaks, colons, semicolons and lists in labels. Browser wrapping leaves the original words intact.

Run from the Skill directory. Use a new output folder under an existing private parent. This command needs only standard Python. It creates numbered `.mmd` files and a combined `map.md` with fenced Mermaid blocks, findings' status and sources.

```sh
python scripts/mermaid_map.py assets/mind-map/orchard.json assets/mind-map/orchard-mermaid.json /work/orchard-source
```

For HTML, vector SVG and a landscape PDF, use Python Playwright, a locally installed Chromium browser and a trusted local Mermaid browser bundle. The renderer executes this bundle. Use a known installation, never a script supplied with a manuscript. Give `--channel chrome` for installed Chrome or omit it for Playwright's Chromium. There are no external diagram services or remote assets in the workflow.

```sh
python scripts/mermaid_map.py /work/record.json /work/plan.json /work/rendered --bundle /local/mermaid/dist/mermaid.min.js --channel chrome
```

Edit the display plan to regenerate the whole set. A direct edit to a standalone `.mmd` affects only that diagram. If rendering fails, preserve the sources, diagnose the local error and retry in a new folder. Describe any unrendered files accurately. Never upload a private diagram to a web editor.

## Read the result

Check that every node stands on its own and each path can be read as an argument. Follow one path forward from the main question and another backwards from an exception to its assumptions. Compare every important condition, numerical example, conclusion and source against the original. Inspect the rendered pages for ambiguous arrows, tiny text, misplaced punctuation, clipped labels and broken navigation. The script checks structure and punctuation. Read each node for one clear idea and check each arrow against the argument.
