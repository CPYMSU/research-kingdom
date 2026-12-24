# Edit plan format

`build/edits.json` lists every change in the order it is applied. `scripts/apply_edits.py` reads it; its docstring is the full reference.

```json
{
  "baseline": "../sources/submitted.docx",
  "baseline_sha256": "…",
  "comment_author": "Authors",
  "highlight": "yellow",
  "edits": [
    {"id": "E01", "items": ["R1.1", "R3.1"], "op": "sub",
     "para": "Deferring equipment replacement always magnifies",
     "old": "always magnifies", "new": "can magnify",
     "comment": "Two of the 95 episodes show no magnification (Table S3).",
     "finding": "C04. Episodes 31 and 77 in Table S3."},
    {"id": "E02", "items": ["ED.3"], "op": "ins_after",
     "para": "in 58 of 95 episodes", "anchor": "in 58 of 95 episodes",
     "new": " (54 of 95 without trimming extreme unit values)",
     "comment": "Untrimmed count, previously in Supplement S3, now stated."},
    {"id": "N01", "items": [], "op": "mark",
     "para": "Spearman", "old": "rose with currency recovery (0.21", "part": "0.21",
     "color": "red", "comment": "Not raised by the reviewers. Reproduced value 0.18. Left as submitted."}
  ]
}
```

- `para` is a fragment that occurs in exactly one paragraph at the moment the edit is applied (after earlier edits).
- `old`, `anchor`, `start` and `end` must occur exactly once in that paragraph. Straight and curly quotes match each other.
- `new` may use `<i>`, `<b>`, `<sub>`, `<sup>`, and `⟦…⟧` to keep an equation from the replaced span; a new equation is never typed into text.
- Operations: `sub`, `sub_between`, `sub_to_end`, `ins_after`, `ins_before`, `delete`, `rewrite`, `new_paragraph_after`, `new_paragraph_before`, `mark`.
- Every text change names at least one item. `mark` changes no text, needs a `comment`, and is the only operation allowed without an item.
- `title_change_approved: true` is allowed only with the author's recorded approval.
- `finding` names the verified finding that made a sentence weaker, usually an entry of the claims ledger. `check_revision.py` fails an edit that adds words of doubt such as “may”, “is associated with” or “cannot establish” without it. If the words carry no doubt about the claim, say so in this field. It stays in the ledger and never reaches the reviewer.
- Comments read `[R1.1, R3.1] …`. Write them for the reviewer: what changed and why, in one or two sentences.

Several items answered by one sentence share one edit with several IDs. One item needing changes in several places gets several edits with the same ID.

## new_table_after

A captioned three-line table after the paragraph named by `para`, for a reviewer who asks to see results in the main text (for example a robustness summary drawn from the supplement). Fields: `caption` (markup), `rows` (row 0 is the header, bold), optional `footer`, `width` and `indent` in twips (the text column; MDPI: width 7858, indent 2608), optional `widths` (fractions) and style IDs `caption_style`, `cell_style`, `footer_style` (MDPI defaults). The comment anchors on the caption. Every cell is highlighted. The check allows the table count to grow by one per such edit and treats cell and footer paragraphs as new ledger paragraphs. Use non-breaking spaces inside "p < 0.001" to keep it on one line. Cite the table in the text before it ("Table 1"), and render the page to check the layout.
