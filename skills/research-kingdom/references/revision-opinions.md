# Review findings and revision decisions

For an internal manuscript clearance decision, also apply the [strict six-question review](readiness.md) to the locked version. Keep this separate from academic scores, author decisions, historical replays and any journal verdict.

Use a standalone, versioned revision-opinions file before an authorized manuscript edit. The Chair prepares it after reviewing the material findings and before the writer or a delegated editor starts changing the draft. For a short edit, one well-specified entry can cover the requested scope. When the author asks for revision advice alone, deliver the file as the proposed revision plan.

## Prepare the file

Use the [revision-opinions template](../assets/evaluation/revision-opinions.md). Record the work ID, locked source version and digest, authorized scope and intended destination, and the applicable confirmed proposition and author brief. For several artifacts, identify each affected file and where the same claim appears. Link each opinion to its original review, author request, or a finding checked during preparation.

For every material opinion, give it a stable ID. Identify the location and the consequence for the argument, evidence, or reader. State the Chair's disposition and why. Adopt a supported request as given, adapt it to address the underlying issue, decline it with the reason, or defer it pending a named check or decision. For adopted or adapted items, specify the concrete change, the responsible editor, the intended scope, and how the finished draft will be checked. Routine edits within one assigned passage can share an item.

Use the confirmed author brief for requirements and the approved proposition for the research claim. The revision-opinions file records decisions about the work to do. Writing authorization comes from the author. Follow the existing author workflow for a change to the approved proposition, a material new author requirement, or a request beyond the authorized scope.

## Keep the repair local

Identify the baseline for comparison separately from the current draft. Preserve unaffected wording, organization, equations, estimates, figures and formatting. Follow a correction to dependent passages and outputs only where consistency requires it. An instruction about abstract prose applies to that prose. Treat a graphical abstract, its source file and alternative text as separate items.

For a contested analysis, trace the [claim and its prerequisites](claim-support.md), then [reconcile earlier inclusion and removal decisions](revision-scope.md) across recipient files. Preserve required contrary evidence and name what the new round actually changes.

### Check each highlight

Compare each proposed edit and each final highlight with the designated original. Test changes separately even when they share a sentence, highlight or review ID. For an insertion, consider removing it. For a deletion, consider reinstating the original passage.

| # | Question | 每一處高光都要逐項檢查 |
| --- | --- | --- |
| 1 | Would restoring the original introduce an error in the data or statistical interpretation? | 恢復原文是否會導致數據或統計解釋錯誤？ |
| 2 | Would restoring the original leave a reviewer’s comment unanswered? | 恢復原文是否會導致審稿人的意見沒有得到回答？ |
| 3 | Would restoring the original lead to an inference beyond what the evidence supports? | 恢復原文是否會造成超出證據支持範圍的推論？ |
| 4 | Did the author or professor explicitly request this change? | 這是否是作者或教授明確要求的修改？ |

**If all four answers are no, restore the original. 如果四個答案都是否，就應該恢復原文。** In an authorized revision, restore the content in both the clean and marked drafts and remove any obsolete annotation. In a read-only review, identify the change to undo without editing either file.

Questions 1 and 3 need evidence. Name the table, the source or the calculation that shows the error or the gap. A reviewer's doubt answers neither. For question 2, a reply that shows why the claim stands answers a comment without an edit. A change that makes a claim weaker needs a yes to question 1 or 3 with its evidence, or the author's explicit request.

