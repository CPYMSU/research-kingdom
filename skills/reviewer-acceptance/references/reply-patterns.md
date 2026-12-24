# Reply patterns

All examples are invented. Adapt the wording to the case and to the author's own style.

## Contents
1. The shape of a reply
2. The same facts, two letters
3. Six answers with examples
4. When the comment is a repeat
5. Bad news you found yourself
6. The reply as a document
7. The editor letter
8. Defensive phrases and what replaces them

## 1. The shape of a reply

Give the answer first, then the reason and the change, and end on what stands. Name the claim the comment concerns, so that the editor sees what is at stake. Point to evidence the reader can inspect. A short exact quotation can help for a wording dispute. Quote only a checked version.

Open courteously. Follow any explicit request for a short acknowledgment per item. Keep the substantive answer easy to find.

## 2. The same facts, two letters

The paper finds that free school breakfasts raise attendance. The comment reads, “The rise may come from better record keeping. The authors should describe their finding as suggestive.”

> *Led by the report.* We thank the reviewer for this important point. We agree that our data cannot rule out better record keeping, and we now describe the finding as suggestive throughout. We also examined choir membership and found no clear change. We acknowledge these limitations in Section 6.

> *Argued for the authors.* Thank you for raising record keeping, the strongest rival to our explanation. It makes a prediction that the data can check. If better records produced the rise, schools with new records and no breakfast would show one too. Attendance there changed by −0.4% (interval −2.1% to +1.3%, Table 4), against +12% in the schools that serve breakfast. The finding stands, and Section 4 now shows this comparison beside the main estimate.

