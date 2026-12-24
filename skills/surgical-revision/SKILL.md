---
name: surgical-revision
description: Surgical (外科手術級) manuscript revision in response to editors and reviewers. Change only what a review item asks for, at the place it concerns, with the fewest words; verify every reviewer claim against the authors' own files first; mark each change in yellow with a comment naming its item; leave unraised wrong numbers unchanged but marked red for the author; produce highlighted and clean Word copies, a change ledger, a machine check and per-recipient replies. Use for major/minor revision, R&R, 審稿意見修改, 修回, 最小化修改, 黃色高光, 回覆審稿人.
license: MIT
metadata:
  author: "Peiyuan Cai (CPYMSU)"
  version: "1.1.0"
  companion: research-kingdom
---

# Surgical revision

A surgical revision answers the review and nothing else. The submitted paper is the authors' settled work; the decision letter is a list of specific requests. Every changed word must answer a named request, and every request must receive a verified answer: a change at a stated location, or a reasoned reply.

This skill supplies the discipline and the tools. Judgments about what each request means for the science come from the [Research Kingdom](../research-kingdom/SKILL.md) committee and its [revision-opinions file](../research-kingdom/references/revision-opinions.md); letters follow its [reviewer-response guide](../research-kingdom/references/reviewer-responses.md). Where the two differ, the author's explicit instruction prevails, then this skill's rules for edit scope, then Research Kingdom's rules for judgment.

## The rules

1. **One baseline.** Compare against the version the reviewers read (the journal's copy when it differs from the authors' file). Lock its SHA-256. Every highlight, comment, page and line refers to that baseline and to the final rendering of the revision.
2. **The restore test.** For each proposed change ask: if the original wording were restored, which named request would remain unanswered? If none, do not change it. Changes follow a correction into dependent passages (abstract, captions, conclusion) only where the same claim would otherwise contradict itself.
3. **Fewest words, right place.** Edit at the sentence the item concerns. Keep the title, section structure, models, equations, figures, tables and all other wording as submitted unless an item requires the change. A requested title change needs the author's separate approval.
4. **Colours.** Yellow: text changed for a review item, each with a Word comment `[item IDs] what changed and why`. Red: a number in the submitted text that the authors' data do not reproduce and that no reviewer raised; it is **not** changed, only marked and listed for the author with its reproduced value. A later revision round may use green for its own changes. Tell the author that red marks are visible if the highlighted file is uploaded as is.
5. **Nothing unrequested.** No analyses, estimates, references or sentences that no item asks for, however useful. Offer them in the plan for the author to decide. Non-numeric errors no one raised (a typo, an inconsistent metric) go to the author's list, not into the text.
6. **Requested new analysis.** When an item explicitly asks for a robustness check or a new specification, write the minimal specification first, register it before computing, get the author's approval, then run it. Report the result whatever it is. A failed later check qualifies an established result (state whether it changes size, scope or direction); it overturns only when an informative test contradicts the direction.
7. **Verify before conceding.** Itemise the decision verbatim with stable IDs. Check every number, count and "the paper omits" statement against the manuscript, supplement, data files and project records, with an independent second check that tries to refute the first. Classify each as correct, partly correct, incorrect or unverifiable.
8. **Say where it was already reported.** When a reviewer says a result is missing and it was in the supplement or data files, the reply gives the exact location; move or state it in the main text or abstract only when the item asks for that. Never apologise for an omission that did not happen, and never deny a real one.
9. **Replies claim only what was done.** Answer first, then the change, then its location (section, page and line of the final highlighted PDF). Attribute a change only to the reviewer who asked for it. Acknowledge praise briefly; a rating alone needs no change. Keep internal deliberation, review-system terms and private notes out of all letters.
10. **Author authority.** The author decides the core claim, the abstract's meaning, the title, which requested analyses to run, declarations, and whether anything is sent. This skill prepares; it never uploads or sends.
11. **Explain a questioned result.** When an item doubts a result, the new sentence says what the result measures, what produces it and what still holds. A caveat without its reason leaves the item open and brings the same question back in the next round. Take the [analysis behind the doubt](../research-kingdom/references/paragraph-review.md#remove-defensive-prose) from the authors' files, check it under rule 7 and keep the number that prompted the caution. Sentences that no item concerns stay as submitted, even when they sound defensive. To find such sentences in the new text only, run the [reply check](../reviewer-acceptance/scripts/check_reply.py) with `--previous` and the version the reviewers read.

## Workflow

0. **Set up a revision folder** beside the paper: `sources/` (baseline, supplement, data, decision letter — copied, with `SHA256SUMS.txt`), `text/` (extracted text with numbered paragraphs), `reviews/`, `committee/`, `build/`, `out/`, `checks/`, and a `README.md` in the author's language.
1. **Itemise the decision** into `reviews/REVIEW_ITEMS.md`: verbatim text, stable IDs (`ED.n` editor, `R1.n` … per reviewer, English and rating items too), dates, and an overlap map so one verified repair can answer several recipients.
2. **Verify the claims** (rule 7) into `committee/claims_ledger.json` with sources. Use [the verification guide](references/claim-verification.md).
3. **Decide each item.** Run the Research Kingdom committee (isolated Chair first reading, seven specialists, liaison) or, for a small decision, a Chair-only pass. The Chair writes `REVISION_OPINIONS.v001.md` from [the surgical template](assets/revision-opinions-surgical.md): disposition (Adopt / Adapt / Decline / Defer), the smallest change and its location, whether new analysis is needed, and the reply gist. Record the author brief, including the author's exact words.
4. **Author gate.** Show the author the plan in plain language with the decisions only they can make. Do not edit before the author confirms the brief and any requested analysis is approved.
5. **Run approved analyses** under rule 6; add results to the claims ledger.
6. **Write the edit plan** `build/edits.json` (format: [edit plan](references/edit-plan.md)); one entry per change, each naming its items, plus `mark` entries for red numbers.
7. **Apply:** `python scripts/apply_edits.py build/edits.json --out-dir out` writes `<stem>_revised_highlighted.docx` (yellow + comments + red marks), `<stem>_revised_clean.docx` and `<stem>_revision_ledger.json`. Equations, tables and figures are never re-typed: the engine edits runs in place and refuses an edit that cuts an equation.
8. **Check:** `python scripts/check_revision.py out/<stem>_revision_ledger.json --items <all IDs> --out checks/revision_check.json` must pass. Then render both copies to PDF, look at the changed pages, and confirm the comment count and anchors in Word. Follow [the checklist](references/checklist.md).
9. **Replies.** One separate file per recipient (each reviewer, plus the editor when the decision carries editor comments), never one combined letter for upload, in the journal's response format (for MDPI: Summary; Questions for General Evaluation with that reviewer's ratings; point-by-point Comment N verbatim / Response N with "Revised text (section, page)" quotes cut from the clean copy; Quality of English Language). Build them from the ledger and opinions file with a script; page and line from the final highlighted PDF. Every revision a letter quotes must carry that recipient's item in its margin comment. Re-check locations and re-export PDFs after any later change.
10. **Verify author meaning before packaging.** Follow the author check in [the checklist](references/checklist.md) on both copies and the final rendering. Repeat after later edits.
11. **Package and record.** Highlighted and clean copies, replies, supplement if changed, the author's three-column table (comment / response / revision) and the red-number list, with a README. State what is prepared, what is checked and what awaits the author. Nothing is sent.

Run `python scripts/test_surgical.py` after changing the scripts. Scripts need `python-docx` and `lxml`.
