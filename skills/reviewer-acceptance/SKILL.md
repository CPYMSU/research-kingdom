---
name: reviewer-acceptance
description: Plan how to get a revised paper accepted on its merits after a major or minor revision, an R&R or a repeated review round. Finds the objection that decides the outcome, picks the strongest claim the authors' own tables support, gives each comment one answer (concede, qualify, show or decline), stops tests that only invite new objections, writes answer-first replies and the editor letter, and rehearses them with blind simulated reviewers calibrated on the last real decision. Use it whenever someone asks how to convince a reviewer, what to do with a second-round report, why a reviewer repeats a comment, whether to add another robustness check, or how to make a claim or reply acceptable, even if they only paste a report and ask "what now?". Also for 審稿人不接受、第二輪意見、怎麼回覆審稿人、讓審稿人接受論點、修回方案、要不要再加檢驗、模擬審稿. For applying edits in Word, highlights and change ledgers, use surgical-revision.
license: MIT
metadata:
  author: "Peiyuan Cai (CPYMSU)"
  version: "1.0.0"
  companion: surgical-revision
---

# Reviewer acceptance

A reviewer accepts a paper when its claim and its evidence match and they can see that in a few minutes of reading. This skill works on those two things: what the paper claims, and how quickly the reviewer finds the answer to each comment. It ends in a plan the author can approve, with the replies, the edits and the editor letter written out. [surgical-revision](../surgical-revision/SKILL.md), if installed, then applies the approved edits in Word.

It gets papers accepted by making them right. It does not hide a result, promise an analysis nobody ran, or present the authors' simulated readers as evidence. That is a practical rule as well as an ethical one: the reviewer has your tables, and one buried number found on their own costs more trust than any reply can win back.

No plan guarantees acceptance. The editor decides and can disagree with every reviewer. Say so to the author.

## 1. Find the objection that decides

Read every round of reports and replies before writing anything. Then answer three questions.

- **What came back?** Match each comment to the previous round. A repeated comment means the last reply failed, however long it was. The usual reason is that the authors added caveats and tests while the title, abstract and conclusion kept the claim the reviewer objected to. Do something different in kind this time: change the claim, bring new data, or show with evidence that the reviewer is mistaken.
- **What went away?** Whatever settled those comments works with this reviewer. Do the same again.
- **Which comment holds up the rest?** If every form item is "must be improved" but there are three comments, one objection usually sits under all of them. Write it in one sentence in the reviewer's terms. The plan is organised around it.

Record what the reviewer has already granted. Those are the points the next version can stand on.

## 2. Audit your own evidence first

List every estimate that bears on the claim, including the appendix and anything the authors ran but did not report. Look for results newer than the draft as well, once now and once before you hand over: a co-author or another session may have answered the open question in the meantime. For each estimate, note its interval under the inference the reviewer accepts and the unit that drives it: drop one region, firm, year or product at a time and see what moves. Read [claim and evidence](references/claim-and-evidence.md) for how to do this and what to look for.

This step changes the plan more than any other. A result that rests on one unit is the first thing a careful reviewer finds on rereading your tables. If you find it first, you can report it, explain what happened in that unit, and often turn the weakness into the most informative part of the paper.

Check every sentence that says data are "not available" against the source's own documentation. Reviewers know the standard sources, and a wrong excuse sinks the reply around it.

## 3. Choose the claim

Write three versions of the central claim, from the one the authors want to the most cautious one. Hold each against the worst row of the paper's own tables. Keep the strongest version that no row contradicts. Then sort the paper's statements into three groups:

| Group | What it means | Where it may appear |
|---|---|---|
| Finding | The evidence supports it in every defensible specification | Title, abstract, conclusion |
| Hypothesis | Plausible, not tested by these data | Theory and discussion, labelled, with the data that would test it |
| Dropped | Contradicted, or resting on one unit or one method | Nowhere as a claim. The result itself stays reported |

