# Protect the author's argument before delivery

Use this check for every language, including translation, polishing, abridgement, reviewer revisions and new candidate prose. The Chair owns the integrated check. In a scoped task the assigned editor performs it as a separate pass. No new committee or numerical score is required. Follow the existing authorization, evidence, confidentiality and disclosure rules.

## Before composing

Run the [page and paragraph reading pass](reading-path.md) on the source. Keep the first reading separate from the reviewer's expectations. Record the idea a reader has to supply and check whether the surrounding argument actually supplies it. Compare the [academic function](delivery-review.md) at the original and current locations even if the two texts are identical.

1. Pin the author's original, current authorized changes and applicable proposition and evidence records. Always compare against the author baseline as well as the last revision. For new prose use the source brief and verified findings. If the original is unavailable, identify the actual source used and leave historical fidelity unverified. Never reconstruct a missing original as evidence.
2. In the private working record, locate each material claim and its function (observation, estimate, proof, conditional deduction, proposed mechanism, conjecture, prediction or unresolved question). Preserve the actor, comparison, direction, magnitude, units, time, population, premises, uncertainty, contrary evidence and implication where applicable. Include the reasons linking claims. A headline result alone cannot stand in for the argument.
3. Keep reviewer questions, model access problems and author correspondence in separate records. For each objection, verify the source passage and evidence, specify the inference at risk and decide the smallest warranted action. Give the writer only the accepted task, evidence, protected meaning and required opinion IDs with access to the pinned record. Never use the raw objection list as a paragraph outline. Route unverified concerns to the private review record. A higher simulated score supplies no evidence for changing a claim.

## Read the paragraph and its neighbours

| Failure to check | Required action |
|---|---|
| Assistant replies, offers, prompts, interface fragments, placeholders, knowledge cutoffs and editorial instructions | Remove leakage. Preserve attributed quotations, research stimuli, approved disclosures and required declarations. Check who is speaking and to whom. |
| A model could not open an appendix and declares that the study lacks data | Check the inventory and actual appendix. Record access trouble privately. Only describe a verified limitation of the study. |
| Reviewer questions or replies appear as author admissions | Locate the disputed inference. Answer the reviewer in correspondence. Include only relevant evidence and reasoning in the paper. |
| The revision keeps a claim and argues against it, or repeats the reviewer's verdict in the authors' voice | Change the claim for a named finding, or restore it. A reviewer's doubt is not a finding. |
| The revision denies an invented absolute, universal, exclusive or causal claim | Identify who asserted it and why the distinction matters. Drop a gratuitous denial. Retain an actual competing hypothesis or consequential ambiguity. |
| A mechanism becomes a correlation, a deduction becomes an apology, or a conjecture becomes a finding | Restore its warranted status and premises. A theory can explain an association even when the estimate alone cannot identify its cause. |
| A disclaimer, hedge stack, self-evaluation or generic future-work sentence ends the reasoning | Recover the concrete implication from the source. State what remains possible, the magnitude excluded, a competing mechanism or the observation that separates alternatives. Use only what follows. |
| An edit quietly omits novelty, weakens or strengthens the contribution, erases counterevidence or substitutes a truism | Compare each original proposition and reasoning step in both directions. Restore the distinction or justify the change with a source and authorization. |

Read for meaning even without cue words. A concise limit is complete when the surrounding passage already explains its consequence. Never manufacture a mechanism, number or prediction to finish a sentence. If the available premises do not discriminate, name the exact unresolved alternatives and why when known. Keep a new interpretation outside the manuscript as a proposal until authorized. Do not infer AI authorship from style.

## Worked decisions

- **Unasked denial.** “China's share rose” gains “this does not prove complete dependence.” Remove the new denial unless the argument actually tests exclusive dependence. Keep the share, period and denominator.
- **Lost deduction.** The source says orders can activate idle capacity if inputs remain available. A revision says only that causality is uncertain. Restore the conditional mechanism. If the study measures shipments alone, explain that redirecting sales from other destinations can raise shipments while output stays flat, provided this alternative is grounded in the argument. Do not claim diversion occurred.
- **A real bound.** With an interval from −7% to +2%, “we cannot rule out a 5% loss” conveys the scale of an unresolved risk. Keep it. Do not turn the estimate into “no effect.”
- **Speaker.** 「您未提供附錄，本文無法檢驗此機制」混淆了編輯與研究者。查閱附錄和研究設計，在工作記錄列出缺件。研究聊天機器人的論文若逐字引用「以下是修改後的版本」，保留引文和出處。

## Final decision on the exact deliverable

Use the [academic function and delivery review](delivery-review.md) on the current handoff copy. Include previous reports, unchanged passages, the original author baseline and the exact rendered reading. Distinguish an authorized edit from an open problem discovered during that edit. Keep the latter visible through each subsequent round until its resolution is demonstrated or the objection is refuted with evidence.

Read the assembled text once without reviewer prompts, then compare against the baseline and evidence. Map every material claim to its final location or justified disposition in the private revision record. Trace every new assertion and limit back to its basis. Check omissions across rounds, headings, abstract, contribution, discussion, conclusion, notes, captions, tables, appendices, translated versions and affected joins. Inspect visible and hidden editorial content, comments, tracked changes and the actual rendering. Keep authorized annotations only in their designated copies. For excerpts check the supplied scope and joins and report that scope accurately.

For file revisions run the coverage check below where execution is available. A responsible reader must verify every decision. No unchecked change, leaked message, unsupported qualification, lost inference, unjustified strengthening or unresolved material conflict may pass as final. Correct authorized defects and repeat the affected checks after any change. If resolution would change approved science, record the exact conflict and proposed resolution for the author and label the affected output as a candidate. Give the scholar the clean text and any requested separate report. Keep checklists and private deliberation outside the paper.

## Private coverage check

Use reconciled UTF-8 text exports with one nonblank paragraph per line in reading order. Include table cells, notes and captions. Bind the inventories to the exact file versions in the existing record. Inspect equations, images, formatting and export omissions separately. The script reads text only. Run from the skill directory and use fresh private paths for each version.

```sh
python scripts/author_review.py plan original.txt final.txt review.json
# Complete decision and basis in each item after reading the actual passages.
python scripts/author_review.py check original.txt final.txt review.json
```

S and F refer to source and final nonblank lines. The number after + is the count. Zero marks an insertion point. Record the source and final locators, reasoning and evidence for each decision in basis or link the corresponding private record entry. Use preserved for intact meaning, editorial for purely presentational changes and justified-change for documented authorized changes. For each cue retained, explain its function. Fix leaks in the text and regenerate the plan. The whole-argument entry identifies the checked rendering and claim map. The script verifies inventory hashes, coverage and decision fields. It cannot validate a justification, detect every phrase or certify meaning. For inline excerpts or unavailable execution, do the equivalent comparison manually and state the actual method. Never report an unrun tool as passed.
