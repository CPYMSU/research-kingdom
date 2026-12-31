# The Taste desk: is this worth reading?

An editor reads the first pages before anybody reviews the work. The task is simple and decides everything. **Is there an idea, does it hold together, and does it reach the place where the problem began?** The Institute of Scholarly Taste may reject a work at this desk. Its Taste score is then **0**, no review follows, and the work receives no other score and no grade.

The desk judges the idea. It never judges the topic, the author, the language, the size of the data or the strength of a test. Those belong to the review.

## The reading

Read the title, the abstract, the introduction and the conclusion. Leave tables and robustness checks alone. Go into the body only to look for something that seems to be missing.

1. **Write the idea without its names.** One sentence without a country, firm, product, year or number, as [taste comes first](taste-first.md#say-the-idea-without-its-names) shows.
2. **Read with the [five questions](research-levels.md#five-questions-to-read-with),** from why the world is as it is to the futures that are being closed today.
3. **Answer the eight questions** below. A yes needs the passage, word for word. A no says in one sentence what is missing.
4. **Lay the idea beside the best.** `python scripts/taste_desk.py ideas` prints the [core ideas](core-ideas.json) of more than fifty works on economics and complex systems, each with what people expected before. Choose the three nearest. Say what the work shares with each and what it lacks. The list shows ideas and passes no judgment on the works. Some of the older ones brought less evidence than this desk asks for.
5. **Find the [levels](research-levels.md).** Which of the twelve does the work contain? Does each grow out of the one before? Where does the chain end, and for which reason?
6. **Decide** `SEND` or `REJECT` from the [end of the chain](research-levels.md#4-the-decision), the four links and the four grounds.

## The eight questions

A complex system runs on facts and judgments that [drive each other](system-thinking.md#every-link-joins-a-fact-and-a-judgment). The questions follow this circle once around. [Phenomena and judgment](phenomena-and-judgment.md) shows how a study answers them.

| | Question | Link |
| --- | --- | --- |
| **01** | Has the author found an objective phenomenon in the real world that is worth explaining? | Fact |
| **02** | Does the author trace the historical and actual causes that brought it about? | Fact |
| **03** | Does the author identify the people or bodies whose decisions shape the system? | Judgment |
| **04** | Does the author study what they knew, what they had experienced and what they could not see at the time? | Judgment |
| **05** | Does the author explain why they judged and chose as they did? | Judgment |
| **06** | Does the author prove how these choices together change the objective system? | System |
| **07** | Does the author study how the outcome acts back on later judgments? | System |
| **08** | Do real data and experience support this mechanism, and does it reveal a rule of general meaning? | Evidence |

**Each of the four links needs at least one yes.** A link without any is where the circle is cut, and the work is rejected. **A complete work answers all eight with yes.** A work that passes with open questions goes to the review together with the list of them, because they are what its author should do next.

### Never answer for the author

**What the author did not study earns nothing, even when every reviewer can easily imagine it.** This is the most important rule of the desk, and it holds for every score that follows.

- **Answer from the page.** Cover everything but the quoted passage and give it to somebody who does not know the subject. If they cannot answer the question from it, the answer is no.
- **"It is obvious", "it is implied" and "the author surely knows" are a no.** So is a chain that only holds together after the reviewer has added a step.
- **A mention is no study.** A name, a keyword or a clause in the introduction does not count as identifying, tracing or explaining.
- **A proposal stays the reviewer's.** What the reviewer would add stands under `missing` or `opens`. It never turns a no into a yes, and it earns credit only in a later version in which the author has carried it out.

How to decide in doubt:

- **01** asks for something that was observed. "If a pier tilted" is a supposition, and a value that only a model produced is no observation.
- **03 to 05** ask for somebody who really judged so. A practice, a standard, a record, a statement or behaviour in the data shows it. A mistaken user whom the author invents in order to correct them does not count.
- **04** is also answered when the work shows that everybody judged correctly and each answered for their own part only. Then the distance lies in [interests and not in information](phenomena-and-judgment.md#two-worlds-and-the-distance-between-them).
- **05** follows the same rule as level VI. The reason has to belong to a choice that somebody really made. Records show it, and so does behaviour in the data whose pattern tells this reason from another one. A motive that only the model supplies is a no.
- **06** is a no when only loads, parts or factors change each other.
- **08** concerns the mechanism that the work puts first. Evidence for a side result is a no, and so is a main mechanism that shows up only in the model. When the mechanism has several parts, name the one without which the conclusion falls, and answer for that part. The rule of general meaning has to follow from the same evidence. A simulation checked against another simulation is no experience. A documented case is.
- **For a method,** the phenomenon is the error that people really make, and the judgment is why it seemed right to them.

## The four grounds

| Ground | It holds when | It does not hold when |
| --- | --- | --- |
| `PHENOMENON` | the widest claim, freed of its names, only says that something exists, rises, differs or is linked with something else, and no step says why anybody or anything responds | the work measures a regularity that would overturn what people expect, settles by measurement what people dispute, or derives or tests a mechanism anywhere in it |
| `BROKEN` | two steps that the work itself takes do not fit. The conclusion answers another question than the introduction, a step does not follow from the one before, or two claims exclude each other | the step is only weakly supported. That is a matter for Scientific Assessment. |
| `ORIGIN` | the link of fact, judgment or system has no yes. The work follows how parts, loads or factors produced a result and never asks who chose, checked or trusted them, or no real event stands behind its derivation. The chain of levels then ends before V. | every link has at least one yes and the chain reaches level V, even if the rest is thin |
| `EVIDENCE` | question 08 is a no. The mechanism that the work puts first appears only in its model, or its evidence concerns something else. | something observed supports this mechanism, however weakly. The strength is a matter for Scientific Assessment. |

**`ORIGIN` is the difference between a broken part and an accident.** Whoever explains only what broke cannot say why it will break again. A sentence in the introduction about human error does not answer it, and neither does a recommendation at the end. The answer has to be a step of the argument.

**Works in which no person has a part** are outside this ground, for example on a star or on the properties of numbers. Say so in `outside` with the reason. Whatever people design, build, run, treat, regulate or trade is never outside.

**A mentioned mechanism does not count.** A stock sentence in the background, a theory that is only named and a new label for the answers explain nothing. The mechanism has to explain the main finding, and the work has to derive it, test it or draw a consequence from it. An unexplained difference between two groups is still a phenomenon.

**In methods and measurements the judgment is that of the researchers.** For a method, ask which mistake people made before, why it seemed right and why the new way avoids it. For a measurement, ask which belief it corrects.

**Distance from the list never rejects a work by itself.** A new idea looks like nothing on it. The three neighbours show what a finished idea contains, so that the missing part can be named.

## Hit the exact place

A rejection without a location is no rejection. Each fault needs

- the **quotation**, word for word. For `BROKEN` quote both passages that do not fit. For `ORIGIN` quote the passage in which the explanation stops, and for `EVIDENCE` the passage that puts the mechanism first;
- the **missing or false step**, written as one sentence that begins "It does not follow that" or "The work never says why";
- **where you looked for it.** Search the whole manuscript for the missing step before you reject. **An abstract alone is never enough for a rejection,** because it often leaves out who decided and why. If it stands in Section 5, the idea was buried and the work goes on with this note;
- **what would open the door.** Name the question, the comparison or the derivation that would turn it into an idea. Never propose a closing sentence.

Name one fault, the one on which everything depends. A second one is welcome only if it stands by itself.

## Every reading ends in a complete report

**The author always receives the whole report, whether the work goes on or is rejected.** A verdict alone teaches nothing. The report shows what stands, where the thinking stopped, and how it can go deeper. `check` writes it from the record and refuses a record that leaves a part empty.

| Part | What the author learns |
| --- | --- |
| Decision, levels and end of the chain | how far the work goes and why it stops there |
| The idea, and what stands | what is worth keeping, with its passage |
| Where exactly the argument stops | after a fault, the passage, the missing step and what would open the door |
| **The next step** | one question, what would answer it, what one will see if the explanation is right, **what one will see if it is wrong and what that teaches**, and what people would then understand |
| **Advice** | one to five changes to this version, the most important first, from each editor alone ([rules](independent-opinions.md#the-advice)) |
| The road from there | one question of its own for every level that is still missing |
| The five questions, the twelve levels, the eight questions | the reading in full, each answer with its passage or with what is missing |
| The nearest great ideas | what they have that this work still lacks |
| The second editor | every point on which the two read differently |

**The next step and the advice are two things.** The next step says where the thinking goes from here and may take a new study. The advice says what to change in this version. Do not write the next step a second time under the advice. Each editor gives both alone and without the advice of the other.

How to write the parts that lead on:

- **Ask about this work.** "What about irreversibility?" helps nobody. "On which day could the first buyer no longer have come back, and who still planned with the return?" sends the author to a record.
- **Choose the next step by its use and not by its height.** Fill the gap on which the rest depends first. Often this is a missing level below the end of the chain.
- **Leave the answer open.** The step must be able to refute the author's explanation. When the other outcome would teach nothing, choose another question.
- **Ask for what can be found.** Name the record, the comparison, the case or the derivation. "More data" is no step.
- **Never send the author to collect more cases of the same kind.** The next step goes deeper, from the fact to the judgment, from the choice to the whole, from the change to its limit.
- **The levels are the editor's words.** The author answers the questions in the paper and leaves the names of the levels out.

## Two editors for a rejection

One editor can send a work on. **A rejection takes a second editor** who reads alone, if possible on another AI model, and comes to the same ground. When the two disagree, the work goes to the review. An editor who remains in doubt after the whole reading sends it on as well, because a wrong rejection costs an idea, and a wrong `SEND` costs one review.

The editors do not know the author, earlier scores or what the user hopes for. The user's own works get the same treatment.

## Examples

The sentences about ferries are invented and only show how to decide.

| The work says | Without its names | Decision |
| --- | --- | --- |
| "Of four ferry companies, the two with more spare boats opened a new pier." | Some parts with spare capacity expanded. | `REJECT`, `PHENOMENON`. The work never says why spare capacity would make anybody build. |
| "Passengers rose by 40% after the bridge closed. Ferry companies should therefore receive a subsidy for new piers." | Demand rose, so investment needs support. | `REJECT`, `BROKEN`. It does not follow that a company with more passengers needs help to invest. |
| "The pier gave way because the bolts had rusted, and we derive the load at which they fail." | A part fails under a certain load. | `REJECT`, `ORIGIN`. The work never says why the inspectors had passed the pier, and why nobody replaced the bolts. |
| "The second ferry filled up until the queue was as long as before, because people who had stayed at home now travelled." | New capacity can draw in new use until the old congestion is back. | `SEND`. There is a choice, a surprise and a condition to test. Duranton and Turner (2011) show it for roads. |

## Trial

On 31 December 2026 two AI models answered the eight questions for fourteen published abstracts without title or author. They took the same decision on all fourteen.

- **Sent on:** two studies in economics, on housing supply and on the slave trade and mistrust, and three on judgment in organisations, on near-misses, on learning cardiac surgery and on learning from failed launches.
- **Rejected on the abstract:** five engineering studies that explain loads, wear or loosening and name nobody who judged. So were a model of synchrony in power grids, two works of theory and method, and a celebrated study of the lasting harm of a colonial labour system.

**The last group is why an abstract is never enough for a rejection.** A short text often leaves out who decided and why, and the editors rightly refused to fill the gap from their own knowledge. The rule was added after this trial. The trial shows that two readers agree. It does not show how the desk treats whole manuscripts of each kind.

The twelve levels were tried the same day on two whole manuscripts. The two editors named the same end of the chain and the same reason for both. They also found places in which the rules contradicted each other or could be abused, and these rules were rewritten afterwards. The rewritten rules were then tried on one of the two manuscripts. Both editors again named the same end of the chain and the same reason, this time at an earlier level, because the rules for judgment and choice had become stricter. Each wrote a complete report with advice of its own. Both asked first what the people had expected when they decided. The rules for the questions 05 and 08 were made clearer after this reading.

## Record

```sh
python scripts/taste_desk.py card --source paper.docx --out desk.json --language en
python scripts/taste_desk.py check desk.json
```

`card` writes the empty record and locks the manuscript. `--language` sets the language of the report, `en` or `zh-Hant`, and the editors write in it. Quotations stay in the language of the manuscript. Every editor fills one entry in `editors`.

| Field | Content |
| --- | --- |
| `run`, `model` | the actual run and the AI model |
| `idea` | the idea without its names |
| `questions` | `01` to `08`, each with `answer` (`yes` or `no`), `quote` for a yes and `missing` for a no |
| `levels` | `I` to `XII`, each with `answer`, `quote` for a yes, and for a no `missing` and `ask`, a question about this work. From II on a yes also has `from`, one sentence on how this level grows out of the last one. Leave `from` empty when it merely stands beside it |
| `stop` | `level` at which the chain ends, empty when even I is missing, `reason` (`QUESTION`, `EVIDENCE`, `REASONING`, `SUBJECT` or `COMPLETE`), `why` in one sentence, and `quote`, the passage in which it stops |
| `strength` | `what` stands and should be kept, and its `quote` |
| `five` | the five reading questions in order, each with `answer` and `quote` (both empty when the work leaves it open) and `ask`, the question that this work should ask next |
| `next` | the next step: `level`, `question`, `evidence`, `right`, `wrong` and `changes`. Write `{}` when all twelve levels are reached |
| `advice` | one to five entries with `kind`, `where`, `quote`, `problem`, `why`, `do` and `done`, as [independent opinions](independent-opinions.md#the-advice) explain |
| `outside` | empty, or the reason why no person has a part in the subject |
| `nearest` | three entries with the `id` from the list, `shares` and `lacks` |
| `decision` | `SEND` or `REJECT` |
| `faults` | for a rejection: `ground`, `quotes`, `step`, `searched` and `opens` |

`check` finds every quotation in the manuscript, applies the rules above and writes the report beside the record as `desk.report.md`. It exits 0 for `SEND`, 1 for `REJECT` and 2 for a faulty record. `institute_review.py plan --desk desk.json` starts a review only after `SEND`. The program cannot tell whether an idea is good. That stays with the editors.

A rejected author may return with a new version, which gets a new desk reading. The report is the reply. Hand it over whole.
