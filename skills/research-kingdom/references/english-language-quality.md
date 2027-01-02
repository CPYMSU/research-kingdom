# English Language Quality Assessment · ELQA-V1.0

When delivering a review, preserve the English decision and require the separate [research opportunity report](question-discovery.md). English diagnostics and the discovery tests never share points or deductions.

Economics · [ERES/1](economic-expression.md). For economics run the extra card and composite commands after ELQA. Return all language scores, evidence and [blind statuses](economic-blind-tests.md) separately. Preserve ELQA readiness.

ELQA measures observable English-language defects per thousand included words using a reproducible, versioned record. It is a separate diagnostic, not an academic score, not an AI-authorship detector, not a measure of scientific novelty and not an imitation of any publisher's proprietary score. The weights, penalty multiplier, grade thresholds and 95-point target are provisional internal design conventions and require calibration against independently reviewed manuscripts. Do not convert an MDPI or other publisher score into ELQA or claim that ELQA predicts it.

## 1. Four complementary layers and authority

| Layer | Question | Owner or workflow |
| --- | --- | --- |
| ELQA | Is the English correct, precise, natural and readable at sentence level? | A07, research_language |
| L/Q/W | Does the local reasoning and wording communicate the supported meaning? | Existing language and statement-validity diagnostics |
| Scholarly Taste | Does the full argument communicate the real contribution and new judgment? | Existing Taste Chair and specialists |
| JFS | Does the work communicate its real value to the target journal's audience? | T11, journal submission strategy |

Retain existing three-institute judgments, scientific gates, appointments, historical scores and personnel identifiers. ELQA is not added to those calculations or to JFS. A07 can perform a read-only English audit, propose located corrections, and edit only when assigned a block within an author-authorized revision. T11 uses the result for submission preparation; the Chair and authorized writer preserve the approved CP, evidence and revision scope. A fresh post-edit review verifies the final version. A high ELQA score does not clear G/Q/W issues or journal requirements.

Activate for explicit English assessment, proofreading, grammar review, sentence-level editing or a full English-language submission preparation. Do not force this complete audit into a scoped argument/readability review, a non-English manuscript or an unrelated academic score. A requested excerpt may receive a scoped ELQA score; it cannot establish full-manuscript quality. For mixed-language works, record the included English scope and exclusions.

## 2. Freeze source and inventory before looking for errors

Use Python 3.9+ (standard library only). Copy the templates in [assets/english-quality](../assets/english-quality/) to a private review directory for each manuscript version. Never commit populated unpublished records, prose or reviews to a public repository.

1. Lock the exact original file (DOCX, PDF, LaTeX, text or other manuscript) and its SHA-256. Extract a UTF-8 text snapshot named source.txt using the host's appropriate document tools. Preserve reading order and all original text in the selected scope. Reconcile it with the actual rendered manuscript, including titles, abstract, main text, prose footnotes, captions, table prose and substantive appendices. Record actual scope and missing content. Do not declare full extraction verified if any necessary portion cannot be read. A scoped snapshot must be explicitly labeled SCOPED. The scoring script validates the snapshot digest and partition, not the accuracy of the host's document extraction.
2. Partition the snapshot into sentences or standalone language units, each with a stable unit ID, exact text, original manuscript locator and start/end offsets (zero-based Unicode code points; end exclusive). Offsets refer to the unmodified UTF-8 text decoded without newline conversion, not byte positions. Respect abbreviations, decimal points, equations and headings. The inventory must cover every non-whitespace character of the snapshot in order without overlap. Include legitimate prose even if long, technical or difficult. Mark EXCLUDE with a specific reason and review_status NA for pure bibliography entries, bare equations, mechanical labels, direct quotations not subject to author editing, non-English text and comparable non-auditable matter. Do not exclude difficult authored English. Missing or unreadable text is not an exclusion that permits FULL coverage.
3. Record the work, manuscript version and digest, snapshot digest, scope, English variant (US/UK or actual venue convention), reviewer, date, model backend and execution mode in review.json. Attest inventory_verified and extraction_verified only after actual reconciliation with the original. For each included unit, record PENDING until it has received a contextual language review, then REVIEWED and an actual model run/session or retained review-batch identifier. Keep original outputs or batch logs privately. A local or host model may review batches with neighboring paragraphs and shared term/style card. Never invent model execution or reviewer IDs. The audit script validates the form of these records, not whether a human/model actually read the prose.

The source snapshot and ledgers stay in the authorized private workspace. The bundled rule and score programs are offline and do not transmit text. Contextual review uses the authorized host model or a user-provided local model. There is no bundled language model or third-party grammar API. Do not claim local-only or complete author confidentiality for hosted inference; disclose which backend actually processed the text and its applicable privacy conditions. Do not transmit manuscripts to external grammar services without authorization.

## 3. Two-pass detection, contextual adjudication

Run the local conservative rule scan across the included units. ELQA-RULES-V1.0 flags repeated internal spaces, spaces before punctuation, possible missing spaces after commas, repeated words and repeated punctuation. These are candidates, not automatically confirmed errors. Valid constructions (e.g. “that that estimate”), mathematics, quoted material and discipline conventions may trigger candidates. Broader spelling, grammar, vocabulary and readability detection is the contextual model's job; the bundled scanner is not a comprehensive grammar checker.

