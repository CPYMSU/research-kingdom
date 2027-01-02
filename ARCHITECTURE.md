# Research Kingdom architecture

[繁體中文](ARCHITECTURE.zh-Hant.md) · [README](README.md) · [Skill entry point](skills/research-kingdom/SKILL.md)

Research Kingdom applies the logic of doctoral research to collaboration with AI. A researcher should be able to show which evidence supports a conclusion, why an alternative was rejected and what would change the judgment. The workflow records those same decisions when people and agents review or revise a manuscript.

The public architecture combines versioned research records, independent scholarly judgment and authorized revision. A reviewer works from specific evidence toward a general finding. A writer starts from the strongest author-approved finding and develops its reasoning for the intended reader. Each direction has its own responsibilities and handoffs.

**Three slots for a full review.** The [central dispatcher](skills/research-kingdom/references/orchestration.md) reserves native sessions within the live budget, resumes from a private checkpoint and audits each contribution. It uses the existing coordinator. The roster covers 47 current roles and one historical role. The research question determines which duties apply.

## 1. Choose the route

| Author's task | Route | Main output |
| --- | --- | --- |
| Check a claim, section, figure or draft comparison | Scientific review at the requested scope | Evidence-linked diagnosis and verification depth |
| Assess the whole work across three perspectives | Comprehensive Three-Institute Review | Three independently sealed judgments, eligible composite and scientific status |
| Understand and develop the argument | Scholarly Taste Committee | Chair's integrated interpretation, after seven specialists and the author liaison contribute |
| Improve an existing manuscript | Authorized committee revision | Versioned revision opinions, new draft and verification of adopted changes |
| Optimize for a named journal | Office of Journal Submission Strategy | Journal profile, fit, targeted revisions and simulated editorial screening |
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
| Benchmark | Two builders and a challenger, before any scoring | Take the finished benchmark of the field. If there is none, agents build it from the greatest works of the field and its strictest demands on proof | A [benchmark](skills/research-kingdom/references/benchmark.md) without a gap. Without it every score stays provisional |
| Scope and lock | Coordinator with the author | Identify the contribution, field and output. Pin the manuscript, the benchmark and authorized evidence | Shared work identity, scope and comparison basis, with the CP designated approved, candidate or absent |
| Independent first reading | Each institute lead | Read the locked manuscript in a fresh context with the other judgments, confirmed CP and supporting packet withheld | A manuscript-only first reading bound to the actual run |
| Specialist analysis | The assigned experts in each institute | Follow claims to data, calculations, definitions, figures, alternative explanations and closest research. Use the appropriate depth for each question | Separate source-linked interpretations. Specialists explain findings without assigning a current full-work score |
| Comparison and judgment | The same three leads | Use any applicable approved CP alongside independent interpretations and authorized evidence. Compare the closest primary work and a relevant high-quality original study | Each lead records a complete qualitative conclusion, an integer from 0 to 100 or NE, and the reason for the judgment |
| Seal and exchange | Coordinator and verifier | Check that the three reports and first readings refer to the same registered work and retain distinct runs | Preserve the original scores, scientific decisions, coverage and disagreement before sharing the reports |
| Synthesis | Coordinator | Compare the judgments after all applicable reports are sealed | Display supported same-scope means as final, provisional or diagnostic. Show execution and scientific status separately. Keep the mean open when a number is missing or scopes differ |

| Institute | Judgment it owns | An example of a consequential gap |
| --- | --- | --- |
| Institute of Scientific Assessment | What the reasoning and evidence establish, and how reliable that conclusion is | A claimed effect changes when the published inference is confined to the actual comparison |
| Institute of Economic Thought & Scholarly Taste | What the work teaches about how the world runs, and whether it proves a system or explains its own object | The study explains a small phenomenon well and closes with a remedy. One of its results touches a wider system, but neither its analysis nor its argument proves it |
| Institute of Research Advancement | What the work adds relative to existing knowledge and which judgment that addition changes | The main result is already known, while a useful extension is left undeveloped |

Each lead judges the whole work within the institute's remit. The lead answers one question of its own, does one piece of the work again and decides twenty statements with yes or no. Every yes needs a quoted passage. Common statements earn 2 points and rare ones up to 8. A score can therefore lie anywhere from 0 to 100, and 85 or more needs an equal among [works that changed what people know or do](skills/research-kingdom/references/ruler.md). One general impression can then no longer be written down three times, and a wrong central number halves the science score. [Institute scores](skills/research-kingdom/references/institute-scores.md)

