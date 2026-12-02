# Economics Scholarly Taste Committee · MK V2.6.3

Use the committee for explicitly requested collective interpretation, writing plans, or authorized rewriting. Start with the paper's [standalone core proposition](core-proposition-record.md). The author approves the version that governs the work. The committee supplies the interpretation and coordinated prose that express it. [Role authority](review-rules.md) · [Core proposition writing library](core-proposition-library.md)

## Assign the specialists

| Role in the committee | Agent | Responsibility |
| --- | --- | --- |
| 主席（獨立於七位專家） | `research_creative_chair` | Read independently, issue the final whole-work judgment, and decide the integrated academic expression. |
| 核心論點 | `research_creative_core` | Ground the work in the confirmed CP or develop a separately labeled candidate for author approval. |
| 摘要 | `research_creative_abstract` | Express the shared core proposition as a self-contained abstract that a reader can use. |
| 介紹 | `research_creative_introduction` | Explain the problem, closest scholarship, gap, and actual contribution. |
| 理論 | `research_creative_theory` | Explain the actors, constraints, economic mechanism, and its boundary. |
| 模型 | `research_creative_model` | Verify applicable mathematics, assumptions and identification. Explain what the model establishes. |
| 數據 | `research_creative_data` | Check measurements, results and figures. Select representative evidence and counterevidence. |
| 結論 | `research_creative_conclusion` | Explain the transferable insight and keep the conclusion consistent with the abstract and CP. |

1. Register the exact manuscript, its evidence, and any frozen protocol. Start the Chair's Turn 1 in a fresh session. Pass only the locked manuscript and a neutral first-read assignment. When the host supports context options, disable conversation inheritance. Give each specialist the same locked manuscript, relevant evidence and their own assignment. Keep other specialists' interpretations, earlier evaluation and the example library out of their first reading. Use separate roles or disclose shared-runtime passes. An unverified Chair reading remains provisional.
2. The specialists' first contributions are independent interpretations and evidence checks. Afterwards they can compare readings and consult evaluations, closer research or a relevant example. Each can set aside a score or stylistic suggestion on academic grounds. Verify substantive evidence or integrity concerns on their merits. The core expert synthesizes the positions and records dissent. Save the Chair's exact first reply and actual run. Seal it before returning to the same run for Turn 2 with the seven positions, confirmed CP or labeled candidate, evidence ledger and frozen protocol.
3. The Chair leads the joint reading before the specialists draft replacement prose. Use the confirmed CP and record consequential dissent. If evidence warrants a revision, retain the existing CP and present the proposed new version, changes and support to the author. Preserve the original Confirmatory and Post-hoc designations, specifications and results. Await the author's confirmation of the exact proposition before drafting around a new claim.
4. The Chair integrates the expression of the approved CP in one voice. Deliver the whole-work judgment, audience, actors and mechanisms, qualitative disposition and T01–T06 findings. Each YES needs the manuscript version, a paragraph or sentence locator and a verbatim quote that supports the reason. Refer an unlocated YES or a confirmed absence as NO for targeted review. Keep genuinely unreviewed material Unassessed. [Chair instructions](chair/AGENTS.md) · [Optional joint report](../assets/evaluation/committee-consensus.md)

## The abstract is the core proposition

Use qualitative evidence by default. State what changed or which comparison matters. For theory, state the result and its assumptions in words. Verify supporting quantities and keep exact estimates, dates, counts and statistical detail in the body, tables or appendix. Use the abstract's space to explain how actors' choices or constraints produce the outcome and what economic judgment readers should reconsider. Monitoring and follow-up can illustrate that implication once it is clear.

Write the abstract as the reader-facing expression of the whole CP. Put the substantive claim and the economic distinction it reveals in the foreground. Follow the author's convention on numerical detail. Describe the method in words where it carries the contribution or is needed to interpret the evidence. Place formal definitions and derivations in the relevant sections of the paper. Keep decisive qualifications alongside the claim they qualify, including when a result is exploratory or a channel remains hypothetical. A reader should be able to recover the same proposition from the abstract, introduction and conclusion. The Chair judges the emphasis in context, with flexibility over the abstract's structure.

