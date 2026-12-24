---
name: reviewer-acceptance
description: Plan an evidence-based response to an editorial decision, an R&R or a repeated peer review. Trace each objection across rounds, distinguish the editor's requirement from a proposed method, test the claim against the paper's evidence, explain why results disagree and draft replies. Use for questions about convincing a reviewer, conflicting reports, a disputed estimate, two methods that give different answers, whether to add a check, or rehearsing a revision. Also for 審稿人不接受、第二輪意見、怎麼回覆審稿人、修回方案、兩種估計為什麼不同、要不要再加檢驗、模擬審稿. For applying approved edits in Word, use surgical-revision.
license: MIT
metadata:
  author: "Peiyuan Cai (CPYMSU)"
  version: "1.2.0"
  companion: surgical-revision
---

# Reviewer acceptance

Help the author answer the decision on the merits. The editor decides. Work at the requested scope, from a single reply to a revision plan. Keep private files in the authorized workspace. A planning request leaves the manuscript, analysis and submission untouched. Actual changes, new research and external transmission require their own authority.

**Answer a doubt with its explanation.** “We acknowledge this limitation” and “the data do not establish a relation” hand the reviewer's doubt back without an answer. Replace every such sentence, in the letters and in the passages this revision touches, with the analysis behind it. Say what the result measures, what produces it, how large the difference is and what the reader can conclude. Keep the number that prompted the caution in the text. An uncertain result also teaches something. Open with the range of effects the data allow. If a larger estimate appeared, say what produced it.

## 1. Find what remains open

Read the available decisions, reports, replies and corresponding versions. Follow each substantive question separately. Preserve the numbering and recipient. For multiple rounds use the [plan template](assets/plan-template.md) or the author's existing record.

- What judgment does the editor require? Which concerns come from individual reviewers? Separate the underlying question, the factual premise and the proposed remedy. Keep a form rating without an explanation as a rating.
- What changed between rounds? Match by claim and comparison when tables or comment numbers move. Separate what the authors say they did, what a reader can locate in the revision and what each reviewer explicitly accepted. If a report is absent or silent, that person's view on the point is unknown.
- What came back? Look for a remaining subquestion, a different affected row, an unchanged implication, a hard-to-find answer or a concern created by the last repair. A previously satisfactory explanation can coexist with a new objection. Credit progress and identify the remaining decision.
- Which issues depend on each other? Resolve the definition or comparison that governs later claims first. If requests conflict, meet the editor's stated requirement where supportable, explain the trade-off and answer each reviewer. Flag any genuinely incompatible instruction for the author.

[Public exchanges](https://github.com/CPYMSU/research-kingdom/blob/main/skills/research-kingdom/references/public-peer-review.md) can suggest a check. Use the current decision and the present design to choose it.

## 2. Check the evidence

Use [claim and evidence](references/claim-and-evidence.md) when a finding is contested. Locate the cited result and all material counterevidence, including relevant unreported work available to you. Check for newer outputs before handover. Match the outcome, comparison, population, units, horizon and estimand before treating estimates as substitutes. Check the reason for a change in sample size.

For a numerical objection, trace the exact row and column to the output and check any other cells that share the calculation. Match the test, uncertainty, rounding and legend. For a group difference, inspect the contrast. Check claims about data availability against the provider and the actual files. Explain any uncertainty that changes what the author can say.

## 3. Choose the supported claim

Compare candidate wording with the most serious evidence bearing on that exact claim. Preserve the primary analysis and explain how credible alternatives affect its sign, size, precision or scope. Evidence for a different population or outcome can answer a separate question. State which result depends on a particular unit or method. Keep adverse evidence visible. Distinguish an estimated pattern, a hypothesis about its mechanism and an identified effect.

If the stronger claim fails, explain what the narrower finding teaches the reader. Test the explanation the reviewer offers. If the data support it, it can become the finding that replaces the lost claim. A paper that says only what its data cannot decide has no finding. Put relevant bounds on the scale of an observed change. An imprecise estimate may still allow economically important effects. Preserve the approved proposition. Present a material replacement separately for the author's exact approval.

## 4. Answer each part

| Response | Basis | What to show |
|---|---|---|
| Concede | The objection holds | Correct the specific error, say what caused it and trace its consequences. |
| Explain | Results disagree, or one disappears, and the evidence shows why | Say what each result measures, what produces the gap and what still holds. [Test the explanation](references/claim-and-evidence.md#explain-a-discrepancy) first. |
| Qualify | Parts of the objection hold | Explain each part and preserve the supported claim. |
| Show | The requested evidence exists | Give the result, its precise location and what it establishes. |
| Decline | The premise fails, the method answers another question or the request is infeasible | Give a checkable reason, address the underlying concern and identify any remaining limit. |

A single numbered comment can require several of these responses. Concede at once when the objection holds, even if the cause is unknown. An explanation must never cover for a claim that failed. An editor's binding condition that the authors cannot meet stays open.

## 5. Decide what to compute

Identify what a check would resolve before proposing it. A data audit, a required comparison or a validation of an assumption can matter even if the headline stays the same. When work is authorized, specify inputs, comparison, interpretation of possible outcomes and reporting before running it. Distinguish a revision-stage analysis from the original plan. Preserve adverse results. Reject searches for a favourable specification and explain when an existing contrast already answers the question.

## 6. Place the change

State a consequential limitation, with its cause and its size, where it changes the reader's interpretation. Leave passages alone that the reviewers accepted and no comment concerns. Link from the main text to the detailed calculation or appendix. Follow any explicit placement request. Change only the title, summary, captions or discussion that still imply the disputed claim. Respect an author's requirement for numerical detail to stay in the body and tables. Recheck definitions, references and conclusions after edits. A mistaken premise may need a precise answer with no edit.

## 7. Write the replies

Read [reply patterns](references/reply-patterns.md). Acknowledge the reader courteously, then lead each substantive answer with the result or decision, followed by the reason, the evidence and the location. Use the version this person reviewed as the baseline. Distinguish a proposed change from a verified one, and point to revised text only after checking it. A letter to the editor should answer the decision, identify what readers can now conclude and disclose any unmet condition.

## 8. Check, then rehearse if useful

For text or Markdown files, run the local check on one recipient at a time.

```
python scripts/check_reply.py --report report.md --reply reply.md --manuscript paper.md --appendix appendix.md
```

For disputed results use [a cell comparison](references/claim-and-evidence.md#check-the-cited-cell) with `--cells cells.csv` or check the exact cells manually. Review every flag. The check also lists sentences that state a doubt without explaining it, each with the question the analysis has to answer. Rewrite such a sentence as a finding with its range and its cause. With `--previous old.md` it leaves out those the reviewer has already read in the paper. A clean scan cannot verify that a method is valid, that a reviewer agrees or that a letter answers every subquestion.

If the author requests a rehearsal or it would inform an authorized assessment, read [rehearsal](references/rehearsal.md) first. The optional script sends inputs to an external service. Only use it when that transmission is authorized. Check each simulated concern against the evidence. Keep internal deliberations out of correspondence.

## 9. Hand over

Use the author's language for the plan and the journal's language for correspondence. Show proposed wording, the issue it answers and any remaining decision. Report actual verification depth and missing evidence. Omit unrequested records. [Surgical revision](https://github.com/CPYMSU/research-kingdom/tree/main/skills/surgical-revision) can apply authorized edits in a new version. Never submit or contact the journal as part of this plan.