One row of Scholarly Taste is a gate. The analysis has to prove what the parts do to a larger whole and how this whole acts back, and the question, the main result, the explanation and the conclusion have to rest on this proof. The reviewer lets the object stand alone. If the argument still stands, the work has explained its object only. The Taste sum is then divided by two, the composite carries the status `FILTERED` and no formal grade is given. Dividing keeps the filtered works apart from each other, which a common ceiling does not. The other two scores stand, because careful and useful work deserves its own numbers. We made this a gate and no mere row of points because a well-made study of a small thing otherwise collects enough points elsewhere to look like great research. [From the phenomenon to the system](skills/research-kingdom/references/system-thinking.md) · [Papers that prove a system](skills/research-kingdom/references/system-papers.md)

Each lead also estimates the expected influence with the institute's own standard. The number is a place among 100 comparable works after ten years. We first added up points for five steps of influence. In a test with old papers the sum showed no relation to the later citations of papers that the readers did not know, while a direct estimate of the place did. The steps therefore give reasons and earn no points. [Expected influence](skills/research-kingdom/references/expected-influence.md)

A second reader decides the same statements alone. One reader can misread a passage without noticing it, and two models share fewer habits than two runs of one model. An answer stays a yes only when both find it in the passage. [Statement guide](skills/research-kingdom/references/statement-guide.md)

The mean summarizes three judgments with equal weights. When a material scientific check fails or remains unresolved, the available mean is diagnostic and the formal grade is withheld. A shared provisional average requires three supported numbers for the same assessed scope. Execution status stays visible. Pinned historical evaluations use their recorded criteria and sources. [Three Institutes Charter, with records and commands](skills/research-kingdom/references/three-institutes.md)

Independent readings give the team a basis for distinguishing a judgment recovered from the draft from one supplied later by reviewers. Sealing before exchange reduces anchoring on the first score and retains meaningful dissent. Separate sessions and repeated reading cost time. That cost is warranted for a full comparison. A request about a single claim can stay with the applicable expert.

### Agent organization

The arrows below show who hands evidence or decisions to whom. In a scored review, the institute lead receives that material after its manuscript-only first read is retained. Each role is a fictional AI persona. The technical ID points to the portable assignment. [Full personnel registry](skills/research-kingdom/references/personnel-registry.json)

#### Scientific Assessment

~~~mermaid
flowchart TB
    Q["Research question and originality<br/>A02 and A05"] --> Lead["A01 Prof. Dr. Edmund Lu<br/>Scientific assessment, verification and score"]
    M["Methods and empirical evidence<br/>A03 and A04"] --> Lead
    V["Figures, tables and argument<br/>A06 and A07"] --> Lead
    X["When applicable<br/>Reader, publication or discipline<br/>A08 to A10"] --> Lead
~~~

| Staff ID | Persona and assignment | Agent ID | Worked example |
| --- | --- | --- | --- |
| A01 | Prof. Dr. Edmund Lu · President and Chief Scientific Reviewer | [`research_council`](skills/research-kingdom/agents/research_council.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_council) |
| A02 | Prof. Dr. Adrian Shen · Director of Research Questions and Propositions | [`research_question`](skills/research-kingdom/agents/research_question.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_question) |
| A03 | Prof. Dr. Victor Cheng · Director of Mathematical and Methodological Review | [`research_methods`](skills/research-kingdom/agents/research_methods.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_methods) |
| A04 | Dr. Marcus Xu · Director of Empirical Evidence Audit | [`research_evidence`](skills/research-kingdom/agents/research_evidence.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_evidence) |
| A05 | Prof. Dr. Julian Zhou · Director of Originality and Literature Review | [`research_originality`](skills/research-kingdom/agents/research_originality.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_originality) |
| A06 | Dr. Clara Lin · Director of Scientific Visualization | [`research_visuals`](skills/research-kingdom/agents/research_visuals.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_visuals) |
| A07 | Dr. Eleanor Ye · Director of Language and Argument Review | [`research_language`](skills/research-kingdom/agents/research_language.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_language) |
| A08 | Dr. Sophie Tang · Independent Scholarly Reader | [`research_reader`](skills/research-kingdom/agents/research_reader.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_reader) |
| A09 | Dr. Helena Su · Director of Publication and Scholarly Records | [`research_publication`](skills/research-kingdom/agents/research_publication.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_publication) |
| A10 | Prof. Dr. Felix Han · Director of Disciplinary Standards | [`research_discipline`](skills/research-kingdom/agents/research_discipline.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_discipline) |