Both letters had the same files. The first accepts the premise, weakens the claim without a finding, reports a result nobody needs and closes on a limit. The second tests the premise, uses the evidence that was there and closes on what stands. [Argue the authors' case](authors-case.md) explains the steps between the two.

## 3. Six answers with examples

**Stand by the claim**

Use this when the comment tests another claim, rests on a mistaken premise or leaves the conclusion untouched.

> The paper measures attendance and claims that free breakfasts raised it by 12% (Table 2). It makes no claim about test scores, which would need a different study. We checked the abstract and the conclusion, and both speak of attendance only. The claim stands as written.

**Show**

> Yes. The comparison was in Appendix Table A3 and is now in the main text as Table 3. The two estimators differ by 11 points, and nine of these come from one district.

**Explain**

Use this when results disagree or an estimate is weak, and the evidence shows why.

> *Defensive.* We agree that the estimate depends on the method, and we now describe it more cautiously.

> *Explained.* The two methods count different things. The log regression counts every district equally, while the Poisson regression in effect counts every visit equally. District 17, where visits rose from almost nothing, produces most of the gap. In the other districts the two methods agree once the weights are the same, at +6% when districts count equally and +2% when visits do (Table 3). The abstract now says that an extra opening hour goes with 2% more visits in total, with an interval from −3% to +7%, and that most of the +21% came from District 17.

Lead with the reason, show the check behind it and end with the conclusion it permits. [Test the explanation](claim-and-evidence.md#explain-a-discrepancy) first. Skip any derivation the reviewer already knows. A long one belongs in the appendix.

**Qualify**

> The reviewer is right about the size of the effect and we have changed that sentence. The direction holds in all three samples, but the size falls from 14% to 3% without District 17 (Table 3). The revised abstract gives the direction and both sizes.

**Correct**

Use this for a verified fault. Correct it once and say what it leaves unchanged.

> Table 2 covers 41 districts and the text said 40. We corrected the text in Section 3. All estimates were computed on the 41 districts, so none of them changes.

When the fault reaches a claim, that claim changes and the others keep their footing.

> The reviewer is right that one sentence of the conclusion went beyond our results. It said that breakfasts improve learning, and we measured attendance. We removed it. The claim about attendance rests on Tables 2 to 4 and is unchanged.

Check the title, abstract and conclusion for any surviving implication of the old claim.

**Decline**

> Standard errors in Table 2 are clustered by district, as the table note says, so the intervals already allow for dependence within a district. A randomised trial would answer the question better. The programme ended in 2019, so we cannot run one. Section 5 now separates what the records establish, a rise in attendance in the districts with the programme, from what a trial would add.

Declining needs a fact or a constraint that the reviewer can check, and usually something you did instead. Disagreeing about a matter of judgement calls for the evidence that led you there, not for a firmer tone.

## 4. When the comment is a repeat

A comment often returns because the last reply was hard to find or stated a limit without its reason. Improve the answer. The claim changes only if someone has shown something new.

Identify the exact issue that remains. Acknowledge the previous answer when it affects the current comparison. Use the new location and report the remaining consequence.

> The editor asked whether the response differed between groups. The previous reply gave two estimates separately. Table 2 now reports the difference directly, +3 points with an interval from −1 to +7. Both groups gained. The second group gained between one point less and seven points more than the first.

## 5. Bad news you found yourself

[Sort it first](authors-case.md#5-sort-the-counterevidence). A result that bears on a claim goes into the reply to the comment it concerns, with its number and its explanation.

> When we checked the other tables in the same way, we found that the estimate for rural schools (+9%) falls to +1% without District 17. Most rural schools in the programme are in that district. The paper now reports both and limits the rural finding to it.

Change the conclusion if the result changes it. A result that bears on no claim and does no work for the argument stays out of the letter and the paper.

## 6. The reply as a document

- Preserve order and numbering. Distinguish quotations from summaries. Answer each subquestion, including points that need no edit.
- Follow the journal's form. Relate a rating to the accompanying comments when supported. Never invent a concern or claim a change solely from a rating.
- Describe changes relative to the version this reviewer read. Internal drafts in between do not exist for them. Check each "we removed", "new table" and "no longer" against that version.
- For a pending edit, give the author proposed wording separately. Verify quotations, evidence, table coordinates and any page or line numbers in the final version before describing the edit as complete.
- A small table is easier to check than a paragraph of numbers.
- Do not describe internal checks, simulated readers or who suggested what.
- Read the letter once as the reviewer. Mark each sentence you could quote against the authors in the next round. Give it its explanation, or take it out if nothing depends on it.

## 7. The editor letter

Let the editor see how the paper answers the decision. Follow the journal's length and format.

1. What the paper claims and what carries it.
2. Which editorial conditions govern the revision, how each was met and where requests differ.
3. Why the finding is useful to the journal's readers. This matters most when the claim became narrower.
4. The main changes, by topic.
5. Any condition that could not be met, with the reason, and where the paper says so.

## 8. Defensive phrases and what replaces them

Each phrase on the left states a doubt or a reassurance and leaves out the analysis. `check_reply.py` lists the common ones.

| Instead of | Write |
|---|---|
| "We have toned down the language", "we now present the finding as suggestive" | The claim and what carries it. If a finding narrowed it, name the finding |
| "We present the mechanisms as hypotheses" | What the paper shows without them, and what each one predicts that the data can check |
| "We agree that the estimate is uncertain", "we acknowledge this limitation" | What makes it uncertain, its range and what still holds |
| "The results should be interpreted with caution" | What could change them, by how much, and what stays the same |
| "The data cannot show whether...", "this scenario cannot identify..." | What the data or the scenario do show, and which record would settle the rest |
| "The estimates change sign across specifications" | What each specification counts, which one moves the sign and what stays the same |
| "The data do not establish a relation", "we find no clear evidence" | The range of effects the data allow, and what made a larger estimate appear |
| "This is beyond the scope of the paper" | Why the claim stands without it, or which evidence would answer it |
| "We respectfully note that..." before a refusal | The fact, with its location |
| "Results are broadly robust" | Which ones hold, which do not and what separates them |
| "Data limitations prevent..." | Which field is missing from which file |
| "We have added extensive analyses" | The one that answers the comment |
| "All estimates remain negative" | The intervals, and how much the samples overlap |
