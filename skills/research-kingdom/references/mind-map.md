# A mind map a reader can check

Use this for 思維導圖, 思维导图, 心智圖, карты аргументации or a request to see how a work fits together. Use the researcher's language. Build the map from the actual material. Keep inputs, maps and outputs in the authorized private workspace. A map leaves text, approvals, grades and research classifications intact.

## Plan the reading

Start with [the explanation](mechanism.md). For a branching work, retain one editable map with the working record after any independent first readings. For a brief question, answer directly. Default to a [Mermaid overview and connected detail diagrams](mermaid.md). Give the reader the rendered map and editable sources. Respect requests for a different format. Do the assembly yourself.

- Put the main question above the diagram and a single term for its subject at the centre. Give each branch one term that identifies its part of the question. Group related tasks by their reasoning. A table of contents tells the reader where to look but leaves the connections for them to discover.
- Give each box one term or one complete sentence. Separate each actor’s response, the reason for it, its consequences, the evidence and any counterexample. Give competing paths distinct branches. End with a judgment that answers the central question. Keep every consequential contrary case visible. A proposed channel and a rival can sit side by side.
- Draw a branch for a part of the explanation. Use the separate prerequisite links for logical support. A measured fact can support multiple claims. Refer to the same record each time. Describe feedback using distinct times or states to avoid circular proof. Never treat branch order as causation.
- Check the map in both directions. From the aim, can a reader follow why each choice or deduction matters? From the conclusion, can the reader find the evidence and the first condition that could change the answer? Compare related page, slide and equation locations. State any mismatch explicitly.

## Detailed reading record and optional FreeMind export

Start with the [fictional orchard record](../assets/mind-map/orchard.json) for the schema. Keep longer explanations in the optional reading record below. The command uses standard Python from the Skill directory and refuses to replace files.

```sh
python scripts/mind_map.py /work/argument.json /work/argument.html --mm /work/argument.mm
```

The offline HTML links each finding to its reasoning, sources and numbered prerequisites. The JSON is the editable source for regeneration. The optional FreeMind XML copy supports visual editing in a compatible editor. Edits to that copy do not update the JSON. For a PDF, print the HTML locally in landscape. Inspect the actual pages and working links before delivery. Use local fonts for the writing system.

## Record format

Start from the [claim support format](claim-support.md). Existing records remain valid for that checker. Annotate a **copy** for display. Keep the research identifiers stable across revisions.

- At the top level, add `mind_map` with `language` (en, zh-Hant, zh-Hans or ru), a reader-facing `source` naming the version and `branches`. Use an optional `lead` to explain the central relationship just below the question. Each branch contains a `title` and an ordered `claims` list of IDs. Place every non-root ID exactly once. The renderer assigns the visible numbers.
- Connect branches with an optional `bridge` on a branch. Give `to` as a claim ID in another branch or the root. Write `reason` as a complete sentence explaining why this finding leads to that question. These reading links have no effect on support. A claim's visible number may change when the branch order changes.
- In each claim, use `text` for one proposition, `reason` for the explanation and `kind` for mechanism, observation, comparison, scenario, inference, proof or interpretation. Give the root a `question` and optionally give each finding its own. Put page, table, figure, equation or slide numbers in `evidence` using `family` and `locator`. Use locators a reader can find without internal codes.
- For a mechanism, add `mechanism` with three strings. Give the alternative or baseline in `comparison`, the changed condition in `change` and the actor's decision or system response in `response`. Its outcome belongs in `text`. Use `challenge` for a relevant boundary, counterexample or discriminating comparison. Keep a conditional claim's `assumption` explicit.
- Use `requires` only for actual logical dependencies. IDs within each inner list are jointly necessary for that route. Different inner lists offer alternative routes. All claims must connect to the root. A challenge can cite contrary evidence directly. Give separate conclusions separate maps if they have no common inference.

The renderer checks the recorded graph and marks conditional, open or contradicted claims, including effects on dependent conclusions. It cannot verify sources or choose a mechanism. Check visible wording, direction, scope and evidence by reading. Keep the overview legible on a small screen. If it becomes crowded, group the branches or provide linked subsidiary maps with the same sources. Preserve complete thoughts and essential conditions.
