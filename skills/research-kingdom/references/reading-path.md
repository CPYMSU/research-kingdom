# How a scholar reads a page

Preserve the reader’s unaided answer for [independent comparison](argument-review.md). Locate the first premise the reader had to invent and the conclusion that depends on it.

A reader looking for the argument may pause at a striking opening, follow the first sentences down a page, turn to a table, then read the passage on which the result turns. Use this as an editorial simulation. It makes no claim about every reader's behaviour. The purpose is to write passages worth returning to, especially where a reader first encounters the author's idea.

## Make two readings

1. **Capture the first impression.** Work from the version the reader sees. Read the title and headings, the first two new prose paragraphs on each actual page in full, then the first substantive sentence of every remaining paragraph. Include a third opening paragraph when the argument starts there. Read the whole opening of each section even when it starts halfway down a page. Include the abstract, question, result and contribution openings, figure and table titles, decisive interpretations and closing judgments. On slides, follow the visual order of the title, claim, evidence and takeaway. Record the audience's reading before opening speaker notes. Check each language on its own.
2. **Say what you understood in your own words.** For each page with new prose, keep one passage that drove the impression and the specific inference it invited. Follow the sequence of paragraph leads across the page break. Where did the actor, comparison, question or claim change? Which premise did you supply yourself? If a paragraph made you want to read on, name the intellectual reason. Preserve the original impression before seeing the expected argument, previous reviews or the author's explanation. An editor who already knows the work records that familiarity. Use fresh readers for the [separate comprehension checks](delivery-review.md).
3. **Read every unit in context.** Check the full paragraph, its neighbours, the referenced equation, table, passage or example and the section's purpose. At a turn from observation to explanation, look for the step that licenses it. At a turn from a case to a general claim, locate the features that travel beyond the case. At a conclusion, ask which judgment the reader can now make. Track which opening led a reader to expect something different. Identify a real mismatch through the exact passage and its effect. Follow [paragraph review](paragraph-review.md) and keep Q-T2 for material ambiguity that survives context.
4. **Return to the page.** During authorized writing, choose which sentence deserves the reader's attention, repair the smallest passage that will earn it and reread the sequence after typesetting. Preserve any binding original formulation. When it needs a bridge, place the bridge in adjacent authorized prose. Register a material unresolved gap in the private [delivery review](delivery-review.md). In a read-only task give the location, reader effect and repair direction. Preserve the manuscript.

For the opening-only test, keep the aim, abstracts, contributions, answers, other reviewers' feedback and expected scope away from the reader. Conduct that test independently of the page reading. Run each institute's required first reading on its assigned locked source. Share no reading notes with another independent reader before their response is retained.

## Write the passages scholars notice

**Begin with a relationship the discipline can explain.** In economics, the first lines of a substantive unit should make the reader see a choice, constraint, incentive, trade-off, incidence, comparison or adjustment at work. Name the economic concept when it clarifies the relationship. Make clear whose alternatives differ and what follows. Then show what this study distinguishes, derives or observes and why that changes the interpretation. Let the reader see what the familiar concept alone leaves unanswered.

**Give an opening a precise job.** For the first lines of a whole work compare [how laureates begin](openings.md). A short sentence can set up a puzzle. The next can make the competing interpretations explicit. A chapter can open with the decision left unresolved at the end of the preceding chapter. A paragraph that introduces a decisive result should put the economically interesting difference where the reader can find it. A strong last sentence tells the reader what becomes intelligible. Recover a subject buried behind “this”, a finding hidden after procedure, or a condition separated from the claim it governs. Keep a useful example and supply the missing reason it matters.

**Make a selective second attempt.** For a weak high-attention passage in an authorized revision, privately try a second entrance grounded in the same evidence, for instance through the decision at stake or a surprising difference between two cases. Compare both with the original. Prefer the one from which a colleague could most accurately explain the question, the author's contribution and the decisive condition. Check the following sentence for repetition and the neighbouring paragraph for a broken link. Keep the original when it already serves the reader. The Chair reviews the strongest and the most misleading entrances across the work.

**Respect the work each paragraph does.** A definition must distinguish the objects at issue. A proof may start with a needed assumption. A transition may carry an unresolved question. A contrary observation may deserve the most prominent sentence. Preserve a short, specific evidentiary boundary when it changes the inference. A mathematical paper may hinge on a counterexample, an engineering paper on a design limit and a historical argument on conflicting sources. Do not force an economics term, novelty announcement, dramatic question or self-contained recap into every paragraph. Repetition, technical vocabulary, brevity and confident tone earn no credit by themselves.

### A worked economics example

In a fictional study, a tenant pays for a planting now. The landowner receives the plot back at lease expiry. Trees bear fruit after a delay, whereas an annual crop can pay before expiry. The model holds productivity fixed and assumes that an outgoing tenant receives no payment for the trees.

