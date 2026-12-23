# Academic language and argumentation

## Current language diagnostics

Read passages in context. Use L02–L06 as qualitative prompts to explain how readers follow the reasoning and how accurately the text represents the evidence. Mark the actual reading scope, the location and the concrete consequence. Use Q-T2 when ambiguity persists in context and changes what a reader may understand. Use W to record material overstatement and losses of supported meaning. Route scientific defects to the applicable G finding. Use numerical language worksheets for pinned historical records. [Current diagnostic records](records.md#current-language-diagnostics)

**L04 judges a paragraph or coherent argument unit.** Identify what it does in relation to the confirmed core proposition. It may advance a mechanism, present or test evidence, set a boundary or supply a necessary definition, transition or counterexample. Use a locator and explain how the unit helps the argument or where it stops doing so. L05 separately asks whether the explanation is sufficient for the intended reader.

For style, report a located change in what the intended reader can understand, such as a shift in meaning or an interruption in the reasoning. L01 and L07 scores, and sentence-level L04 worksheets, follow the rules of the record's earlier edition.

Use the [paragraph review pass](paragraph-review.md) for current paragraph-level work. Read around each unit, including the joins between assigned sections. Locate the reference, premise, interpretation or relationship that affects the reader's understanding.

## English-language quality (ELQA)

For a requested English assessment or full English submission preparation, use the separate [ELQA-V1.0 protocol](english-language-quality.md). The A07 role records every included language unit and confirmed primary defect, combines a conservative local rule scan with contextual model review and calculates the weighted score using the dedicated script. Keep this English diagnostic, internal target and coverage separate from current L02–L06/Q/W, scientific gates and historical L-V1.1. Do not replace academic argument diagnosis with grammar scores or apply a historical threshold to a current ELQA record.

## Historical protocol and optional detailed methods

The following sections describe versioned worksheets and historical text decisions. Reuse their diagnostic methods selectively under the current authority. Their thresholds and closure requirements apply to pinned historical assessments.

V2.4 records combined L-V1.1 and Q-V1.0 using the same manuscript version and inventory. The detailed methods cover articles, conference papers, theses, dissertations, abstracts, captions, defense materials, and appendices. Assess meaning for the intended audience. Handle disclosure through G1, G4, and the venue's applicable rules. [Statement validity rules](statement-validity.md)

## Lock the version and inventory

1. Record the work and review IDs, manuscript version and SHA-256, rubric versions, language, intended audience, inspected sources, and missing materials. Use a separate review directory for each version. A chapter, excerpt, or abstract can receive a scoped diagnosis. Keep full-manuscript acceptance UNKNOWN unless a confirmed failure applies.
2. Establish the evidence-supported CP01–CP06 and map local propositions (`B01`, `B02`, and so on) to it. Assign each chapter an explicit task and mark main chapters before scoring. Record the evidence type and location for each material claim. Record failed hypotheses, conflicting evidence, and limitations where they qualify the proposition. For a dissertation, associate the chapters with the applicable C1–C3 blocks.
3. Inventory each in-scope sentence or other proposition-bearing text, each paragraph or standalone explanation, each necessary logical link, and each verifiable claim. Include substantive titles, abstract, main text, footnotes, figures and table captions, and necessary appendix text. Log exclusions with reasons for pure bibliography, bare formulas, and mechanical labels. Include definitions and prose reasoning about formulas. Count inaccessible material as missing coverage.
4. Give all units stable IDs and locators. Keep original text and preserve contiguous reading order within each source. Use source IDs such as `DOC`, `ABS`, `SLIDES`, and `APP-A`. Resolve sentence boundaries in context, including abbreviations, decimals, and page breaks. Freeze the inventory and applicability before scoring. Have a human independently reconcile it with the actual manuscript, including its sentence, paragraph, link, claim, and chapter counts. Merge long reviews by ID and reconcile all batches with this inventory.

Use `cp_map.csv` to tie local propositions to CP and `evidence.csv` to register locatable sources, equations, tables, and figures. Keep the exclusion and revision logs in `excluded.csv` and `revisions.csv` where applicable. [Machine-readable records and templates](records.md)

## Inspect five levels

**Sentences.** Record a faithful plain-language restatement, then check relevant details in context. S01 identifies the subject. S02 identifies the action, change, or relationship. S03 checks the object, time, conditions, and scope. S04 checks the comparator, denominator, and units. S05 finds missing explanation and excessive compression (the [sentence check](sentence-check.md) lists candidates). S06 checks whether a plain restatement preserves the original meaning and evidence strength. Use only the details each sentence's function requires. Referents can be resolved by surrounding text or a clear cross-reference.

Assign a sentence function and trace `sentence → paragraph → chapter task → local proposition → CP`. `DIRECT` states or tests a proposition. `INDIRECT` supplies necessary background, definitions, data, methods, or robustness. `BOUNDARY` supplies a limitation, counterexample, or failed test. `STRUCTURAL` helps readers navigate a specific task. `SUMMARY` gathers claims previously established. `UNLINKED` marks a sentence with neither a traceable argument nor a necessary function. Locate these defects for L04.

Apply Q-T1 through Q-T6 to the same units, with locatable evidence for each judgment. Record confirmed Q issues in the defect ledger and verify their closure before granting Q PASS. [Statement validity rules](statement-validity.md)

**Links.** For every consecutive pair within a continuous source, record one immediate reading edge. Classify it as `sentence`, `paragraph`, or `section` according to the boundary crossed. Add a `dependency` for each necessary earlier claim, figure, equation, or premise and for material consistency across documents. Preserve all jointly necessary premises and count each relation once. Record FROM and TO IDs, relation, actual logic, assumptions, missing premises, evidence type, and validity. A readable transition and a valid inference require separate judgments.

| Code | Relation to verify |
| --- | --- |
| R01 | Definition gives the term, notation, and scale. |
| R02 | Elaboration adds information the preceding point needs. |
| R03 | Evidence supports the asserted claim and its strength. |
| R04 | Causation connects mechanism, direction, timing, and identification assumptions to evidence. |
| R05 | Deduction follows from the stated premises and assumptions. |
| R06 | Contrast uses comparable measurements or explains material differences. |
| R07 | Illustration explains the concept and identifies its source as an example, simulation, or observation. |
| R08 | Qualification states meaningful assumptions, exceptions, and boundaries. |
| R09 | Counterevidence adjusts the claim in light of a failed test or counterexample. |
| R10 | Transition leads the reader between related questions in a sensible order. |
| R11 | Conclusion follows from cited premises or evidence. |
| R12 | Coordination advances the same local purpose at a comparable level. |

These codes describe argument relationships. R0–R3 in the academic rubric describe verification depth. For L03 of 0 or 1, inspect the edge for a P0 or P1 defect and locate the actual gap.

**Paragraphs.** In the local diagnosis, P01 identifies the purpose and proposition, P02 explains why the paragraph follows its predecessors, P03 checks the claim, evidence, conditions, and inference, P04 checks internal coherence, P05 identifies the new information or reader guidance, and P06 shows what later reasoning depends on it. A purely structural paragraph can use N/A for L05 with a reason. Retain necessary definitions, reproducibility details, counterevidence, limitations, navigation, and purposeful summaries.

**Chapters.** Diagnose whether each section performs its declared task. Adapt tasks to the manuscript. Typical tasks include framing a knowledge gap, explaining concepts or mechanisms, describing data and design, presenting findings and failed tests, discussing boundaries, and drawing supported conclusions. Attribute cross-chapter links to the chapter containing the target sentence. Apply the separate audience, format, and time constraints of defense presentations while checking consistency with the manuscript.

**Whole work.** Reconcile the core proposition, claims, figures, numerical values, periods, assumptions, strength of evidence, and limits across the manuscript and relevant companion documents. Review each verifiable statement within a compound sentence as its own claim. Mark verification scope as manuscript consistency, source verification, or independent re-execution or proof check. If essential sources are unavailable, use NE for the relevant L06 judgment and state what you could compare.

| Evidence type | Meaning |
| --- | --- |
| T | Theoretical deduction or conditional model result, with assumptions and scope. |
| D | Descriptive observation, summary, or decomposition. |
| A | Statistical association, regression, or before-and-after contrast with relevant uncertainty and limitations. |
| I | Causal evidence with a credible identification strategy, assumptions, and checks. |
| U | Untested, conjectural, or unavailable evidence. |

Use multiple evidence types when needed. Match the wording to the evidence the claim actually requires. Escalate underlying source, inference, integrity, or claim-support defects to the applicable academic gate. Preserve the research protocol and the outcome of the original test.

## Score against located evidence

This seven-dimension table records the historical scoring scale. For current optional diagnostics use L02–L06 and assess L04 by paragraph or argument unit.

| ID | Weight | Unit | Judgment |
| --- | ---: | --- | --- |
| L01 | 15% | Sentence | Can a reader restate the intended meaning accurately with necessary context? |
| L02 | 10% | Applicable sentence | Can a reader identify terms, referents, units, and comparisons precisely? |
| L03 | 25% | Logical edge | Does the connection hold, including the premises and reasoning it relies on? |
| L04 | 20% | Sentence | Does the sentence contribute a traceable function to the argument or a necessary task? |
| L05 | 10% | Applicable paragraph or explanation | Is the local argument or the meaning of a result sufficiently explained? |
| L06 | 10% | Verifiable claim | Do wording, values, assumptions, and uncertainty match the available evidence? |
| L07 | 10% | Sentence | Is the language precise, natural, and economical for its audience? |

Use the appropriate test for each unit. A score of **4** means complete and precise. **3** means a located minor issue with meaning and reasoning intact. **2** means a material issue that requires rereading or an intermediate explanation. **1** means key information or reasoning is missing. **0** means the unit is unintelligible, functionless, invalid, or seriously misleading for the assessed dimension. For example, an L03 edge with a recoverable intermediate step scores 2, one with a missing essential premise scores 1, and an invalid inference scores 0. For L06, a unit or qualifier needing correction scores 2. Wording that materially overstates or weakens the supported result scores 1. A reversed or fabricated finding scores 0. For a missing implication or a buried proposition, use the relevant argument or paragraph anchor and reuse that finding in the final review.

Use **NE** for unreviewed or insufficient evidence. Use **N/A** only for verified inapplicability, with a reason, in L02 or L05. Record exact locators, reasons, and concrete revisions for scores below 4. Keep the locator and function or evidence for scores of 4. Judge naturalness by its effect on comprehension and precision. A defect can inform different dimensions once per applicable unit in each dimension.

For each dimension, divide scored units by applicable units for coverage. NE counts in the denominator. At 100% coverage with at least one applicable unit, convert the mean of the 0–4 ratings to a percentage. Incomplete dimensions can show a scored-subset mean and its coverage. Report the full weighted L score only after all seven dimensions are complete and the inventory and scope are verified. Use one decimal place for display and exact values for thresholds. A dimension with no applicable units leaves the full score unavailable. Chapter diagnostics normalize weights over genuinely applicable dimensions only. An applicable NE leaves that chapter total incomplete. Report the applicable dimensions and weight with each chapter result.

The internal quality bands are exceptional at 95–100, excellent at 90–<95, good at 85–<90, adequate at 80–<85, insufficient at 70–<80, severely insufficient at 60–<70, and ineffective below 60. An acceptance decision uses all checks below.

## Revise and verify defects

| Priority | Effect and action |
| --- | --- |
| P0 | Material distortion, such as a false causal claim or reversed value. Verify the underlying evidence and escalate to the appropriate academic gates before finalizing. |
| P1 | A barrier to understanding or an essential argument. Repair it and recheck the local proposition and dependent text. |
| P2 | Increased reading effort with the main argument intact. Make a targeted revision or record a reason to retain the text. |
| P3 | A local style or format issue. Apply the relevant publication or defense requirements. |

Use defect codes `SEM` (meaning), `REF` (reference), `LOG` (logic), `REL` (relevance), `EXP` (explanation), `EVI` (evidence), and `STY` (style) for L findings, and `Q01`–`Q08` for confirmed Q findings. Set priority from consequence and use a stable issue ID. Record the original wording, problem, action, revision, and verification. Use `KEEP`, `CLARIFY`, `SPLIT`, `MERGE`, `MOVE`, `ADD`, `DELETE`, or `ESCALATE`. Keep old-to-new IDs for moved, split, merged, or deleted units and recheck affected dependencies. Preserve meaning, values, assumptions, evidence type, and research protocol, documenting any correction with evidence. Substantive new analyses or claims require an authorized research task. Close an issue only after rechecking the revised artifact and recording evidence, reviewer, and date. At acceptance, every Q defect requires verified closure. Record the disposition of any remaining L-only P2/P3 items.

## Conduct the independent reader test

1. Freeze six questions, their expected answers, and their evidence locations against the exact manuscript version before the run. Cover the core proposition, principal evidence, key measure or concept, mechanism or explanatory reasoning, causal or evidentiary boundary, and practical significance. Mark the core proposition, key measure or concept, and evidence boundary questions as critical. Keep the answer key and its locations with the scoring reviewer.
2. Start a fresh Agent session with general knowledge appropriate to the intended disciplinary audience. Give it only the locked manuscript and six fixed questions. Use a reader with no involvement in drafting, revising, or reviewing the work and no access to those sessions, the CP summary, answer key, review notes, or scoring records. Ask for answers in the reader's own words and locations for the passages it used.
3. Have a separate reviewer grade the returned answers against the frozen key and compare their cited locations with the manuscript. Score each answer 0 for incorrect, 1 for partial, or 2 for fully correct. Require at least 11/12 and 2/2 on every critical question, with no material misunderstanding of those points.
4. Preserve the actual answers, manuscript locations, scores, grading reasons, and evidence of the Agent's run and its inputs. Verify the reader's independence, the isolation of its inputs, and the reader manuscript hash against the reviewed manuscript's SHA-256. A qualifying, fully scored run yields PASS or FAIL according to the thresholds. If the host lacks a separate reader context or the run, its inputs, or its scores cannot be verified for this manuscript version, record the reader result as UNKNOWN. [Reader record fields](records.md#historical-language-review-directory)

Historical V2.3 and V2.4 records marked L-V1.0 use the independent human reader rule. That test uses a person with suitable general disciplinary knowledge who took no part in writing or revising the manuscript. Give the person the manuscript and fixed questions, keep the CP summary and review materials with the reviewer, and preserve the actual answers, scores, reader role, date, and evidence of independence. Keep each historical result with its original rubric and manuscript version.

## Decide acceptance and report findings

| Check | Full-manuscript requirement |
| --- | --- |
| Weighted L | At least 90. |
| Dimension thresholds | L03 and L04 each at least 90. L01, L02, L05, L06, and L07 each at least 80. |
| Main chapters | Each chapter diagnostic is at least 85 and its declared task is complete. |
| Defects | No open P0 or P1 issues. |
| Coverage and trace | All applicable units are reviewed. Human verification reconciles the inventory and checks traceability to CP or a necessary task. |
| Semantic fidelity | Verified preservation or evidence-backed correction of intended meaning, results, assumptions, evidence type, and protocol. Relevant companion documents agree. |
| Independent comprehension | A verified L-V1.1 Agent reader run on the locked manuscript scores at least 11/12 overall, with 2/2 on every critical question and no material misunderstanding of those points. |

Use **PASS** when every applicable L check has evidence and meets the requirement. Use **FAIL** for a confirmed unmet requirement, including an open P0 or P1, and list any additional unknowns. Use **UNKNOWN** when evidence is incomplete and there is no confirmed failure. Record attestation flags only after checking the underlying artifacts and reader run. Audit output reports supplied records and arithmetic. L acceptance requires independent verification of the inventory, fidelity, trace, companion-document consistency, and reader evidence required by the versioned rules. Treat structural errors as items to resolve before relying on a computed score.

Combined V2.4 language readiness is **PASS** when L and Q both pass, **FAIL** when either fails, and **UNKNOWN** in the remaining cases. Report both constituent decisions and document any confirmed failures and pending checks. Full-manuscript acceptance requires full scope. A scoped review can establish an individual failure.

For a full V2.4 report, lead with the core proposition and its six checks followed by academic, novelty and visual findings and G/R. Then give each L dimension with coverage, chapter results and task status, consequential issues with original text and evidence, supported revision actions, the reader test result, both L and Q decisions, and combined language readiness. For L-V1.1, report the reader gate, total and critical scores, Agent identity, run ID and date, manuscript hash, independence and isolation checks, and run evidence locator. Cite specific sentences or edges for weak L03/L04 findings and specific units and bases for Q findings. Retain the full unit ledger for audit. For a standalone or partial review, report the inspected scope and the findings that scope supports.

Draft-era V2.5 added [W-V1.0](economic-narrative.md) to its text-acceptance calculation. Missing necessary information could be traced in its W ledger and chapter task. The L denominator counted the actual assessed units. Follow the recorded rules when reproducing that calculation. [Academic rubric](rubric.md) · [Portfolio governance](governance.md)