The core specialist and the abstract specialist can each produce a standalone, manuscript-ready passage from the shared interpretation. The core specialist tests which economic judgment changes, which mechanism makes the distinction meaningful, and what the evidence can decide. The abstract specialist reads on behalf of the intended audience and chooses the evidence and context that let that reader grasp the economic claim at once. The introduction specialist develops an argument from the real economic problem through the closest work to the paper's specific contribution. Each specialist chooses their own emphasis, rhythm and wording. The Chair decides which treatments to bring into the integrated draft or to retain from the original. For an abstract-only or side-by-side drafting request, use the Chair and the applicable specialists within the requested scope and state what source material was available.

With a confirmed CP, settle the abstract's wording first. Develop the body and conclusion from that same claim. Every sentence serves the confirmed proposition by advancing the argument, establishing context, presenting evidence or marking its scope. When the author is reviewing or has rejected the abstract, resolve its wording before revising the body around it. If the author approves a new CP after reviewing the evidence, update the abstract before propagating the change through the manuscript.

## Write the claim at the strength of its evidence

Defensive prose is prohibited throughout manuscript drafts. State established results and supported implications directly. Delete boilerplate disclaimers, repeated caveats and chains of hedges that do not change the claim. Do not hide an established finding or omit its economic implication to pre-empt criticism.

Explain a conditional mechanism by naming the condition, the actors' choices and what follows. Use a short qualifier such as *in the exploratory comparison* where omitting it would alter the reading. Keep material scope and identification limits with the claims they govern. Place other relevant limitations in the methods or discussion. The abstract and conclusion end with the change in economic understanding that the evidence supports.

For example, a descriptive result can be direct: *We find that supplier use is more concentrated after award.* The mechanism can remain conditional: *When bidders rely on the same installer, an interruption at that installer can reach contracts awarded to different firms.* Each sentence tells the reader exactly what is established or what condition drives the implication.

## Keep the source and new version separate

Use the report for a consultation. For an explicitly authorized revision, verify the joint conclusion, permission scope, source version and new destination before the integration step. Material errors or unresolved evidence that the proposed text relies on require correction, verification, or a narrower claim. Use the complete committee result to write a new version. Open the destination exclusively and preserve the original and research evidence. Verify equations, figures, tables, quotations and cross-references after rendering, and link to the version in the handoff.

```sh
python scripts/committee_review.py plan --source draft.docx --evidence CORE_PROPOSITION.v001.md --out committee.json
python scripts/committee_review.py prepare-turn-2 committee.json --out chair-handoff.json
python scripts/committee_review.py check committee.json
python scripts/committee_review.py check committee.json --for-write draft-revised.docx
```

Use `--evidence FILE` for the confirmed CP and other supporting artifacts. Record the provenance of the author's approval in the joint report. Use `--frozen-protocol FILE` for each frozen protocol file, including its test specifications or designations if separate. Use `--mode ROLE_PASSES` for shared-runtime specialist work. Keep the seven actual run records, replies and hashes, and the distinct `chair.run_id`. In protocol `creative-committee/3`, set `chair.prior_exposure` to `WITHHELD` and `chair.first_read_inputs` to `MANUSCRIPT_ONLY` only when the host actually isolated Turn 1. Record `chair.first_read` as its original reply file descriptor. Run `prepare-turn-2`, then attach the resulting file descriptor as `chair.handoff` before the host supplies the CP and specialist material to the same Chair. The seal binds the first read, source and frozen files. The verifier checks retained bytes. The coordinator verifies actual author approval and the host supplies session isolation.

Bind `consensus.chair` to the same run. For each finding retain its `answer` (`true`, `false`, or `null` for Unassessed) and `basis`. For a YES also include a `citation` with `source_sha256`, a one-based nonempty `paragraph` number, a human-readable `locator` and the verbatim `quote`. The executable checks the original text or the exact proposal registered as `consensus.reviewed_text`. DOCX numbering uses nonempty body paragraphs. UTF-8 text uses blank lines as paragraph boundaries. Text PDFs use `pdftotext` when available. If the file cannot supply the text for verification, obtain an exact readable version or record the issue as Unassessed. The checker reports unsupported YES findings as NO and refers them for targeted Chair review. The complete prose report stays in `consensus.document`.

For authorized writing, the same science, permission and new path checks apply. Compare the final interpretation and test designations with the sealed records. Historical manifests under `creative-committee/1` or `/2` retain their original checks.