A first draft opens with “Some tenants plant trees. We analyse lease lengths.” A reader can identify the topic. They still have to invent the reason why the lease matters, and they could easily expect a study of differences in soil quality.

**Page opening.** “An orchard can pay for itself over its lifetime and still be a poor investment for the tenant who plants it. If the lease ends before the first harvest and the owner owes nothing for the trees, the tenant pays the planting cost and the owner receives the fruit.”

**The study's work.** “We compare crops on the same land that differ in how soon they yield a harvest. Holding productivity fixed, the model shows when a shorter lease changes the tenant's choice of crop even though it leaves the lifetime return to the orchard unchanged.”

**Opening of the next paragraph.** “Payment for trees left on the plot changes that calculation.” The following model passage can specify the payment needed. If the actual study only observes the dates of planting and expiry, identify that observation and keep the proposed compensation mechanism conditional.

Here the economic issue is who can capture the return on an investment. The study earns attention by holding the productivity of land fixed while changing who receives the harvest. A table of lease lengths alone would leave that question open. This fictional mechanism is an example of judgment, never reusable evidence or compulsory wording.

## Preserve real page boundaries

Use a reconciled UTF-8 reading-order inventory, one nonblank paragraph or other unit per line. For a Word document or slide deck, retain the editable artifact and its corresponding fixed rendering. For a PDF use its actual pages, counting all covers and front matter. Note printed numbers separately. A scrolling draft can receive a section and paragraph check. Only claim page coverage after inspecting a fixed copy.

```sh
python scripts/reading_path.py map final.txt proof.pdf layout.json
# When the matching editable Word file is available, use this map instead.
python scripts/reading_path.py map final.txt proof.pdf word.json --docx final.docx
# Or supply the native page count and fill all page locations manually.
python scripts/reading_path.py map final.txt proof.pdf native.json --pages 12
# Reconcile the layout before preparing the reduced reading.
python scripts/reading_path.py skim final.txt proof.pdf layout.json skim.json
python scripts/reading_path.py record skim.json impressions.json
```

Use the chosen map filename throughout. Automatic PDF suggestions use optional PyMuPDF and local text matching. The manual route uses the standard library. Neither route calls an external service. Verify the map visually, especially columns, fields, hyphenation, formulae, drawings, OCR, duplicated running heads and tables split across pages. The first matching character string can land on a different page from the displayed paragraph. Correct all omissions and false matches. Supply `map_basis`, the actual `page` and `end` (inclusive) for every unit, and `depth` of at least two. A one-paragraph page naturally supplies only one opening.

**Check the words after the label.** An inline topic heading, proof label or named proposition can end in a full stop before the first claim. The optional Word check reads direct bold formatting in the main document and retains a unique matching prefix together with the following sentence. It records the Word file hash. Inspect `word_hint` values of `bold_prefix`, `duplicate` and `unmatched` in the displayed copy. Check unstyled labels, inherited formatting, hyperlinks, field codes, equations and other cases where the program may miss a boundary. Keep genuine opening emphasis intact. A list marked “Keywords” is provisionally a visible `note`. Restore prose if the paragraph makes an argument.

For a short lead-in consisting solely of words that introduce a displayed equation, `formula_intro` keeps it visible without consuming a prose slot. Read the lead-in, display and ensuing interpretation as a unit. Keep paragraphs that define, derive or interpret a result in the prose check, including sentences split by a display. Record a longer literal lead when the printed sentence continues into the next line of argument.

- Assign `prose` or `transition` to every new argument paragraph. Keep numbered findings and substantive bullets in the reading. `heading`, `caption` and `note` stay visible but do not consume the opening slots. Identify `metadata`, `table` cells, `reference`, `display` mathematics and `alt` text separately. Speaker notes belong to their own inventory or a separate check as non-visible material. Check technical and visual content on the actual page. No new paragraph is invented for a table-only page.
- Check each suggested `lead` against the first substantive sentence. Retain labels as part of the literal prefix. For an unusual abbreviation, interrupted sentence or inline heading, correct the prefix and add `boundary_note`. A `continuation` points back to the original paragraph and supplies it for context. Read the actual continuation on the proof. It does not count as a new paragraph or use up an opening slot.
- Set `attend` to true on prose that should be read in full even midway down a page. Use this for section entrances, decisive interpretations, pivotal comparisons and conclusions. These appear as `focus` and keep their own first sentences in the close-reading inventory.
- Give the skim reader the reduced copy, a blank record and only the relevant visual context. Complete `reader`, `context` (`fresh` or `familiar`), and per-page `line`, verbatim `quote` from a page opening and `first_impression`. Retain that record before the close reading. Then assign a function to each lead in the close reading and reconcile any change of interpretation. A first impression that becomes clear in context may need no edit. The record documents the judgment, without introducing an independent sentence score.
- If text or layout changes, regenerate the affected maps and reading copies, inspect new page starts and joins, and bind the reviewed rendering. Never infer where a page starts from a fixed word count.
