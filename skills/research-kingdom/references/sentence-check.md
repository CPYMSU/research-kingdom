# Every sentence on the page has to work

A sentence can be true, grammatical and short and still leave its reader with nothing. This often happens at a length limit. An editor cuts a subject here and a comparison there. Every fact survives in some form, and the passage turns into notes that only the editor can decode.

**Leave points out, and finish every sentence you keep.** Readers can do without a secondary result, or find it in the longer document. A result in a sentence they cannot use is lost to them, and they begin to doubt the sentences around it.

Hold abstracts, main text, captions, notes, slides, letters and reports to one test. A reader who knows the field, and has read only this document up to this point, can tell

- who or what the sentence is about, and what it does or is;
- what a comparison is made with, and over which period;
- what a number counts, in which unit and out of how many;
- what each code, symbol and shortened name stands for;
- how the sentence follows from the one before it, where its meaning depends on that.

In a fictional study of ferry fares, an abstract over its limit might say

> **Clipped.** The test required six piers. Four reported. The night slope missed the threshold.

> **Usable.** We planned to compare fares before and after the bus depot closed if at least six piers had kept records. Only four had, all on the north shore, so the comparison speaks for the north shore alone, where fares fell by a tenth.

Leaving the comparison to the appendix is just as good when no conclusion of the abstract depends on it.

## Plan the space before writing

1. Count the wording that is fixed, such as formal statements the author has approved. Subtract it from the limit.
2. Decide how many findings fit into the rest at their natural length, each with the comparison, unit, period and definitions it needs. Take them in the order in which the argument needs them.
3. If too little room is left, tell the author before editing. Give the limit, the length of the fixed wording and the room that remains. Offer the real choices, which are to shorten the fixed wording, move named findings to the longer document, or report fewer findings.
4. Remove whole points. Start with repetition, continue with detail that the longer document gives at an exact reference, and then drop secondary findings. A claim and the contrary result that limits it stay together or leave together.
5. Record each point removed and where a reader can find it. This record settles the removal. Later editors need no new [`EVIDENCE` flag](paragraph-review.md#coordinate-local-edits) for it and have no reason to squeeze the point back in.

Never gain space by deleting a subject, a verb, the other side of a comparison, a unit, a period, a denominator, the definition of a term still in use, or a word that joins two facts, such as *because*, *only* or *when*.

## Compare each change with what it replaced

Read the old and the new sentence side by side. If the old one was easier to follow, or told the reader something that neither the new one nor its neighbours supply, go back to the old sentence and repair that. A finding that asked for the change does not justify a sentence that says less.

```sh
python scripts/sentence_check.py compare old.docx new.docx
```

The command pairs the changed paragraphs and shows which words disappeared. It marks a lost comparator, period, unit, joining word or definition, a missing name for what one observation is, and passages cut into clipped sentences. Rewritten paragraphs can carry the same information in other words, so read each marked pair before you decide.

- Leave clear sentences outside the assigned items as they are. A need for space is no reason to shorten them.
- Split a long sentence only if each part stands by itself and the reader can still see how the parts are related.
- Keep a technical term unless its replacement means the same thing. "Pier–hour pairs" cannot become "slots" in a document that never says what a slot is.

## Search the final text

```sh
python scripts/sentence_check.py scan final.docx --known HS,PXRT
python scripts/sentence_check.py scan final.docx --decisions kept.json
python scripts/sentence_check.py gate final.docx
```

| The search lists | The reader's question |
| --- | --- |
| `undefined-code` | What does K1 stand for? |
| `no-comparator` | Relative to what, or higher than when? |
| `no-antecedent` | Which test, whose threshold, the top ten of what? |
| `bare-count` | What does 41/67 count? |
| `unexplained-doubt` | What makes the authors cautious, how large is it and what still holds? [Replace the doubt with its analysis](paragraph-review.md#remove-defensive-prose). |
| `bare-verdict` | Why did the test come out this way, and what follows? [Finish the analysis](paragraph-review.md#no-result-is-left-at-its-verdict). |
| `catalogue` | Which explanation does this paragraph decide? If none, [move the entries to the appendix](taste-first.md#a-fact-has-to-earn-its-place). A proper report of an estimate can stay. |
| `clipped-run` | How do these three short sentences belong together? |
| `bare-page`, `mixed-terms` | Page 3 of which file? Why do two regional vocabularies alternate? |

Repair the sentence, or keep it and say in `kept.json` why a reader can use it. That file maps the ID of a listed sentence to the reason. "Checked" is no reason. The command exits 1 while a listed sentence has no reason. The [delivery review](delivery-review.md) runs the same search and accepts no round with an unanswered sentence.

The list shows where to look first. In one trial it contained about a quarter of the sentences to which a careful reader had objected, so an empty list says nothing about how the text reads.

Someone who neither wrote nor edited the text therefore reads the final version from beginning to end and lists every sentence they could not use without asking the author. The delivery review asks its reader of the whole text for this list. An entry becomes an open finding, unless this same document supplies what the reader missed and you can quote the passage.

## Close a finding when the problem is gone

A changed text shows that work was done. A finding is resolved when someone who edited no version of the text goes back to the original objection, checks it against the final file and quotes the passage in which the problem no longer occurs. An explanation in another document does not help a reader who has only this one.

Sometimes the trouble lies in wording that only the author may change. Show the author the sentence, say what a reader cannot tell from it, and propose a replacement. The finding stays open as `ask_author`. If the author keeps the wording, record `kept_by_author` and cite the author's own words.

## Report to the author by the same standard

The author did not follow the work step by step. Write the report in the author's language and hold it to the test above.

- Begin with what changed for the reader and what is still wrong.
- Name the document with every page number, as in "Dissertation, page 24".
- For each check, say what was compared, what came out and what was changed as a result. "Nine passages were reviewed" leaves the author asking what happened to them.
- Explain labels that belong to the workflow, such as rounds, item numbers and roles, or leave them out.
- Make the counts add up, and say where categories overlap.
- Write *solved*, *changed and not yet checked* or *still open*. "Handled" could mean any of the three.
- Keep to one written standard. In Chinese, for example, 資訊 and 字元 belong to one regional vocabulary, 信息 and 字符 to another.

`python scripts/sentence_check.py scan report.docx --report` also lists page numbers that name no document.