Independently review each included unit with the model and enough neighboring text to recover the intended meaning. Use the 38 categories below, actual venue requirements, a protected glossary (terms, variable names, symbols, acronyms, names and citation conventions), and the author's valid linguistic variant. Check relevant paragraph transitions when needed. Do not rewrite good sentences to demonstrate activity. Passive voice, long sentences, nominalizations, specialized words, US/UK spelling and alternate valid style are not errors by themselves. Confirm a readability defect only if it causes observable difficulty, redundancy or ambiguity for the intended scholarly reader. Template-like language may be diagnosed for an actual defect, never as proof of AI authorship.

Reconcile rule and model candidates in errors.csv. Keep all rule candidate dispositions: the audit reruns the scanner and checks the unit, exact span and code for each. For a model finding use the smallest meaningful original span in the sentence, with exact start/end offsets relative to that unit. For an omitted word use an adjacent nonempty anchor and a replacement that inserts it. Give the reason, correction (empty replacement may mean deletion), actual reviewer, code, severity and meaning status. If a rule candidate is recategorized, preserve its original rule-code/span row as a linked DUPLICATE of the confirmed primary, or dismiss it with a concrete reason if it is not a real defect. A row cannot serve as a duplicate of itself or a nonconfirmed finding.

Each underlying defect is charged once, under its primary code. Link secondary overlapping manifestations as DUPLICATE; the calculator rejects overlapping confirmed spans. Distinct independent errors at different locations count separately even if the same code repeats. Choose the shortest useful spans; do not create artificial multiple rows or broad spans to manipulate the score. If two independent problems cannot be represented by disjoint meaningful spans, record one primary with the greater severity and explain both manifestations. Link L/Q/W or scientific findings separately, without a second ELQA penalty.

## 4. Error taxonomy (38 codes)

| Code | Grammar (GR, 35%) |
| --- | --- |
| GR01 | Subject–verb agreement |
| GR02 | Articles/determiners |
| GR03 | Verb form/tense/aspect |
| GR04 | Noun number/countability |
| GR05 | Prepositions |
| GR06 | Possessives, pronouns and grammatical reference |
| GR07 | Clause structure, fragments and run-ons |
| GR08 | Parallel structure |
| GR09 | Modifier placement |
| GR10 | Other grammatical construction or complementation |

| Code | Readability (RD, 30%) |
| --- | --- |
| RD01 | Unnecessary wordiness |
| RD02 | Unnecessarily complex syntax |
| RD03 | Compression that obscures meaning |
| RD04 | Obscuring nominalization |
| RD05 | Unnecessary repetition |
| RD06 | Unnatural idiomatic sentence structure |
| RD07 | Unclear attachment or modification |
| RD08 | Word order impeding comprehension |
| RD09 | Formulaic or empty wording that harms comprehension |
| RD10 | Defensive prose in place of an explanation (preserve real limits) |

| Code | Mechanics and Style (MS, 20%) |
| --- | --- |
| MS01 | Punctuation |
| MS02 | Capitalization |
| MS03 | Hyphenation |
| MS04 | Spelling |
| MS05 | Spacing and typographic symbols |
| MS06 | Abbreviations and acronyms |
| MS07 | US/UK or other required language variant consistency |
| MS08 | Written numbers, dates and unit presentation |
| MS09 | Applicable academic/venue language conventions |
| MS10 | Inconsistent mechanics or presentation across text |

| Code | Vocabulary (VO, 15%) |
| --- | --- |
| VO01 | Inaccurate word meaning |
| VO02 | Lexical collocation |
| VO03 | Incorrect disciplinary terminology |
| VO04 | Unnatural lexical selection |
| VO05 | Inappropriate academic register |
| VO06 | Terminology inconsistency |
| VO07 | Misleading synonym substitution |
| VO08 | Unnecessary abstraction that obscures the referent |

Classify by the actual defect, not by the number of possible labels. For example, a subject–verb mismatch is GR01, not also RD06 and VO02. Distinguish GR10 grammatical complementation from VO02 lexical collocation and RD06 wider idiomatic syntax. Apply style rules only if genuinely applicable. Protect the evidential distinctions among association, effect, impact, causation, forecast, estimate and proof. Do not infer stronger claims or alter numerical values, units, sample, assumptions, comparison, scope, sign or uncertainty.

## 5. Severity, disposition and meaning

| Severity | Coefficient | Anchor |
| --- | ---: | --- |
| P0 | 0 | Valid text; optional preference, not a defect |
| P1 | 1 | Confirmed minor language error with intended meaning intact |
| P2 | 3 | Confirmed substantive reading difficulty; requires rereading or correction |
| P3 | 6 | Confirmed serious English expression defect with plausible material misunderstanding |

