# The expression base of a field

A scholar reads a passage and sees at once whether its writer thinks in the concepts of the field. An expression base makes this knowledge open. It holds the concepts of a field, what a text has to show before it may use them, and sentences of published works in which they do their work. Writers use it before they draft, and reviewers use the same record afterwards.

[ERES](economic-expression.md) asks whether an economics text performs twenty functions. The base shows how such a function is performed and which concept carries it. It works for any field, and a field that has none builds one.

## Two faults, one test

| Fault | What a reader sees | What the base does |
| --- | --- | --- |
| The concept has no name | Three sentences tell of a shopkeeper who keeps prices low because a rival might open next door. | It recognises the threat of entry, and asks whether the text shows that the rival could enter at that price. |
| The name has no concept | "Market power was endogenously reinforced." | It asks for the price above marginal cost. If the text shows nothing of the kind, the term goes. |

**A term is earned.** It enters a text when the condition under `earns` stands in the text, in an assumption, a comparison or a measurement. Then it replaces the description, because it states the relation exactly and ties it to everything the field has proved about it. An example may follow the concept and never replaces it. A simple word that says the same with equal precision stays.

**The condition follows the claim.** To pose a question, derive a prediction or describe a part of a model, a text may use a term as soon as it states the relation and its assumptions. To report that the thing happened, it has to meet the whole of `earns`. So a model may contain hysteresis, and a finding of hysteresis needs a cause that has gone and trade that has not returned.

The number of terms says nothing about quality. Nobody gains or loses a point because a word occurs.

## Find the base

```sh
python scripts/expression_base.py list
python scripts/expression_base.py show economics --only "trade diversion"
python scripts/expression_base.py show economics --only mechanism
```

| Base | Fits |
| --- | --- |
| [Economics](expression-bases/economics.json) | Theory, trade, industrial organization, exchange rates and empirical work |