Most authors can keep their question and their framework. What moves is the sentence that says what was found. "These data cannot show X, for these three reasons" is a real finding when others use the same data to claim X. State it positively and say who should care. Do not let it slide into "there is no effect": give the range the estimates still allow over the change that actually occurred.

If the authors want a stronger claim than the evidence allows, show them the row that contradicts it and what the reviewer would write next. Then let them decide.

## 4. Give each comment one answer

| Answer | When | What it commits you to |
|---|---|---|
| **Concede** | The reviewer is right | The claim or method changes in the paper, starting with the abstract |
| **Qualify** | Right in part | Name the part that holds and the part that does not, each with its evidence |
| **Show** | The evidence exists or can be produced | Put it in the main text, not only in the appendix |
| **Decline** | Wrong, impossible, or outside the paper | Give the location or the reason, and what you did instead |

Check facts before conceding: reviewers miscount and overlook tables. Check facts before declining too. A comment that mixes a valid point with a mistake needs both halves answered.

## 5. Decide whether to compute anything new

Before running a new test, write the sentence you would put in the paper for each possible outcome. If the claim is the same either way, do not run it. More specifications give the reviewer more places to push, and they look like a search.

What does help is information that answers the question itself: a field that separates the mixed categories, a direct measure in place of a proxy, a longer series. If such data can be had, get them before replying and ask for an extension if needed. Fix the one calculation in advance, and report it whatever it shows.

Anything already computed that changes how a claim reads belongs in the paper, helpful or not. Results that do not change the reading can stay in the authors' files. Tell the author which is which.

## 6. Put the change where the reviewer will look

Reviewers check the title, abstract, headings, the table they quoted and the conclusion. A concession that lives only in the reply or the appendix counts as no change.

- Use the narrower claim in the abstract, the introduction and the first paragraph of the conclusion.
- Remove the contested term from the title, headings, captions, figures and keywords, not only from the text.
- Put the comparison the reviewer asked about in one main-text table or figure, with the inference they accept.
- Move untested explanations out of the results.
- Match every "must be improved" on the form to one visible change.

Leave settled text alone. New sections open new questions.

## 7. Write the replies

Read [reply patterns](references/reply-patterns.md) before drafting. In short: the first sentence answers the comment, the next ones say what changed in the paper and where, and one quotation shows it. Write relative to the version this reviewer read, not to your internal drafts. Put your own bad news in the reply before the reviewer finds it. That includes any weakness you were about to mention only to the author, such as a rule fixed after the programme had already started: if the author should know, the text should say it. Keep each reply shorter than the comment it answers when you can.

The editor letter is for the person who decides. Say what the reviewers' comments had in common, what the paper now concludes, why that still matters to the journal's readers, and what you could not do.

## 8. Check, then rehearse

Run the mechanical check first. It compares the reply with the manuscript: missing answers, quotations that are not in the text, numbers the paper does not contain, contested terms that survive in headings, openings that only say thank you.

```
python scripts/check_reply.py --report report.md --reply reply.md --manuscript paper.md --appendix appendix.md --terms "term one; term two"
```

Then let strangers read it. Each simulated reader is a fresh session that sees only the report, the reply and the paper.

```
python scripts/rehearse.py --report report.md --reply reply.md --manuscript paper.md --appendix appendix.md --out rehearsal/new
```

Calibrate before trusting them: run the same command on the last version the real reviewer judged and compare the answers with the real decision. Read [rehearsal](references/rehearsal.md) for how to interpret the result and when to stop. Two rounds of changes are enough, followed by one last run on the final text to catch errors that the changes brought in. If the command cannot run here, say that no rehearsal took place.

## 9. Hand over a plan the author can approve

Write the plan in the author's language with [the template](assets/plan-template.md), and the letters in the journal's language. Lead with the recommendation and the decisions only the author can make: the claim, the title, co-author consent, whether to ask for more time. Show each edit as old text, new text and the comment it answers. Say what you verified, what you could not, and what the rehearsal did and did not show. Describe each check by what it did; script names mean nothing to the author.

Do not edit the submitted files, send anything or contact the journal. Never mention simulated readers, scores or this skill in the paper or the letters.
