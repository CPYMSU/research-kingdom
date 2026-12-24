# Which evidence belongs in this revision?

Use this for repeated revisions, inherited drafts or an author asking which analyses a reader needs. Keep the decision in the existing [revision record](revision-opinions.md), with the [four necessity questions](revision-opinions.md#check-each-highlight). For an isolated wording change a single entry is enough.

## Reconcile the history before writing

For each contested claim or analysis, compare the original design, the actual submission read by this recipient, the author’s later decisions and the latest draft. Identify its earliest documented location and purpose. Distinguish who proposed, implemented, reported and requested it. A timestamp or the first file containing a term alone cannot identify the person who originated it.

Separate a decision about wording or location from the status of the underlying evidence. A deleted passage stays out by default. A later request that directly questions that evidence warrants a scoped answer. Record what changed, the specific item and the minimum repair under the current authorization. A request for review alone cannot authorize changes to the manuscript. Never suppress a material contrary result, an analysis promised in a protocol or a required disclosure to make the case look stronger. If the authorized text cannot convey the result faithfully, flag the conflict and the narrower supportable wording.

## Choose by the inference at stake

1. Link the objection to one step of the [argument](claim-support.md). If it concerns an omitted qualification or an unsupported claim, first consider narrowing that claim. A new empirical exercise earns space when it can resolve a specific ambiguity or materially bound the inference. Permission to explore does not by itself make an exploratory result a primary finding.
2. Preserve the original comparison and all consequential counterevidence. For a change of method, distinguish the quantity each method targets, units, observations, exposure, controls, weights, missing values and dependence. Change one feature at a time where possible. Agreement in point estimates alone cannot establish equivalence. Keep alternative explanations open when their distinguishing evidence is unavailable.
3. Decide the minimum destination. Readers need the decisive result and limits next to the claim. Reproducible supporting detail can go in a cited supplement. A recipient may need an explanation of a choice or a pointer to an existing result. Exploratory work with no bearing on the published inference appears in no document, however the topic came up. Its data, code and log stay in the project. [Sort it](reviewer-responses.md#argue-the-authors-case) by the claim it bears on, never by the direction of its result. Respect stricter disclosure requirements.
4. Reconcile old and new versions. Name what was previously reported, what was newly checked and what changed. Check the final text, figures, captions, tables, notes, graphical abstract, supplements, cover and separate replies. Look for both accidental restoration and unintentional disappearance. A quotation of a criticism cannot serve as the answer.

## Optional local check

Use `python scripts/revision_scope.py path/to/plan.json` with a private plan if multiple deliverables can drift. Files resolve relative to the plan. Enter the SHA-256 of each source after checking its identity. Include the original, submitted and prior versions that matter. Give each reader-facing file its own ID. The following fictional plan illustrates the format. Replace the sample hash with the actual digest.

~~~json
{
  "sources": {"submitted": {"path": "prior.docx", "sha256": "REPLACE_WITH_VERIFIED_DIGEST"}},
  "outputs": {
    "paper": {"path": "clean.docx"},
    "letter": {"path": "reply.docx", "skip_styles": ["QuotedReport"]}
  },
  "items": [
    {"id": "R2.1", "aliases": ["transfer counts", "transfer totals"],
     "history": "Original appendix, shortened in the prior round",
     "basis": "reviewer", "reason": "R2.1 asks which events the counter records",
     "required": {"paper": ["body"], "letter": ["body"]},
     "allowed": {"paper": ["table"]}},
    {"id": "X1", "aliases": ["holiday simulation"],
     "history": "Private illustration", "basis": "internal",
     "reason": "Different calendar and no bearing on the weekday comparison"}
  ]
}
~~~

Bases are `author`, `reviewer`, `correction`, `evidence` or `internal`. Each required destination must contain a listed alias in every named surface. Allowed surfaces are additional and optional. Unlisted destinations and surfaces are checked for unexpected mentions. Use `["*"]` for any surface. Internal items have no reader-facing destinations. Match aliases as phrases, including abbreviations and rewordings separately.

The checker reads UTF-8 text, TSV and Markdown by line, or DOCX paragraphs by surface (`body`, `table`, `caption`, `header`, `footer`, `note`, `comment`, `drawing`). It reports matching block locations and digests. A caption style ID containing “caption” identifies a caption. Other styled captions can appear under body. Exclude a reviewer quotation only by its verified paragraph style ID. Inspect those exclusions. A nonzero exit indicates mismatched decisions or invalid inputs.

This is a literal check on named evidence. Inspect the rendered copies for paraphrases, signs, meaning, graphics and any unparsed content. Check changed pagination and quoted text before delivery. Keep the plan and results private.