The article and thesis profiles assign the question, methods, evidence, originality, visuals and language specialists. Reader, publication and discipline assignments depend on scope. For a new discipline profile, the discipline specialist builds the proposal and a separate council Agent reviews its evidence. [Assessment profiles and when to dispatch each role](skills/research-kingdom/references/agent-reviews.md)

#### Economic Thought and Scholarly Taste

~~~mermaid
flowchart TB
    Writerly["Core proposition, abstract and introduction<br/>T02 to T04"] --> Chair["T01 Prof. Dr. Alexander Gu<br/>Whole-work interpretation and taste judgment"]
    Analysis["Theory, model and data<br/>T05 to T07"] --> Chair
    Conclusion["Conclusion<br/>T08"] --> Chair
    Author["Author"] <-->|Intention and feedback| Liaison["T09 Dr. Vivian Bai<br/>Versioned author brief"]
    Liaison --> Chair
    Chair --> Report["Read-only judgment"]
    Chair --> Plan["Revision decisions and checks"]
    Author -->|Explicit writing authorization| Plan
    Plan --> Writer["T10 Dr. Arthur Liu<br/>Writer and integrator"]
    Writer --> Draft["Separate verified draft"]
    Journal["T11 Dr. Lydia Lin<br/>Journal profile and fit"] -->|After independent reading| Chair
    Draft --> Screen["Fresh simulated editorial screening"]
~~~

| Staff ID | Persona and assignment | Agent ID | Worked example |
| --- | --- | --- | --- |
| T01 | Prof. Dr. Alexander Gu · Chair of Economic Thought and Scholarly Taste | [`research_creative_chair`](skills/research-kingdom/agents/research_creative_chair.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_creative_chair) |
| T02 | Prof. Dr. Theodore Xie · Chief Economist for the Core Proposition | [`research_creative_core`](skills/research-kingdom/agents/research_creative_core.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_creative_core) |
| T03 | Prof. Dr. Elizabeth Song · Chief Economist for the Abstract | [`research_creative_abstract`](skills/research-kingdom/agents/research_creative_abstract.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_creative_abstract) |
| T04 | Prof. Dr. Nicholas Xiao · Chief Economist for Research Context and Introduction | [`research_creative_introduction`](skills/research-kingdom/agents/research_creative_introduction.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_creative_introduction) |
| T05 | Prof. Dr. Leonard Liang · Chief Economist for Mechanisms and Human Decisions | [`research_creative_theory`](skills/research-kingdom/agents/research_creative_theory.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_creative_theory) |
| T06 | Prof. Dr. Felix He · Chief Economist for Models and Economic Reasoning | [`research_creative_model`](skills/research-kingdom/agents/research_creative_model.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_creative_model) |
| T07 | Dr. Daniel Fang · Chief Economist for Empirical Discovery | [`research_creative_data`](skills/research-kingdom/agents/research_creative_data.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_creative_data) |
| T08 | Prof. Dr. Samuel Zhang · Chief Economist for Implications and Conclusion | [`research_creative_conclusion`](skills/research-kingdom/agents/research_creative_conclusion.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_creative_conclusion) |
| T09 | Dr. Vivian Bai · Author Liaison and Research Secretary | [`research_author_liaison`](skills/research-kingdom/agents/research_author_liaison.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_author_liaison) |
| T10 | Dr. Arthur Liu · Managing Editor of Scholarly Expression | [`research_writer`](skills/research-kingdom/agents/research_writer.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_writer) |
| T11 | Dr. Lydia Lin · Director of Journal Submission Strategy | [`research_journal_strategy`](skills/research-kingdom/agents/research_journal_strategy.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_journal_strategy) |

In a scored review, the seven experts and Chair complete Scholarly Interpretation. The liaison handles actual author requirements when applicable. In composition, the author brief and separate approval govern writing. An authorized revision activates the writing path and can delegate local expression to assigned editors. Additional approval is required to activate a changed scholarly proposition. `T01` through `T11` in this chart identify staff roles. The six `taste:T01`–`taste:T06` findings summarize the Chair's judgment. [Committee authority and role guides](skills/research-kingdom/references/creative-committee.md)

