# The Taste desk: is this worth reading?

[Research opportunity report](question-discovery.md) · Seal eight independent idea approaches before selecting candidates for the six blind tests. Both SEND and REJECT trigger a separate research opportunity report. A rejection still ends the scoring path. Never pass discovery material to subsequent reviewers.

Economics · [ERES/1](economic-expression.md). For new economics cards add --economics. Fill the six answers per editor after independent reading. Tags guide repairs and cannot add grounds for rejection.

An editor reads the first pages before anybody reviews the work. The task is simple and decides everything. **Is there an idea, does it hold together, and does it reach the place where the problem began?** The Institute of Scholarly Taste may reject a work at this desk. Its Taste score is then **0**, no review follows, and the work receives no other score and no grade.

The desk judges the idea. It never judges the topic, the author, the language, the size of the data or the strength of a test. Those belong to the review.

## The reading

**Read twice.** First read the title, the abstract, the introduction and the conclusion for the claim, the questions and the levels, and go into the body to look for what seems to be missing. Then go through the whole text for the [audits](#the-seven-audits), with the help of `python scripts/read_theory.py line` and `cover`. Leave robustness checks to the review.

1. **Name the claim that the work puts first.** The abstract states it as the finding, and the conclusion returns to it. When several claims stand side by side, take the one on which most of the others rest. When none carries the others, take the first and say so. **Every answer that follows is about this claim.** A better one in an appendix or in a side remark counts as `strength` and not as a yes.
2. **Write the idea without its names.** One sentence without a country, firm, product, year or number, as [taste comes first](taste-first.md#say-the-idea-without-its-names) shows.
3. **Read with the [five questions](research-levels.md#five-questions-to-read-with),** from why the world is as it is to the futures that are being closed today.
4. **Answer the eight questions** below. A yes needs the passage, word for word. A no says in one sentence what is missing.
5. **Lay the idea beside the best.** `python scripts/taste_desk.py ideas` prints the [core ideas](core-ideas.json) of more than fifty works on economics and complex systems, each with what people expected before. Choose the three nearest. Say what the work shares with each and what it lacks. The list shows ideas and passes no judgment on the works. Some of the older ones brought less evidence than this desk asks for.
6. **Find the [levels](research-levels.md).** Which of the twelve does the work contain? Does each grow out of the one before? Where does the chain end, and for which reason?
7. **Forget the cases** and carry out the [seven audits](#the-seven-audits).
8. **Decide** `SEND` or `REJECT` from the [end of the chain](research-levels.md#4-the-decision), the four links, what remains and the grounds.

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
- **06** is a no when only loads, parts or factors change each other. It is a yes when the work shows, by evidence or by a derivation, that what some people chose changed the situation of others or the result for all. How strongly it shows this is a matter for the review.
- **08** concerns the mechanism that the work puts first. Evidence for a side result is a no, and so is a main mechanism that shows up only in the model. When the mechanism has several parts, name the one without which the conclusion falls, and answer for that part. The rule of general meaning has to follow from the same evidence. A simulation checked against another simulation is no experience. A documented case is.
- **For a method,** the phenomenon is the error that people really make, and the judgment is why it seemed right to them.

## The seven audits

> A good work in economics lets its readers forget which cases it used and still remember how it taught them to understand the world.

Every reading of a thesis or a book answers all seven. A paper answers five, because it has no chapters to join. The report shows them in one table. The third to the sixth use answers that you have given already.

| Audit | How to carry it out | Where it is answered |
| --- | --- | --- |
| **The theory without its cases** | Cover all cases, places, firms, years and figures. Is the rest a complete argument? | `audit.theory` |
| **The task of every case** | Each case shows a relation of the theory, decides between two explanations, tests it or corrects it. | `audit.cases` |
| **From the choices to the whole** | Does the work explain how single decisions together bring about the result? | question 06 |
| **From the whole back to the choices** | Does it study how the result changes later decisions? | question 07 |
| **Each chapter carries a later one** | What a chapter establishes is needed in a later step or in the conclusion of the whole. | `whole.joins` |
| **What only the whole teaches** | Is there something that no single study could have shown? | `whole.beyond` |
| **Openings and endings tell the theory** | Read only the openings, the first sentence of each paragraph and the endings. Can you tell the theory again? | `audit.reading` |

`python scripts/read_theory.py cover paper.docx --standing` and `read_theory.py line paper.docx` print what the first and the last audit need ([how](theory-leads.md#three-tests)). Their counts judge nothing.

### What remains when the cases are forgotten

**The first audit decides about every work, a paper as well as a book.** Write three sentences.

1. `before`: what a reader would have thought. Write this one first. The reader is a trained colleague from the same field who has not worked on this question. What this colleague expects counts as known, even if a layman or a politician would be surprised.
2. `teaches`: what the reader understands now, without a name, a figure or a year. Quote the passage in which **the author** says it. It has to follow from the claim that the work puts first. In a thesis or a book the remaining sentences have to form one argument. Several surprising claims that lead nowhere together are not enough.
3. `elsewhere`: a situation that the work never mentions and that the reader now sees differently. This one is yours and only tests the second. It brings the author no credit.

**The answer is no when nothing is left, and also when only common sense is left.** "Incentives matter", "institutions are important" and "diversification lowers risk" were known before. So was everything that `before` already says in other words. The work may not be sent on, and the ground is `REMAINS`. **The author then has to build the argument again,** and the report says so. A new closing sentence is no repair.

**The answer is yes when a careful reader could have believed the opposite,** even if the subject is tiny. A measurement passes when it corrects a belief, and a method when it shows why a common way of working misleads. A work on a single case passes when the case teaches a relation that holds under named conditions. Do not ask for a large theory. Ask whether the reader thinks differently afterwards.

**The other audits lead the author on.** A case without a task, a chapter on which nothing builds and openings that only list events appear in the report, each with a question. These three reject no work by themselves. The two audits on choices count as the questions 06 and 07, and a no to both leaves the System link empty. A thesis or a book in which the whole teaches nothing new is rejected as a `COLLECTION`. In a work without people the two audits on choices do not apply.

## A thesis or a book

`--form thesis` or `--form monograph` lets the editor read the work as a whole and chapter by chapter. The rules above stay, and four questions are added. **Answer the eight questions, the levels and the first audit for the main claim of the whole.** When the work has none, answer them for its best chapter and name it in `audit.main`. Never put a yes together from chapters that nothing connects. Read the first and the last pages of every chapter as well, because that is where the joins stand.

**1. What does each chapter carry?** List the chapters that bring a finding, without the introduction and the conclusion. Say what each establishes, at which level it ends, and what the whole loses without it. A chapter that only reasons and observes nothing has no level, so leave it empty. The whole loses something when a later step or the conclusion no longer holds. A chapter without which nothing changes does not belong there. Then cover its places, firms, years and figures. **Which step in the running of the system is left?** Write it down in one sentence and quote the passage in which the author says it. When only a description is left, the [case has taken the place of the theory](theory-leads.md), and the field stays empty.

**2. Does each chapter follow from an earlier one?** Look at the author's own words and give each join its state.

| State | It holds when | It does not hold when |
| --- | --- | --- |
| `DERIVED` | the text says what the earlier finding leaves undecided, and the later chapter decides it | both chapters only share a subject, a country or a period |
| `PARALLEL` | the author sets the chapters side by side and says what the comparison decides | the author merely treats one case after another |
| `ANNOUNCED` | the text only says that the next chapter turns to something | a question from the earlier finding stands there |
| `MISSING` | nothing in the text leads from an earlier chapter to this one | |

Every join needs a passage of its own. An editor who has to add the reason has found a join that is announced or missing. The desk asks whether the author derives the step. Whether the step is true belongs to Scientific Assessment.

**3. What does the whole prove that no chapter proves alone?** Imagine somebody who has read every chapter as a separate paper. What do they still learn? The answer has to rest on at least two chapters that each prove a step of the system, and sound joins have to connect them. A summary, a common heading and a list of policy advice are nothing new. **When there is nothing, the ground is `COLLECTION`,** and the work cannot be sent on.

**4. What does this form promise?** For a thesis, quote every statement that it defends and name the chapters on which it rests. A statement without a chapter is not proven yet. For a book, say what its reader believed before and understands afterwards, and quote the passage that brings about the change.

**A chapter may stay below level V when the whole goes further.** The report compares the level of the whole with the level of its best chapter. When the whole goes no further, the author learns that the joins have not yet done their work.

**A rejection as a collection says nothing against the papers in it.** Many universities accept a thesis of separate articles, and [excellent dissertations](author-joins.md#what-this-does-not-show) have this form. When the text itself presents separate studies, for example with "this thesis examines three topics", tell the person who submitted it and propose to read each study as a paper. **Read it in this form only when they want a judgment of the whole.** Then the work claims to be one, and `COLLECTION` applies when it is not. Whether a thesis meets the rules of its university is a question of [readiness](assessment-work.md).

**Leave the author's own plan aside.** An author may have filled in a [record of the long form](long-form.md#the-record-and-its-report). The editor reads the manuscript first and does not see this record before the reading is finished.

**After `SEND` the institutes judge the whole, too.** The plan then asks Scholarly Taste for the audit of paragraphs and chapters. Each institute adds one question to its own and answers it in its [opinion](independent-opinions.md).

| Institute | Its question to the whole |
| --- | --- |
| Scientific Assessment | Which later conclusions fall when the finding of one chapter falls? Does any chapter count the same event or the same data as a second witness? |
| Economic Thought and Scholarly Taste | What does a reader understand at the end that the chapters had not taught one by one? |
| Research Advancement | What is new here beyond the author's own published papers? |

## The grounds

| Ground | It holds when | It does not hold when |
| --- | --- | --- |
| `PHENOMENON` | the widest claim, freed of its names, only says that something exists, rises, differs or is linked with something else, and no step says why anybody or anything responds | the work measures a regularity that would overturn what people expect, settles by measurement what people dispute, or derives or tests a mechanism anywhere in it |
| `BROKEN` | two steps that the work itself takes do not fit. The conclusion answers another question than the introduction, a step does not follow from the one before, or two claims exclude each other | the step is only weakly supported. That is a matter for Scientific Assessment. |
| `ORIGIN` | the link of fact, judgment or system has no yes. The work follows how parts, loads or factors produced a result and never asks who chose, checked or trusted them, or no real event stands behind its derivation. The chain of levels then ends before V. | every link has at least one yes and the chain reaches level V, even if the rest is thin |
| `EVIDENCE` | question 08 is a no. The mechanism that the work puts first appears only in its model, or its evidence concerns something else. | something observed supports this mechanism, however weakly. The strength is a matter for Scientific Assessment. |
| `REMAINS` | `audit.theory` is a no. Without its cases the work leaves nothing, or only what its readers knew before. | the lesson is small, or the author states it in one place only and derives it there |

**`REMAINS` and `PHENOMENON` differ.** `PHENOMENON` means that nothing is explained. `REMAINS` means that the explanation stays with its case or repeats what everybody knew.

**`ORIGIN` is the difference between a broken part and an accident.** Whoever explains only what broke cannot say why it will break again. A sentence in the introduction about human error does not answer it, and neither does a recommendation at the end. The answer has to be a step of the argument.

**Works in which no person has a part** are outside this ground, for example on a star or on the properties of numbers. Say so in `outside` with the reason. Whatever people design, build, run, treat, regulate or trade is never outside.

**A mentioned mechanism does not count.** A stock sentence in the background, a theory that is only named and a new label for the answers explain nothing. The mechanism has to explain the main finding, and the work has to derive it, test it or draw a consequence from it. An unexplained difference between two groups is still a phenomenon.

**In methods and measurements the judgment is that of the researchers.** For a method, ask which mistake people made before, why it seemed right and why the new way avoids it. For a measurement, ask which belief it corrects.

**Distance from the list never rejects a work by itself.** A new idea looks like nothing on it. The three neighbours show what a finished idea contains, so that the missing part can be named.

**`COLLECTION` exists for a thesis or a book only.** It holds when nothing in the whole goes beyond what one chapter already proves. Quote two passages. The first is the widest claim of the whole, and the second is the place in a chapter that already says it. When the whole makes no claim of its own, quote the findings of two chapters that nothing connects. It does not hold when a join is thin and the whole still proves something. The report then shows the join with a question to the author.

## Hit the exact place

A rejection without a location is no rejection. Each fault needs

- the **quotation**, word for word. For `BROKEN` quote both passages that do not fit. For `COLLECTION` quote the two passages named above. For `REMAINS` quote the widest statement that the work makes about more than its cases, or its main conclusion when there is none. For `ORIGIN` quote the passage in which the explanation stops, and for `EVIDENCE` the passage that puts the mechanism first;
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
| **What remains when the cases are forgotten, and the seven audits** | what the work teaches beyond its cases, or that the argument has to be built again, and what each case is there for |
| **The work as a whole**, for a thesis or a book | what only the whole proves, what each chapter carries, the state of every join with a question for each weak one, and whether the whole goes further than its best chapter |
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

The form for a thesis or a book, with the seven audits, was tried on three whole dissertations by two editors each, who read alone. **Both editors took the same decision on all three.** They sent on two and rejected as a collection a thesis that presents three separate studies. Within a work they did not always name the same end of the chain. The reason was that a long work makes several claims, and each editor had judged another one. The reading therefore begins now with the claim that the work puts first. Two limits remain. One of the two works sent on is praised as an example in these pages, so its reading was not independent. The rules that were changed after this trial have not been tried again.

## Record

```sh
python scripts/taste_desk.py card --source paper.docx --out desk.json --language en
python scripts/taste_desk.py card --source thesis.docx --form thesis --out desk.json --language en
python scripts/taste_desk.py check desk.json
```

`card` writes the empty record and locks the manuscript. Records from earlier versions can still be checked, but a new review needs a new reading. `--language` sets the language of the report, `en` or `zh-Hant`, and the editors write in it. Quotations stay in the language of the manuscript. `--form` is `paper` unless you name `thesis` or `monograph`, and a text as long as a book is refused until you do. Every editor fills one entry in `editors`.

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
| `audit` | `main` with `claim` and `quote`, the claim that the work puts first. `theory` with `answer` and `before`, for a yes `teaches`, `quote` and `elsewhere`, for a no `missing` and `ask`. `cases`, every case that fills a section or more, each with `name`, `task` (`SHOW`, `DECIDE`, `TEST`, `REVISE` or `NONE`), `relation`, the relation of the theory that it serves, `quote`, and `ask` when the task is `NONE`. Leave the list empty when the work uses no case. `reading` with `answer`, for a yes `theory`, told from the openings and endings alone, and for a no `missing` and `ask` |
| `whole` | for a thesis or a book only, see the next table |
| `outside` | empty, or the reason why no person has a part in the subject |
| `nearest` | three entries with the `id` from the list, `shares` and `lacks` |
| `decision` | `SEND` or `REJECT` |
| `faults` | for a rejection: `ground`, `quotes`, `step`, `searched` and `opens` |

| In `whole` | Content |
| --- | --- |
| `chapters` | in reading order, each with `name`, `establishes`, `quote`, `level` (from `I` to `XII`, empty for a chapter that only reasons), `step` and `step_quote`, both empty when the chapter only describes its case, and `without`, which stays empty when the whole loses nothing |
| `joins` | at least one for every chapter after the first, with `from`, `to`, `state`, and `quote` unless it is `MISSING`. An `ANNOUNCED` or a `MISSING` join also has `missing` and `ask` |
| `beyond` | `answer`. For a yes `what`, `quote` and `rests_on`, a list of chapters. For a no `missing` and `ask` |
| `defended` | thesis: every statement for the defence with `quote` and `rests_on` |
| `change` | monograph: `before`, `after` and `quote` |

`check` finds every quotation in the manuscript, applies the rules above and writes the report beside the record as `desk.report.md`. It exits 0 for `SEND`, 1 for `REJECT` and 2 for a faulty record. `institute_review.py plan --desk desk.json` starts a review only after `SEND`. The program cannot tell whether an idea is good. That stays with the editors.

A rejected author may return with a new version, which gets a new desk reading. The report is the reply. Hand it over whole.
