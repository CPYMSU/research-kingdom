# Reply patterns

All examples are invented. Adapt the wording to the case and to the author's own style.

## Contents
1. The shape of a reply
2. Five answers with examples
3. When the comment is a repeat
4. Bad news you found yourself
5. The reply as a document
6. The editor letter
7. Defensive phrases and what replaces them

## 1. The shape of a reply

Give the answer first, then the reason and the change. Point to evidence the reader can inspect. A short exact quotation can help for a wording dispute. Quote only a checked version.

Open courteously. Follow any explicit request for a short acknowledgment per item. Keep the substantive answer easy to find.

## 2. Five answers with examples

**Concede**

> We agree that the reporting change affects the comparison. Section 5 now shows the estimates on either side of that change and explains why the observed increase could reflect recording practices.

Check the abstract and conclusion for any surviving implication of the old claim.

**Explain**

Use this when results disagree or an estimate is weak, and the evidence shows why.

> *Defensive.* We agree that the estimate depends on the method, and we now describe it more cautiously.

> *Explained.* The two methods count different things. The log regression counts every district equally, while the Poisson regression in effect counts every visit equally. District 17, where visits rose from almost nothing, produces most of the gap. In the other districts the two methods agree once the weights are the same, at +6% when districts count equally and +2% when visits do (Table 3). The abstract now says that an extra opening hour goes with 2% more visits in total, with an interval from −3% to +7%, and that most of the +21% came from District 17.

Lead with the reason, show the check behind it and end with the conclusion it permits. [Test the explanation](claim-and-evidence.md#explain-a-discrepancy) first. Skip any derivation the reviewer already knows. A long one belongs in the appendix.

**Qualify**

> The reviewer is right about the size of the effect and we have changed that sentence. The direction holds in all three samples, but the size falls from 14% to 3% without District 17 (Table 3). The revised abstract gives the direction and both sizes.

**Show**

> Yes. The comparison was in Appendix Table A3 and is now in the main text as Table 3. The two estimators differ by 11 points, and nine of these come from one district.

**Decline**

> Standard errors in Table 2 are clustered by district, as the table note says, so the intervals already allow for dependence within a district. A randomised trial would answer the question better. The programme ended in 2019, so we cannot run one. Section 5 now separates what the records establish, a rise in attendance in the districts with the programme, from what a trial would add.

Declining needs a fact or a constraint that the reviewer can check, and usually something you did instead. Disagreeing about a matter of judgement calls for the evidence that led you there, not for a firmer tone.

## 3. When the comment is a repeat

Identify the exact issue that remains. Acknowledge the previous answer when it affects the current comparison. Use the new location and report the remaining consequence.

> The editor asked whether the response differed between groups. The previous reply gave two estimates separately. Table 2 now reports the difference directly. Its wide interval leaves open which group gained more.

## 4. Bad news you found yourself

Put it in the reply to the comment it bears on, with the number.

> When we checked the other tables in the same way, we found that the estimate for rural schools (+9%) falls to +1% without District 17. The paper now reports both.

Check whether that result changes the conclusion. State the consequence in the paper as well.

## 5. The reply as a document

- Preserve order and numbering. Distinguish quotations from summaries. Answer each subquestion, including points that need no edit.
- Follow the journal's form. Relate a rating to the accompanying comments when supported. Never invent a concern or claim a change solely from a rating.
- Describe changes relative to the version this reviewer read. Internal drafts in between do not exist for them. Check each "we removed", "new table" and "no longer" against that version.
- For a pending edit, give the author proposed wording separately. Verify quotations, evidence, table coordinates and any page or line numbers in the final version before describing the edit as complete.
- A small table is easier to check than a paragraph of numbers.
- Do not describe internal checks, simulated readers or who suggested what.

## 6. The editor letter

Let the editor see how the paper answers the decision. Follow the journal's length and format.

1. Which editorial conditions govern the revision and where requests differ.
2. What the paper now concludes.
3. Why that is useful to the journal's readers. This matters most when the claim became narrower.
4. The main changes, by topic.
5. What could not be done, and where the paper says so.

## 7. Defensive phrases and what replaces them

Each phrase on the left states a doubt or a reassurance and leaves out the analysis. `check_reply.py` lists the common ones.

| Instead of | Write |
|---|---|
| "We have toned down the language" | What the paper claimed, what it claims now and which result moved it |
| "We agree that the estimate is uncertain", "we acknowledge this limitation" | What makes it uncertain, its range and what still holds |
| "The results should be interpreted with caution" | What could change them, by how much, and what stays the same |
| "The data cannot show whether..." | What the data do show, and which record would settle the rest |
| "The data do not establish a relation", "we find no clear evidence" | The range of effects the data allow, and what made a larger estimate appear |
| "This is beyond the scope of the paper" | Why the claim stands without it, or which evidence would answer it |
| "We respectfully note that..." before a refusal | The fact, with its location |
| "Results are broadly robust" | Which ones hold, which do not and what separates them |
| "Data limitations prevent..." | Which field is missing from which file |
| "We have added extensive analyses" | The one that answers the comment |
| "All estimates remain negative" | The intervals, and how much the samples overlap |
