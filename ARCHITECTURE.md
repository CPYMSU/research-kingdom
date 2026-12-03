# Research Kingdom architecture

[繁體中文](ARCHITECTURE.zh-Hant.md) · [README](README.md) · [Skill entry point](skills/research-kingdom/SKILL.md)

Research Kingdom applies the logic of doctoral research to collaboration with AI. A researcher should be able to show which evidence supports a conclusion, why an alternative was rejected and what would change the judgment. The workflow records those same decisions when people and agents review or revise a manuscript.

The public architecture combines versioned research records, independent scholarly judgment and authorized revision. A reviewer works from specific evidence toward a general finding. A writer starts from the strongest author-approved finding and develops its reasoning for the intended reader. Each direction has its own responsibilities and handoffs.

## 1. Choose the route

| Author's task | Route | Main output |
| --- | --- | --- |
| Check a claim, section, figure or draft comparison | Scientific review at the requested scope | Evidence-linked diagnosis and verification depth |
| Assess the whole work across three perspectives | Comprehensive Three-Institute Review | Three independently sealed judgments, eligible composite and scientific status |
| Understand and develop the argument | Scholarly Taste Committee | Chair's integrated interpretation, after seven specialists and the author liaison contribute |
| Improve an existing manuscript | Authorized committee revision | Versioned revision opinions, new draft and verification of adopted changes |
| Examine a completed chapter, synthesis or theoretical result in depth | Research Output Quality Review | Independent account of the knowledge added, overlooked findings and unresolved questions |
| Compare paragraph treatments from two systems | Optional BonfireAi and terminal editor comparison | A source-bound decision for every selected paragraph |

