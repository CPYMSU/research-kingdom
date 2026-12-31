# The theory leads, the example serves

> A reader should be able to say how the system runs before remembering a single case.

A long work often ends up the other way round. Page after page describes markets, firms, years and figures, and the theory waits in a section of its own. Then the reader learns many facts about one place and nothing about how the world runs. This page turns the order round. It is written for a [thesis or a book](long-form.md), and a paper gains from it as well.

## Why the examples take over

The parts were written as papers, and each paper had to show its data. When they are joined, the data come along and decide the order. The chapters are then called after a country, a product or a direction of trade, and the theory is told once at the beginning and again at the end. **Between the two nobody sees the system move.**

More theory at the beginning does not help. The theory has to take a step in every section.

## What leads and what serves

| | The theory | The example |
| --- | --- | --- |
| **Its task** | says who reacts to whom, why, and what this does to the next decision | decides one question that the theory has just asked |
| **Its place** | first and last in every section | between the question and the answer |
| **Its length** | as long as the reasoning needs | as short as the decision allows |
| **It is cut when** | the whole stands without this step | the reader would believe the step just as much without it, or another example has decided it already |

## Write a section in four moves

1. **The step.** Say in general words what happens in the system here and why. Name roles, such as buyers, lenders or a regulator, before you name a country.
2. **The question.** Say which two explanations are still open.
3. **The case.** Bring in the study in two or three sentences: what it observed, which explanation this excludes, and where the reader finds the rest. Leave its method, its tables and its checks in the paper or the appendix.
4. **The system now.** Say what this changes for the next decision of the people in it. This is where the next section begins.

**An invented example.** The first version starts from the case.

> "Between 2010 and 2015 the northern ferry line lost 38% of its passengers. In 2011 the fall was 9%, in 2012 it was 12%. The number of boats fell from eleven to six. A survey shows that 61% of the passengers complained about waiting times."

The second starts from the system and needs one figure.

> "A service that runs less often loses more than the passengers of the boats that it cancels. Those who remain wait longer, some of them leave as well, and the next timetable looks too full again. Fewer passengers could also have come first and shorter timetables afterwards. The northern ferry line decides between the two, because it cancelled boats in a year in which its passengers had not yet fallen, and they left in the following years (Author, 2016). The saving had created the loss that later justified it. So the question is no longer how many boats the line needs, but who could have noticed in time that the timetable was making its own passengers disappear."

Both use the same study. In the second the reader learns something that also holds for a school, a railway or a bank branch.

## How much of a study to bring in

Bring in its **finding**, the **fact that decides**, and the **condition** under which it holds. Everything else has a place already.

| Stays in the main text | Moves to the cited paper or the appendix |
| --- | --- |
| the one comparison on which the step rests | further samples, codes, tests and robustness checks |
| the one figure without which the size of the effect stays unclear | all other figures |
| the condition that changes the next step | the history of the data |
| the moment at which somebody could have decided otherwise | what else happened at the time |

**Every case has a task.** It shows a relation, decides between two explanations, tests the theory or corrects it. It may open the work as a puzzle, and it may return at the end under changed conditions and mean something new. A case may also make a relation visible for the first time, as the farmers at the end of this page do. A case that repeats what has been shown already is left out.

**A long case is right when the case is the proof.** When one history shows how each attempt made the next one necessary, it needs room. Then every part of it has to carry a step, and the first sentence of the part says which. Elinor Ostrom's dissertation follows one groundwater basin through hundreds of pages, and [each institution appears because the last one left something unsolved](author-joins.md).

## Let one drawing grow

Draw the [system](long-form.md#1-draw-the-system-before-the-chapters) once at the beginning with its open places. Let every chapter add or change one arrow in the same drawing. The reader then always sees where the argument stands, and a chapter that changes nothing in the drawing shows itself.

**Call a chapter by its step.** "Trade in machinery, 2010 to 2024" names a subject. "Who bears the loss when buyers can wait" names a step, and machinery is where the reader sees it.

## Three tests

1. **Forget every case.** Cover all places, firms, years and figures. What is left must still read as an explanation of how the system runs. When only sentences such as "there were considerable changes" are left, the theory is missing. **When only common sense is left, it is missing too.** Build the argument again from the question, because a closing sentence cannot replace it.
2. **Exchange the case.** Put another country or market in its place. The step of the theory should still make sense and say what would have to be observed there. When the paragraph falls apart, it was about the place.
3. **Read only the headings and the first sentences.** They should tell the theory from beginning to end. The last sentence of each section should say what has changed.

```sh
python scripts/read_theory.py cover thesis.docx --standing
python scripts/read_theory.py line thesis.docx
```

`cover` hides figures, years, citations and English names. With `--standing` it prints only the sentences that need none of them. Name anything else with `--hide`, which Chinese texts need for every name, and keep a term of the theory with `--keep`. `line` prints the headings, the first sentence of every paragraph and the last one of every section. Both count, section by section. **The numbers judge nothing.** They show where to look first. Give the program the Word or Markdown file when there is one, because a PDF mixes table cells and contents lines into the text.

## The opposite fault

A theory that never meets a case that could refute it is only an opinion. **Every step needs the evidence that decides it, and no step needs more.** Do not shorten a case until it only agrees. The fact that speaks against the step stays, with what it changes. And never use the word "system" in place of the reasoning. The reader should see people react to each other and need no word for it.

## Real examples

**A whole work.** Krister Andersson asks whether local government can save the forests of Bolivia, and nearly every chapter has a [question about the system](author-joins.md#five-kinds-of-remainder) as its title. The country supplies the evidence. The reader keeps the chain of conditions.

**One case in one paragraph.** James Buchanan and Gordon Tullock, *The Calculus of Consent*, 1962, [chapter 10](https://www.econlib.org/library/Buchanan/buchCv3.html?chapter_num=11). The chapter asks what majority rule does when voters can trade their votes. The case arrives when the question stands, and it is tiny.

> "Let us consider a simple model. A township inhabited by one hundred farmers who own similar farms is cut by a number of main highways maintained by the state."

Four or five farmers depend on each piece of local road. If everybody votes on every road alone, no road is ever repaired. When they trade votes, the roads are repaired, and the authors conclude that "'equilibrium' involves some overinvestment of resources". The reader learns nothing about the township, not even its name, and understands afterwards why a majority can spend too much although every single bargain makes sense. The authors invented the farmers in order to think. A study of real people needs a real case at this place, and it can be just as short.
