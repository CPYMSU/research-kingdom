# Research Identity Records

Use the [Academic Writing Standards](academic-fields/INDEX.md) to learn how to write and review an academic field. Use the work's own Research Identity Records for its content, evidence and decisions. This distinction applies to a journal paper, a dissertation or a cross-study synthesis. Even a coherent manuscript can contain formally stated aims, hypotheses or novelty claims that need reconciliation with the actual research.

| Field | Question it answers |
| --- | --- |
| Research Aim | What research question do we ultimately want to answer, and what understanding should the work deliver? |
| Research Object | What phenomenon, system, class of objects or body of sources do we study? |
| Research Subject | Which properties, relationships, behavior or meanings within that object do we investigate? |
| Scientific Hypothesis | Where applicable, what proposition will the reasoning or evidence test? |
| Research Tasks | Which specific research questions must we resolve to fulfil the aim? |
| Scientific Results | What did the research establish, including null, contrary or otherwise limiting findings? |
| Scientific Novelty | What knowledge do those results add relative to the closest existing research? |
| Core Proposition | What important idea does the work's evidence and reasoning establish together? |
| Conclusion | How far does the completed argument deepen that idea, and what can readers now judge? |

## Establish the work's records

Locate the existing work directory and stable work ID. In `DISCIPLINE_SCOPE`, identify the declared discipline, the contribution type or types, and the evidence appropriate to each claim. If the claimed contribution crosses disciplines, identify its primary scope and any additional field needed to assess a particular claim. Use the [profile guidance](discipline-profiles.md) to record the applicable profile name and status and to distinguish discipline standards from institutional or venue requirements. Start from the current source versions and the author's actual decisions. Read the standards for the fields in scope. [All 22 fields and templates](academic-fields/INDEX.md)