Output quality review can be initiated by the author, a committee or a reviewing institution under existing access permissions. Routine edits and scoped reviews load the records relevant to their task. [Routing rules](skills/research-kingdom/SKILL.md#choose-the-mode) · [Output quality review](skills/research-kingdom/references/result-quality-review.md)

## 2. Establish the research record

Each work has a stable identity and separately recorded authorities. A dissertation, autoreferat and slide deck can draw on the same academic fields while using different levels of detail. The 22 [Academic Writing Standards](skills/research-kingdom/references/academic-fields/INDEX.md) explain the function of each field. [Research Identity Records](skills/research-kingdom/references/academic-records.md) retain the work's actual versions, evidence and approvals.

| Record | What it establishes | When it changes |
| --- | --- | --- |
| Work and document version | The identity, artifact and scope of the material reviewed | A new draft, companion document or defined scope gets its own record |
| Standalone core proposition (CP) | The central argument the author has confirmed | Evidence may justify a candidate. Only explicit author approval activates its exact version |
| Aim, object, subject and tasks | What knowledge is sought, which phenomenon is studied, which relationships matter and which questions must be resolved | Update the affected fields when the scientific meaning changes |
| Hypotheses and research protocol | Which tests, specifications and classifications were specified and when | Preserve the frozen record and distinguish confirmatory from post-hoc work |
| Results, novelty, significance and conclusion | What was established, what it adds to the closest literature, whom it helps and what the findings imply together | Trace changes back to results, prior work and locations in the deliverables |
| Author brief | Binding requirements, preferences and context in the author's words, with the liaison's concrete interpretation | Discuss and confirm a materially changed brief before adopting it for writing |
| Revision opinions | What the Chair adopted, adapted, deferred or rejected and each adopted item's check | Bind a separate version of this file to the source draft and writing task |

This separation has a practical benefit. A clearer explanation of a hypothesis may be a local edit. A change to what the hypothesis tests affects the protocol, results and claims of novelty. Versioned fields and locators give the team a way to trace the second change across the dissertation, summary and presentation. A proposed change to the CP can be debated against the evidence while the approved version remains identifiable. [Core proposition record](skills/research-kingdom/references/core-proposition-record.md) · [Author brief](skills/research-kingdom/references/author-brief.md)

## 3. From first reading to a verified three-institute report

| Stage | Who acts | Inputs and work | Retained output or condition for proceeding |
| --- | --- | --- | --- |
| Scope and lock | Coordinator with the author | Identify the contribution, field and output. Pin the manuscript, exact approved CP and authorized evidence | A shared plan with file identities, scope and CP approval. If approval is missing, develop a candidate and obtain a decision before the full review |
| Independent first reading | Each institute lead | Read the locked manuscript in a fresh context with the other judgments, confirmed CP and supporting packet withheld | A manuscript-only first reading bound to the actual run |
| Specialist analysis | The assigned experts in each institute | Follow claims to data, calculations, definitions, figures, alternative explanations and closest research. Use the appropriate depth for each question | Separate source-linked interpretations. Specialists explain findings without assigning a current full-work score |
| Comparison and judgment | The same three leads | Use the approved CP, independent interpretations and authorized evidence. Compare the closest primary work and a relevant high-quality original study | Each lead records a complete qualitative conclusion, a holistic integer from 0 to 100 or NE, and the reason for the judgment |
| Seal and exchange | Coordinator and verifier | Check that the three reports and first readings refer to the same registered work and retain distinct runs | Preserve the original scores, scientific decisions, coverage and disagreement before sharing the reports |
| Synthesis | Coordinator | Compare the judgments after all applicable reports are sealed | Display the three scores and the equal-weight mean when all are final on the shared scope. Show absent, NE or provisional judgments explicitly |

| Institute | Judgment it owns | An example of a consequential gap |
| --- | --- | --- |
| Institute of Scientific Assessment | What the reasoning and evidence establish, and how reliable that conclusion is | A claimed effect changes when the published inference is confined to the actual comparison |
| Institute of Economic Thought & Scholarly Taste | How well the manuscript develops and communicates a consequential idea | A mechanism can be reconstructed from the results but the intended reader has to supply its crucial next step |
| Institute of Research Advancement | What the work adds relative to existing knowledge and which judgment that addition changes | The main result is already known, while a useful extension is left undeveloped |

Each lead judges the whole work within the institute's remit. The mean summarizes three judgments with equal weights. When a material scientific check fails or remains unresolved, the available mean is diagnostic and the formal grade is withheld. A scoped provisional score can communicate partial work while the shared composite stays unavailable. Pinned historical evaluations use their recorded criteria and sources. [Three Institutes Charter, with score anchors and commands](skills/research-kingdom/references/three-institutes.md)

Independent readings give the team a basis for distinguishing a judgment recovered from the draft from one supplied later by reviewers. Sealing before exchange reduces anchoring on the first score and retains meaningful dissent. Separate sessions and repeated reading cost time. That cost is warranted for a full comparison. A request about a single claim can stay with the applicable expert.

## 4. Adapt the evidence to the discipline

| Layer | What the reviewer uses it for |
| --- | --- |
| Universal research quality | Examine the question, reasoning, originality, evidence and integrity |
| Approved discipline profile | Use the field's objects, accepted evidence and calibrated anchors to judge contributions of that type |
| Institution or venue profile | Identify documented requirements for the relevant committee, program or publication |

A mathematical result can be checked by tracing a proof and testing a purported counterexample against its assumptions. An engineering model can reproduce a benchmark while a performance claim still needs measurements in the stated operating conditions. An economic estimate can be checked for the comparison that identifies it and for which agents would change their behavior. A historical interpretation needs source context and a way to address contrary evidence. The common workflow binds and records the judgment in every case. The field supplies what counts as evidence. [Discipline guidance](skills/research-kingdom/references/discipline-profiles.md) · [Calibration](skills/research-kingdom/references/discipline-calibration.md)

The Economics Research Evaluation companion packages economics-specific reasoning and review roles for Claude Code and other hosts. Its current full numeric reviews use Research Kingdom's three-institute workflow. [Economics companion architecture](https://github.com/CPYMSU/econ-research-evaluation/blob/main/ARCHITECTURE.md)

## 5. Turn an assessment into authorized feedback

1. The Chair reads the manuscript alone and the seven specialists develop independent interpretations. Their roles cover the central proposition, abstract, introduction, theory, model, data and conclusion.
2. The liaison checks the author's guidance and its scope. The coordinator seals the inputs for the Chair's second turn. The same Chair then considers the specialist readings, evidence, source records and author brief. The integrated conclusion explains which interpretations the Chair retained or changed and why.
3. The Chair records decisions in a standalone revision-opinions file. For each adopted or adapted item, it gives the source location, decision, assigned work and verification check. A revision that changes the proposition requires approval of the new CP. Any manuscript revision requires separate author authorization.
4. The writer or assigned editors work on the authorized items in a separate draft. An integrator verifies consequential claims and the joins between blocks. The change record links each revised passage back to the review item and its check.
5. A later review can start from the new version. The previous assessment stays attributable to the draft and evidence on which it was based.

This feedback cycle gives a researcher an answer to a concrete question. If an earlier review found that a comparison did not distinguish two explanations, the revision record can state whether the team narrowed the claim, supplied the missing comparison or deferred the question. The report therefore remains useful when an agent or editor changes between rounds. [Creative committee](skills/research-kingdom/references/creative-committee.md) · [Revision opinions](skills/research-kingdom/references/revision-opinions.md)

## 6. Parallel editing and independent paragraph comparisons

| Design decision | Why it helps | Detail that still needs coordination |
| --- | --- | --- |
| Assign coherent, nonoverlapping blocks to editors | An editor can repair local reasoning and prose directly within the authorized scope | Each editor reads relevant neighbors and works from the same locked version |
| Issue a short read-only terms, symbols and evidence card | A local rewrite can retain the same definitions, notation and strength of inference as the rest of the work | A change to a shared convention needs a Chair decision |
| Give the next editor the preceding finished text before closing the join | A reader can follow the argument, referents and time frame across edited blocks | A later change to the preceding ending triggers another join check |
| Escalate only consequential cross-block questions | The Chair can focus on decisions about evidence, redundant sections and shared terms | Keep short `EVIDENCE`, `OVERLAP` or `TERM` flags with source locations |
| Integrate a shared Word file in one pass | Concurrent edits can produce a single checkable manuscript | The integrator verifies coverage, decisions and the resulting version |

When an authorized Bonfire project and its server support paragraph control, BonfireAi supplies a second reading and the assigned Codex or Claude Code editor seals a first pass before seeing that proposal. The editor compares both readings against the source and logs `adopt`, `revise_and_adopt` or `keep_original` with a specific reason for every selected paragraph. The record binds the decision to the draft revision, paragraph ID and source hash. Failed or pending work stays visible, and changed source text requires a new comparison. This makes agreement and disagreements inspectable and preserves passages that already work. It adds a comparison pass, so teams can enable it where that extra evidence matters. [Paragraph editing](skills/research-kingdom/references/paragraph-review.md) · [Paragraph comparison and CLI](skills/research-kingdom/references/paragraph-comparison.md)

## 7. Review an important research output

A completed proposition, chapter or synthesis can receive a separate qualitative review. The Advancement lead first reads the locked output alone and must be independent of its principal creators. Five specialists then supply distinct evidence to the same lead.

| Role | Deliverable |
| --- | --- |
| Research index | A map of relevant works, versions, protocols, results and gaps in the source inventory |
| Findings | What each source establishes, which counterevidence matters and which findings the output omitted |
| Literature | Closest original work and the scope of the candidate's originality |
| Concepts | Definitions, distinctions, assumptions and the validity of theoretical inferences |
| Synthesis | The extra explanation the findings can support together, including material alternatives |
| Advancement lead | A qualitative disposition with located evidence, priorities and material disagreement |

Consider a thesis chapter built from several studies. It can repeat every study accurately and still leave their common implication unexplained. The synthesis role asks which findings jointly establish a stronger proposition and which inference would require additional evidence. This review is useful at milestones and on request. It does not need to run after each paragraph change. [Output quality roles, workflow and sample report](skills/research-kingdom/references/result-quality-review.md)

## 8. See the consequences in a review

The public rain-garden case is fictional. The experiment records lower overflow in a bench apparatus. The earlier report already describes the same routing rule. The recorded values can support the comparison made on the apparatus, while claims about inventing the rule or performance in real storms would require different evidence. Missing calibration also affects the confidence a reader should place in the measured difference.

The architecture keeps all three questions in view. The evidence review can identify the measurement issue. The writing review can explain why the apparatus result is still worth stating precisely. The contribution review can locate the earlier work and distinguish the new comparison from the established rule. A report can retain all three findings and the concrete checks they imply, even while qualification for a formal grade is open. [Try the case and inspect its artifacts](examples/README.md)

## 9. What is enforced by code and what the host must do

| Component | Responsibility |
| --- | --- |
| [Skill and role instructions](skills/research-kingdom/SKILL.md) | Route tasks, select the right agent roles and define their access, reviews and deliverables |
| [Review record checker](skills/research-kingdom/scripts/agent_review.py) | Check registered files, run identifiers, review coverage and output-review records |
| [Committee checker](skills/research-kingdom/scripts/committee_review.py) | Verify the retained first reading, second-turn handoff, source quotations and records required for an authorized draft |
| [Institute checker](skills/research-kingdom/scripts/institute_review.py) | Check the shared plan and workflow records, validate the three seals and calculate the eligible composite |
| [Discipline profile checker](skills/research-kingdom/scripts/discipline_profile.py) | Check the versioned discipline profile and approval records |
| Agent host and coordinator | Dispatch real sessions, restrict first-read inputs, route evidence to authorized reviewers, and apply the author's permissions |
| Researchers and specialized agents | Decide whether a data source, proof, primary comparison or interpretation supports a particular conclusion |

File hashes detect changes to registered artifacts. Run identifiers and retained replies make the recorded handoff checkable. Actual context isolation depends on what the host sent to each session. If the host can only support a shared-context role pass, label that mode accurately. An unverified or incomplete review stays visible at its actual level of coverage. Manuscripts, unpublished data, author guidance and review results stay in the authorized workspace. [Review modes](skills/research-kingdom/references/agent-reviews.md) · [Release history](https://github.com/CPYMSU/research-kingdom/releases)

Bonfire BIU hosting is an optional service for creating and opening a private research page. The [API contract](api/README.md) describes that service. The paragraph comparison takes a compatible Bonfire Research server and separate access to the selected project. Local research records and assessment can be used with the documented host and role instructions. [Terminal quickstart](README.md#bonfire-biu-integration)
