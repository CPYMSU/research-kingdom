# The Taste desk: is this worth reading?

An editor reads the first pages before anybody reviews the work. The task is simple and decides everything. **Is there an idea, and does it hold together?** The Institute of Scholarly Taste may reject a work at this desk. Its Taste score is then **0**, no review follows, and the work receives no other score and no grade.

The desk judges the idea. It never judges the topic, the author, the language, the size of the data or the strength of a test. Those belong to the review.

## The reading

Read the title, the abstract, the introduction and the conclusion. Leave tables and robustness checks alone.

1. **Write the idea without its names.** One sentence without a country, firm, product, year or number, as [taste comes first](taste-first.md#say-the-idea-without-its-names) shows.
2. **Write the chain in the author's own steps.** What would one expect? What changes? Who decides differently, or which part responds? What does this do to the others and to the whole? What follows? Quote the passage for every step. A missing step stays empty.
3. **Lay it beside the best.** `python scripts/taste_desk.py ideas` prints the [core ideas](core-ideas.json) of about fifty works on economics and complex systems, each with what people expected before. Choose the three nearest. Say what the work shares with each and what it lacks.
4. **Decide.** `SEND` or `REJECT`.

## The two grounds

| Ground | It holds when | It does not hold when |
| --- | --- | --- |
| `PHENOMENON` | the widest claim, freed of its names, only says that something exists, rises, differs or is linked with something else, and no step says why anybody or anything responds | the work measures a regularity that would overturn what people expect, settles by measurement what people dispute, or derives or tests a mechanism anywhere in it |
| `BROKEN` | two steps that the work itself takes do not fit. The conclusion answers another question than the introduction, a step does not follow from the one before, or two claims exclude each other | the step is only weakly supported. That is a matter for Scientific Assessment. |

**A mentioned mechanism does not count.** A stock sentence in the background, a theory that is only named and a new label for the answers explain nothing. The mechanism has to explain the main finding, and the work has to derive it, test it or draw a consequence from it. An unexplained difference between two groups is still a phenomenon.

**Methods, proofs and measurements have no actor.** For a method, ask which mistake people made before and why the new way avoids it. For a proof, ask what it shows to be possible or impossible. For a measurement, ask which dispute it settles.

**Distance from the list never rejects a work by itself.** A new idea looks like nothing on it. The three neighbours show what a finished idea contains, so that the missing part can be named.

## Hit the exact place

A rejection without a location is no rejection. Each fault needs

- the **quotation**, word for word. For `BROKEN` quote both passages that do not fit;
- the **missing or false step**, written as one sentence that begins "It does not follow that" or "The work never says why";
- **where you looked for it.** Search the whole manuscript for the missing step before you reject. If it stands in Section 5, the idea was buried and the work goes on with this note;
- **what would open the door.** Name the question, the comparison or the derivation that would turn it into an idea. Never propose a closing sentence.

Name one fault, the one on which everything depends. A second one is welcome only if it stands by itself.

## Two editors for a rejection

One editor can send a work on. **A rejection takes a second editor** who reads alone, if possible on another AI model, and comes to the same ground. When the two disagree, the work goes to the review. In doubt it goes on as well, because a wrong rejection costs an idea, and a wrong `SEND` costs one review.

The editors do not know the author, earlier scores or what the user hopes for. The user's own works get the same treatment.

## Examples

The sentences about ferries are invented and only show how to decide.

| The work says | Without its names | Decision |
| --- | --- | --- |
| "Of four ferry companies, the two with more spare boats opened a new pier." | Some parts with spare capacity expanded. | `REJECT`, `PHENOMENON`. The work never says why spare capacity would make anybody build. |
| "Passengers rose by 40% after the bridge closed. Ferry companies should therefore receive a subsidy for new piers." | Demand rose, so investment needs support. | `REJECT`, `BROKEN`. It does not follow that a company with more passengers needs help to invest. |
| "The second ferry filled up until the queue was as long as before, because people who had stayed at home now travelled." | New capacity can draw in new use until the old congestion is back. | `SEND`. There is a choice, a surprise and a condition to test. Duranton and Turner (2011) show it for roads. |

## Trial

On 31 December 2026 two AI models read twelve published abstracts without title or author. Five came from leading economics journals, and seven described a market, a group of firms or a trade pattern. Both sent on all five and rejected the same six of the seven. The seventh passed because credit limits explained its idle capacity. The rule on mentioned mechanisms and the one on methods were added after this trial. Whole manuscripts that deserve a rejection have not been tried yet.

## Record

```sh
python scripts/taste_desk.py card --source paper.docx --out desk.json
python scripts/taste_desk.py check desk.json
```

`card` writes the empty record and locks the manuscript. Every editor fills one entry in `editors`.

| Field | Content |
| --- | --- |
| `run`, `model` | the actual run and the AI model |
| `idea` | the idea without its names |
| `chain` | the steps `expected`, `change`, `response`, `whole` and `follows`, each a quotation or empty |
| `nearest` | three entries with the `id` from the list, `shares` and `lacks` |
| `decision` | `SEND` or `REJECT` |
| `faults` | for a rejection: `ground`, `quotes`, `step`, `searched` and `opens` |

`check` finds every quotation in the manuscript and applies the rules above. It exits 0 for `SEND`, 1 for `REJECT` and 2 for a faulty record. `institute_review.py plan --desk desk.json` starts a review only after `SEND`. The program cannot tell whether an idea is good. That stays with the editors.

A rejected author may return with a new version, which gets a new desk reading. The reply says in plain words where the idea stopped and what would carry it on.