- In an authorized setup, use the [blank template set](../assets/academic-records/) to create `ACADEMIC_RECORDS/` inside the private work directory. Keep each field's stable file and use the index to locate the active version. Records can cite canonical material elsewhere in the authorized workspace.
- Reuse the existing versioned CP, confirmed author brief, frozen protocols, evidence ledgers, formal registration and publication records. `11_CORE_PROPOSITION.md` is a pointer to the [existing approved CP](core-proposition-record.md). Use its [seven ordered moves](core-proposition-record.md#seven-sentence-core-proposition) to develop a candidate. When reusing a canonical record, add its path, version and exact locator. A copy of prose in a manuscript is evidence of what that manuscript says. An author confirmation needs its own source.
- Separate a sourced finding from how the author chooses to express it. Record the source version, actual evidence or reasoning, applicability, current status, material dependencies, candidate versions and the records of decisions. Trace claims to the original proof, measurement, model, design test, source passage or other applicable evidence. For novelty, identify the closest comparison and the specific new knowledge.
- Use stable IDs for substantial items within a field, such as `H01` for a hypothesis, `F01` for a finding, `M01` for a mechanism, `N01` for a novelty claim and `P01` for a formal defence provision. A complex item may have its own versioned file, such as `NOVELTY/N01.v001.md`. Link any shared evidence and reasoning from all fields that use them.
- Unknown material stays unverified. Give a reason where a field is inapplicable, such as a study organized around interpretive questions without a test hypothesis or a journal article with no formal defence requirement. A read-only task can locate the relevant sources and report gaps with manuscript locators. When reproducing a historical review, keep its rubric, source version, applicable named profile and any versioned requirements as recorded.

## Develop and revise the scientific meaning

A thesis built from several studies takes its tasks and defence claims from the [chain of the whole](long-form.md).

At the start, connect the discipline, relevance, object and literature to the problem, aim and subject. Make the tasks resolve the aim and state what evidence or reasoning can answer each question, test each hypothesis or decide each conjecture. Where the design uses hypotheses or prospective tests, maintain their original wording and classifications alongside actual results. A rejected hypothesis or counterexample can support a different interpretation or motivate a new candidate. Record when the new interpretation was developed and preserve the original test, specification or derivation and its result.

Develop the core proposition and novelty using the findings, their supporting reasoning and the closest literature. The result identifies the evidence or derivation and what follows. The novelty identifies the prior understanding and what the finding adds. A defence provision states the precise claim the author will defend and links to its evidence, reasoning and novelty. The conclusion answers the aim and draws the strongest supported inference from the work as a whole. Where applicable, state what the research changes in theory or in an identifiable decision.

When scientific meaning changes, record the evidence and the exact old and proposed wording in a separate candidate. Locate potentially affected fields and deliverable passages, then check which would actually change. A changed aim can affect the tasks, the support needed for the conclusions and how the dissertation and slides present the work. A verified contrary finding may make an existing claim unsafe to rely on and change the support for novelty, a defence provision or the CP. Report that consequence and use the existing scientific verification and author-decision process. Retain the prior active record, the rejected results and dated history. Merely improving phrasing leaves the active academic decision in use.

Use the existing authority process to activate substantive changes. Keep author confirmation, scientific support and authorization to rewrite a manuscript in their respective records. Where the author approves a changed CP, update its expression in the abstract before propagating the same argument through authorized downstream revisions.

## Express the same research in different deliverables

Before aligning wording, read each artifact independently and reconstruct its argument. Include passages that have no verbatim match in the other files. In the [function review](delivery-review.md), check whether the reader can recover the major question and its stakes before reading the aim, and whether the conclusion answers it. Pin each artifact's active location even when an earlier round made no edits there. Index validation establishes provenance and coverage only.

Register each current deliverable and its version with the applicable field IDs and actual locators. In a dissertation the introduction establishes the formal fields, the chapters develop and support the claims and the conclusion draws them together. An autoreferat gives the formally required statements and short supporting arguments. A slide deck gives the audience the corresponding claims and evidence at presentation scale. Preserve the applicable institutional format and give each field the level of explanation it needs. Locate slide numbers, headings and paragraphs in the **actual** version.

Compare scientific meaning at those locations. Check the object and subject, research aim, status of any hypotheses or conjectures, decisive findings, scope of novelty, and strength of each proposition. Verify that apparent contradictions come from actual wording or evidence. Judge expression in the context of the artifact and the intended audience. Record meaningful divergences and their source, with the minimum repair appropriate to the authorized task.

## Work with the index

```sh
python scripts/academic_records.py init WORK_DIR --work-id ID --profile "Discipline profile name"
python scripts/academic_records.py check WORK_DIR
python scripts/academic_records.py impact WORK_DIR RESEARCH_AIM
```

Use the Skill's script path and the existing work directory. Initialization fills missing template files and keeps existing content. Use `--profile` for an applicable named profile if useful and record its details in `DISCIPLINE_SCOPE`. The JSON index stores identifiers, version metadata, source locators and deliverable locations. Put academic wording in the associated record or its canonical source. Use work-relative paths for files within the work. For a file elsewhere in the authorized local workspace, record its exact path and pass that source folder with `--allow-root` to `check` or `impact`.

Each field has its stable record path and dependency IDs. An `active` source records its path, version, SHA-256 and source locator. A `confirmed` record includes its approval reference. Use `verified` for established scientific or formal source records where a separate approval of wording does not apply. Track `candidate` and `unverified` entries without making them active. Give `not_applicable` a reason. Record candidate and historical versions in the field's record. For `CORE_PROPOSITION`, point to the separate confirmed version and approval.

Each deliverable entry identifies its `kind` (`manuscript`, `dissertation`, `autoreferat` or `presentation`), `path`, `version`, and `fields` mapping stable field IDs to location lists. Add its SHA-256 when the exact artifact has been pinned. For example, an aim can occur in the dissertation's Introduction under Research Aim, a named autoreferat section and one or more actual slides. [Index template](../assets/academic-records/INDEX.json)

`check` reports record integrity and source drift. `impact` follows dependencies to potentially affected fields and registered passages. Run `impact` without field IDs to start from missing or changed active-source files. Its `impact_basis` distinguishes selected fields from file drift. A person or Agent judges whether changed bytes alter scientific meaning and whether the evidence supports the claims. The tools leave these judgments and existing approvals in their source records.