Only CONFIRMED P1/P2/P3 counts. P0 is OPTIONAL. PENDING, DISMISSED and DUPLICATE carry blank severity; PENDING remains unresolved and prevents a complete score, DISMISSED requires a reason, DUPLICATE requires a confirmed overlapping primary in the same unit. Record adjudicator on all disposed findings. Confirmed findings record meaning PRESERVED (the correction retains the supported claim), REQUIRES_REVIEW (correction might alter claim/evidence), or UNKNOWN. Send the latter two to A07/the applicable scientific reviewer/Chair before editing. Never silently repair a scientific mistake by choosing new language; use the existing approval workflow. A serious error or unresolved meaning review is an independent REVISE signal, regardless of numeric score.

## 6. Deterministic score and reporting

Let N be the included word count of the complete audited scope. The calculator counts runs of Unicode letters, excluding standalone digits and underscores; internal apostrophes and hyphens join words. It is a fixed token convention, not a publisher's word-count rule. Include only audited authored English prose. For each category c, weighted error total E_c = sum of severity coefficients of its confirmed primary errors. Density D_c = 1000 E_c / N. Category score S_c = max(0, 100 - 4 D_c). Total ELQA = (35 S_GR + 30 S_RD + 20 S_MS + 15 S_VO) / 100.

Use exact rational arithmetic; round only the display to two decimals (half up). The CLI computes the score from the ledgers; the model never assigns a total from intuition. Incomplete contextual review, missing candidate dispositions, unresolved candidates, unverified inventory/extraction, no actual model pass or stale digests prevent a complete score. Invalid records are rejected; otherwise incomplete evidence is NE (JSON null). Report known errors and coverage anyway. A complete scoped audit can score its scope, not the whole manuscript.

| Exact score interval | Grade |
| --- | --- |
| [98, 100] | S+ |
| [95, 98) | S |
| [90, 95) | A |
| [85, 90) | B |
| [80, 85) | C |
| [70, 80) | D |
| [0, 70) | E |

Use unrounded scores for thresholds. A full, completed audit with ELQA >= 95, zero P3 findings and no unresolved confirmed-finding meaning status meets the provisional internal target (MEETS_INTERNAL_TARGET). Known P3 or unresolved meaning: REVISE even if the score is high or NE. Otherwise incomplete or scoped: HOLD. A complete full score below 95: REVISE. These are internal English decisions only. Do not promise acceptance or treat the threshold as a formal venue rule. Short excerpts can have volatile densities; report included words and exact scope.

For each report deliver version/digests, scope, included/reviewed words and units, actual rule/model coverage, four category scores or NE, total and grade or NE, raw error counts, weighted errors and density, P3 and open meaning issues, prioritized located corrections, optional style notes, unresolved items and internal target status. Retain score JSON and original ledgers; do not assert false execution. Compare before and after only for the same work, language variant, comparable scope/exclusions, token convention, weights, rule and review methodology. Recount the revised denominator, review all in-scope text anew, and identify repaired, newly introduced and remaining defects. A changed scope/model/method may require reassessment of both versions before comparing numbers.

## 7. Run the tools

From skills/research-kingdom, copy assets/english-quality to a private review folder, create source.txt and fill review.json and sentences.csv as specified. Generate rule candidates to a new path; never overwrite an existing adjudicated ledger:

```sh
python scripts/english_rules.py /private/review /private/review/rule-candidates.csv
```

Merge rule candidates and actual contextual-review findings into errors.csv using the existing header; adjudicate every candidate, update the unit review records and attestation. Run:

```sh
python scripts/english_quality_audit.py /private/review --manuscript /private/manuscript.docx
```

Save the JSON output to a new versioned file if authorized. A validation error exits nonzero, a valid incomplete record returns NE/HOLD (or REVISE for known blockers); do not interpret a successful process exit as a passing language decision.

```sh
python -m unittest discover -s scripts -p test_english_quality_audit.py -v
```

Synthetic tests verify arithmetic and validation logic, not empirical error-detection accuracy or journal score equivalence.

## 8. Targeted revision and submission

For full English submission preparation (JOM), obtain a baseline ELQA and JFS diagnosis, preserving manuscript-only first-reading isolation. After the Chair settles the approved CP, abstract and adopted structural revisions, finish the academic rewrite, then perform precise English repairs in the assigned blocks. Link confirmed error IDs to the existing revision-opinions record, propose the smallest meaning-preserving correction and test the revised joins and shared terms. Do not edit the source, silently change the CP or rework valid wording simply to chase a score. With authorization, deliver a new version and a fresh independent ELQA pass on that exact version before the final editorial simulation. Keep the simulated editorial reader blind to earlier scores, revision plan and old text. Separately reconcile source-to-new claims and actual venue requirements. Show ELQA status next to JFS and existing hard gates, never combine the scores. A known severe defect or unknown meaning must be resolved before an unqualified internal submission-readiness recommendation; an incomplete ELQA for a requested full English preparation remains open. No contact, upload or submission without separate permission.

Example (synthetic): “The results shows that X is associated with Y.” GR01, P1, replace shows with show. The association wording is deliberate and must not become “X causes Y” without causal evidence. “We show that that estimate is stable” is a valid possible repeated-word false positive; dismiss the candidate in context. An isolated grammar fix is not a new research result.