A base fits when `covers` names the field of the work. For another field [build one](#build-a-base-for-another-field). Until it stands, report the wording as not compared with a base.

## Write with it

Decide first for whom the work is written. An article, a dissertation, a scholarly book and a book for the public differ in their readers and in their use of concepts. [How a work begins](openings.md) compares them and shows how laureates open their works.

1. **Fix the relation first.** For each paragraph write one private line: *who decides or what changes → under which constraint → through which margin → with which result, compared with what*. If a part is missing, the research or the reasoning is missing, and no wording repairs it.
2. **Choose the function.** Say what the paragraph does for the argument: question, setting, concept, mechanism, design, result, magnitude, rival, limit, implication. Read the moves of this function in the base and compare their weak and strong versions.
3. **Look for the concept.** `show --only` gives its meaning, its condition and its neighbour. Check the condition against your text before you use the word.
4. **Write the relation, then the evidence.** The first sentence states the relation with its concept. Numbers follow where they decide something. Define a term once at its first use in plain words, and keep the same word afterwards.
5. **Let the concept test the sentence.** Once a relation has its name, everything that the field knows about it applies. An owner "who bought the plant cheaply and can therefore afford to run it" sounds reasonable. Call the price a sunk cost, and the sentence falls, because only future revenue and avoidable cost decide whether to run. Correct the reasoning, and never dress it.
6. **Choose the verb by the evidence.** The scale of strength says which verbs a decomposition, an association, an estimate or a model permits.
7. **Say it again in your own words.** The moves show a step of reasoning. Never copy a sentence or its frame. If several paragraphs begin to sound alike, go back to step 1.

## Denser and still light

Knowledge density is what a reader can infer from a passage that they could not infer before it, for the time it takes to read. Terms raise it only when they carry a relation and take the place of a description. Otherwise the text turns heavy, and it gains authority without content.

1. **Exchange, never add.** A term replaces the sentences that described it. A rewrite that is longer than the original says in `adds` which inference the reader gains. Without such an inference it becomes shorter.
2. **Plan the concepts of the whole work.** Before the first rewrite list in `concepts` each term, the step of the main argument that fails without it, and the place where it is introduced. A term that no step needs stays out, however learned it sounds. In a thesis every later chapter uses these same terms and carries their result further. It neither introduces them again nor varies the word.
3. **One load in each sentence.** A sentence states one relation. Where three terms meet in one sentence, at least one of them usually does no work.
4. **Keep the light passages.** An example that decides between two explanations, a plain sentence after a hard step and the author's own turn of phrase are KEEP. A reader needs them to follow.
5. **Work in rounds.** In a long work revise one section first. Give a reader who knows neither version both texts in random order and ask what each lets them infer, what they would cut and which one sounds inflated. Continue when the new version allows more inferences, claims no more and is not the inflated one. Repeat this with a sample of each chapter.
6. **Read the whole again.** Passages that are good one by one can become a pattern together. Run

```sh
python scripts/expression_base.py compare OLD.docx NEW.docx --base economics
```

It lists crowded sentences, openings and phrases that the revision repeats, terms that suddenly spread, and lost or new numbers. Then read all changed chapters in one go.

**What a trial showed.** Seven passages of a dissertation were revised twice, once with the plain request for professional economics and more density, and once by this page. Two readers who knew neither origin nor purpose compared both with the original, which makes fourteen judgments.

| Judgment | Original | Plain request | This page |
| --- | --- | --- | --- |
| Lets a reader infer most | 0 | 2 | 12 |
| Reads most like an economist | 0 | 3 | 11 |
| Named as inflated | 5 | 11 | 2 |
| Named as claiming too much or wrong | 5 | 7 | 2 |

The trial is small, and all its readers were models. It shows why the plain request is not enough.

## Review with it

First finish the unaided reading. Then

```sh
python scripts/expression_base.py scan PAPER.docx --base economics --ledger WORK/expression.json
python scripts/expression_base.py ledger PAPER.docx --base economics --ledger WORK/expression.json
```

`scan` lists the paragraphs in which a concept may be described without its name, and where each term stands. It is a reading list. Read these passages and also the paragraphs that it does not list, because a passage without any concept at all leaves no trace. Work through the abstract, the introduction, the first paragraph of every section and the conclusion in full.

Each entry of the ledger names the paragraph, quotes the passage, which can be a single sentence of a paragraph that otherwise stays, states the relation and its function, and gives one verdict.

| Verdict | When | What the author receives |
| --- | --- | --- |
| KEEP | It already says what it has to say as a scholar would. | The reason, so that nobody polishes it away |
| NAME | It describes a concept whose condition the text meets. | The term, the passage that earns it in `earned_by`, and a rewrite |
| EARN | It uses a term whose condition is met nowhere. | What is missing, and a rewrite that needs no more than the text shows |
| ANALYSE | A story, an image or a list stands in place of the relation. | A rewrite that states who decides, what binds and what changes |
| PLAIN | A technical word does no work. | The ordinary wording |

NAME also needs the term in `concepts`. `relation` belongs to the text. If the reviewer has to invent it, the verdict is EARN or the finding goes to the science report. A term that the base lacks enters through `new_term` with its meaning, its condition, its neighbour and a source. `ledger` looks up every quotation and names every number that a rewrite loses or adds.

**One finding, one owner.** In economics a finding of this ledger can be the evidence for an EW item and keeps its ID there. A wrong word belongs to ELQA, a missing concept to this ledger, and a claim without evidence to Science. The verdicts carry no points of their own.

**The author decides.** The ledger goes back as advice. In an authorized revision the writer changes the accepted entries, compares each new passage with the old one for lost conditions, and a reader who did not write it confirms that it claims no more than before.

## Build a base for another field

```sh
python scripts/expression_base.py brief --field "Lake ecology" --object "how lakes and their communities change" --kind "field study" --out WORK/base
```

1. The command writes `builder-1.md`, `builder-2.md`, `challenger.md`, an empty `base.json` and a folder for the texts. They name the field and never the work under review.
2. Two builders work alone in fresh contexts, if possible on different models. One starts from the works that gave the field its concepts, the other from recent articles in its leading journals. Each opens its sources, saves the text it has read and copies its examples from there. Keep these texts private, and publish only the short quotations.
3. `merge builder-1.json builder-2.json --into base.json` joins the lists. Where both describe the same term, the second wording stands under `also`. Decide between them at the sources and delete `also`.
4. A third agent receives `challenger.md` and the joint list and attacks every condition. Check each correction before accepting it. A demand that good papers of the field fail is too high, and one that any text meets is too low.
5. Enter the runs under `built`, give an `id` such as `lake-ecology-1`, fill in `covers` and run `check base.json --texts sources`. It looks up every quotation. READY means complete. Whether a condition is right remains the judgment of the builders, the challenger and the author.
6. **Try it before relying on it.** Take three passages of a work that the author knows well. One writer revises them with the base and one without it. A reader who sees neither name nor origin compares meaning, precision and claims. A base that changes nothing or makes a passage claim more than before goes back to step 4.

Tell the user beforehand that this takes three agents and a short trial. One session can do all parts one after another, and then the base stays a draft. Authors can add the papers of their target journal as sources and their own approved terms, and keep that base beside their work. `--base` accepts the path of any file.

### What the record holds

| Part | At least | Content |
| --- | --- | --- |
| `sources` | 6 | `id`, `work`, `link` |
| `terms` | 12 | `term`, other `names` such as a translation, `says`, `earns`, `confused`, `cues`, `example` |
| `moves` | 8, six functions | `id`, `function`, `does`, `weak`, `strong`, `example` |
| `strength` | 3 | `evidence`, `permits`, `forbids` |
| `avoid` | 4 | `habit`, `why`, `instead` |

`example` holds `source`, `where` and an exact `quote` of at most 45 words. A work in another language uses a base with cues in that language.