For each retained change, identify the supporting evidence, unanswered point or explicit instruction in the existing revision record. General editing permission alone does not satisfy question 4. Keep the smallest supported correction within scope. A justified change still has to tell the reader at least as much as the sentence it replaces. [Compare the two](sentence-check.md#compare-each-change-with-what-it-replaced) and start again from the original when something was lost. For example, if a highlighted sentence corrects a reported total and also swaps a synonym, keep the verified correction and restore the original word unless the word change has its own justification.

### Verify the copies and replies

When generating a marked copy, compare against the designated submitted source. Follow the author's or journal's convention for edits and additions. Mark the smallest meaningful change, including the whole corrected quantity when needed. Reconcile comments to the current report IDs, remove obsolete annotations and check that the clean and marked copies convey the same final text, tables, equations and figures. Inspect the rendered result as well as the text difference.

For [editor and reviewer replies](reviewer-responses.md), reuse the verified decisions and locations. If a late change alters pagination or report order, refresh affected citations, comments, indexes and separate letters before delivery.

## Decide external suggestions on their merits

An external review, language model proposal or author-supplied critique is a source of suggestions, not an authority to change the science. Hold each criticism against [the authors' position](reviewer-responses.md#argue-the-authors-case) and name the sentence of the paper that would be wrong if the criticism were right. Tone and repetition add no evidence. Locate each material criticism in the current manuscript; check its original comparison, definition, assumptions and evidence before deciding. Distinguish a genuine readability problem from a synonym preference, a scientific error, a missing source and a request for new research. Adopt the underlying useful correction even when the reviewer's proposed wording is inaccurate. Give the author only the consequential actions in the requested scope; provide exact replacement passages when requested.

Check the semantic effect of a proposed change in a mathematical or statistical statement. For example, in a fictional protocol with an equivalence band from −0.10 to +0.10, a contradiction rule might require an interval to exclude zero and extend beyond the corresponding bound. Rewriting it as requiring the entire interval to lie outside the band changes the rule: [0.04, 0.15] satisfies the first criterion but not the second. Preserve the actual frozen rule and classifications; improve its wording without changing it.

A plausible interpretation of a sign reversal, weighted estimate, denominator difference or market comparison is not an established explanation. Explain the mathematical compatibility or supported economic mechanism; keep the untested account conditional and name the evidence needed if it matters. Do not invent missing subgroup values or reasons for sample exclusions. A change in scientific meaning, hypothesis, protocol, original data or approved CP uses the existing authority path. A purely local expression repair stays within the authorized edit.

Use the existing item IDs and dispositions for this decision, rather than introducing another review system. When a subsequent request is a closeout, check unresolved and adopted items against the new source and report only consequential remaining issues (see [paragraph review](paragraph-review.md#close-a-revision-without-reopening-it)).

## Bind and execute the handoff

In current committee protocol 6 the opinions record is required for writing, including when a flag is removed. The writing check covers a vacant destination. After assembly use [academic function and delivery review](delivery-review.md) to reconcile the original reports, the adopted opinion IDs, new findings and unresolved items in the actual output. An assignment may end before an outside issue is resolved. Preserve the item across rounds. Replay older protocols with their recorded rules.

Save the file before editing as, for example, `REVISION_OPINIONS.v001.md`. Use a current committee record for a new revision. Bind the selected file and version to the locked source, then verify the writing handoff for the named new draft. Run these from the Skill directory or use the installed script's full path.

```sh
python scripts/committee_review.py record-revision-opinions committee.json --document REVISION_OPINIONS.v001.md --version v001 --out committee-for-write.json
python scripts/committee_review.py check committee-for-write.json --for-write draft-revised.docx
```

Give each editor the exact file version, assigned item IDs and source passages. Work on the adopted and adapted items within the authorized scope. If a consequential new issue changes an item, preserve the earlier file, record a revised decision in a new version, and bind it before editing the affected passage. Refer changes involving the approved proposition or scope through their existing approval records.

After drafting, match the new text to the item IDs. For each assigned item record its outcome, its location in the new draft, and the evidence or reading check performed. “The text was changed” is no outcome. An item closes when someone who edited no version of the text checks the original objection against the final file and quotes the passage in which the problem no longer occurs. An explanation in a companion document leaves the item open for a reader of this one. For wording that only the author may change, quote the sentence, say what a reader cannot tell from it, propose a replacement and [ask the author](sentence-check.md#close-a-finding-when-the-problem-is-gone). Report solved, unchecked and open items separately. Explain any incomplete item or material departure. Before delivery, the Chair checks the joins, the disposition record and [each final highlight](#check-each-highlight). Keep the pre-edit opinions as the record of the decisions used for that draft.