T11 is an optional Taste Institute strategy role, not an eighth core expert or academic scorer. Venue evidence reaches the Chair after independent reading. A fresh simulation and evidence check assess authorized drafts; A09 verifies actual submission. [JOM-V1.0](skills/research-kingdom/references/journal-submission-strategy.md)

#### Research Advancement

~~~mermaid
flowchart TB
    Index["O02 Index<br/>Works, versions and source gaps"]
    Index --> Findings["O03 Scientific findings"]
    Index --> Literature["O04 Closest scholarship"]
    Index --> Concepts["O05 Concepts and theory"]
    Findings --> Packet["Located findings, distinctions and alternatives"]
    Literature --> Packet
    Concepts --> Packet
    Packet --> Synthesis["O06 Synthesis and value<br/>What the findings establish together"]
    Packet --> Lead["O01 Prof. Dr. Benjamin Meng<br/>Independent report"]
    Synthesis --> Lead
~~~

| Staff ID | Persona and assignment | Agent ID | Worked example |
| --- | --- | --- | --- |
| O01 | Prof. Dr. Benjamin Meng · President and Chief Research Output Examiner | [`research_quality_lead`](skills/research-kingdom/agents/research_quality_lead.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_quality_lead) |
| O02 | Dr. Isaac Qin · Director of Research Archives and Indexing | [`research_quality_index`](skills/research-kingdom/agents/research_quality_index.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_quality_index) |
| O03 | Prof. Dr. Gabriel Zhao · Director of Scientific Findings Review | [`research_quality_findings`](skills/research-kingdom/agents/research_quality_findings.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_quality_findings) |
| O04 | Prof. Dr. Oliver Fu · Director of Literature and Disciplinary Value | [`research_quality_literature`](skills/research-kingdom/agents/research_quality_literature.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_quality_literature) |
| O05 | Prof. Dr. Helena Wei · Director of Conceptual and Theoretical Review | [`research_quality_concepts`](skills/research-kingdom/agents/research_quality_concepts.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_quality_concepts) |
| O06 | Prof. Dr. Sebastian Luo · Director of Research Synthesis and Knowledge Advancement | [`research_quality_synthesis`](skills/research-kingdom/agents/research_quality_synthesis.toml) | [Example](skills/research-kingdom/references/role-examples.md#research_quality_synthesis) |

The Advancement lead receives the index and all specialist interpretations for the final report. A standalone output review ends in a qualitative disposition. In the comprehensive assessment, the lead also owns the Advancement score. [Output review handoffs](skills/research-kingdom/references/result-quality-review.md) · [Economics companion roles](https://github.com/CPYMSU/econ-research-evaluation/blob/main/ARCHITECTURE.md)

### Independent opportunity report

The [Institute for Economic Question Discovery](skills/research-kingdom/references/question-discovery.md) reports to Taste after every sealed review, including a desk rejection. Q01 locks neutral observations. Q11–Q18 independently develop questions. The host seals every approach before Q19 consolidates them. Only then do the six blind tests start. Q03 checks the full record. Q20 separately examines [extensions to solved theories](skills/research-kingdom/references/theory-frontier.md). The delivery verifier checks the review and the external report together. Scientific scores and author credit never depend on a proposal. Calibration uses separate synthetic cases and a separate key.

## 4. Adapt the evidence to the discipline

| Layer | What the reviewer uses it for |
| --- | --- |
| Universal research quality | Examine the question, reasoning, originality, evidence and integrity |
| Approved discipline profile | Use the field's objects, accepted evidence and calibrated anchors to judge contributions of that type |
| Institution or venue profile | Identify documented requirements for the relevant committee, program or publication |

A mathematical result can be checked by tracing a proof and testing a purported counterexample against its assumptions. An engineering model can reproduce a benchmark while a performance claim still needs measurements in the stated operating conditions. An economic estimate can be checked for the comparison that identifies it and for which agents would change their behavior. A historical interpretation needs source context and a way to address contrary evidence. The common workflow binds and records the judgment in every case. The field supplies what counts as evidence. [Discipline guidance](skills/research-kingdom/references/discipline-profiles.md) · [Calibration](skills/research-kingdom/references/discipline-calibration.md)

The general template asks for as much as any preset. When no benchmark fits a field, two builders search alone and a third agent tries to bring their entries down, so that the bar does not depend on what one reader happens to remember. [Benchmark of a field](skills/research-kingdom/references/benchmark.md)

The Economics Research Evaluation companion packages economics-specific reasoning and review roles for Claude Code and other hosts. It carries an exact copy of this Skill's rules and programs. [Economics companion architecture](https://github.com/CPYMSU/econ-research-evaluation/blob/main/ARCHITECTURE.md)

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

## 8a. English language quality before submission

A07 owns the optional ELQA-V1.0 English diagnostic. Offline candidate rules and actual contextual review produce a reconciled sentence/error ledger; Python verifies the snapshot partition, version hashes, candidate dispositions, error deduplication and exact score arithmetic. The host remains responsible for faithful extraction, complete actual model review, expert adjudication and meaning preservation. T10 makes authorized edits after scientific interpretation; a fresh A07 audit and T11 editorial simulation assess the final English version. No new institute, personnel identifier or academic/JFS score weight is created. [ELQA protocol](skills/research-kingdom/references/english-language-quality.md)

## 8b. V2.7 economics capacity and portfolio governance

AQS continues to use the V2.6 /4 independent academic workflow. CRS-V1.0 adds a separate fixed-capacity record: Taste owns thought and expression, Advancement owns originality and real-world significance, Scientific Assessment owns ERQ and MRQ. After independent intake and specialist handoff, each lead includes its two exact rows in its own judgment before sealing. The capacity verifier checks source and scope binding, six fixed states, subcriterion arithmetic, independent AQS and scientific status. Confirmed absence is zero; unresolved evidence or abstention withholds the total. The host establishes the substantive results and actual independent work; a calculator does not verify scientific truth from a number alone.

Current economics portfolio ranking uses verified CRS; specialist seats use AQS and explicit relevant dimension minima, comprehensive seats use CRS. The verifier reopens source reviews, rejects old-score eligibility, preserves submission/approval rules and reports six-dimensional strength with coverage and bounds. Historical ledgers are replay-only. See [the capacity protocol](skills/research-kingdom/references/comprehensive-research-score.md) and [governance](skills/research-kingdom/references/governance.md).

## 9. What is enforced by code and what the host must do

| Component | Responsibility |
| --- | --- |
| [Skill and role instructions](skills/research-kingdom/SKILL.md) | Route tasks, select the right agent roles and define their access, reviews and deliverables |
| [Review record checker](skills/research-kingdom/scripts/agent_review.py) | Check registered files, run identifiers, review coverage and output-review records |
| [Committee checker](skills/research-kingdom/scripts/committee_review.py) | Verify the retained first reading, second-turn handoff, source quotations and records required for an authorized draft |
| [Institute checker](skills/research-kingdom/scripts/institute_review.py) | Check the shared plan and workflow records, validate the three seals, apply the gate on the system and calculate the eligible composite |
| [Expression base](skills/research-kingdom/scripts/expression_base.py) | Brief the builders of a field's concepts, look up every quotation, list passages to read, check a reader's ledger and compare two versions. It never judges meaning |
| [Benchmark checker](skills/research-kingdom/scripts/benchmark.py) | Write neutral briefs for the builders, name what a benchmark still lacks and lock its digest into the plan |
| [Claude Code roles](skills/research-kingdom/scripts/claude_agents.py) | Turn the role files into Claude Code agents and stop when a copy differs |
| [Discipline profile checker](skills/research-kingdom/scripts/discipline_profile.py) | Check the versioned discipline profile and approval records |
| Agent host and coordinator | Dispatch real sessions, restrict first-read inputs, route evidence to authorized reviewers, and apply the author's permissions |
| Researchers and specialized agents | Decide whether a data source, proof, primary comparison or interpretation supports a particular conclusion |

File hashes detect changes to registered artifacts. Run identifiers and retained replies make the recorded handoff checkable. Actual context isolation depends on what the host sent to each session. If the host can only support a shared-context role pass, label that mode accurately. An unverified or incomplete review stays visible at its actual level of coverage. Manuscripts, unpublished data, author guidance and review results stay in the authorized workspace. [Review modes](skills/research-kingdom/references/agent-reviews.md) · [Release history](https://github.com/CPYMSU/research-kingdom/releases)

Bonfire BIU hosting is an optional service for creating and opening a private research page. The [API contract](api/README.md) describes that service. The paragraph comparison takes a compatible Bonfire Research server and separate access to the selected project. Local research records and assessment can be used with the documented host and role instructions. [Terminal quickstart](README.md#bonfire-biu-integration)
