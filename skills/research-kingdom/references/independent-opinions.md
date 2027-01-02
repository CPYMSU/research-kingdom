# Every reader gives an opinion and advice

[Research opportunity report](question-discovery.md) · Seal eight independent idea approaches before selecting candidates for the six blind tests. After these opinions and advice, require a separate opportunity report. Retain each editor's own advice even when the new institute finds no research opportunity.

**A decision or a number alone teaches the author nothing.** Each editor of the Taste desk and each of the three institutes therefore writes two things of its own every time: an opinion on the work, and advice on how to change it. Nobody is excused, whether the work is sent on, rejected, filtered, scored or left without a number.

| Who | Its question | Where it stands |
| --- | --- | --- |
| Each editor of the Taste desk | How far does the work go, and why does it stop there? | the [editor's report](taste-desk.md#every-reading-ends-in-a-complete-report) |
| Scientific Assessment | Can a careful reader rely on the central claim? | `opinion` in the lead judgment |
| Economic Thought and Scholarly Taste | Does the reader understand better how the world runs? | `opinion` in the lead judgment |
| Research Advancement | What is known or possible now that was not before? | `opinion` in the lead judgment |

A work that the desk rejects does not reach the institutes. Its author receives the report with the advice of both editors.

## Independent

- **Write before you see the others.** The opinion is sealed with the judgment. The institutes read each other's advice only after the exchange.
- **Answer your own question.** The institute of science does not judge the taste of the idea, and the institute of taste does not repair a standard error. What lies outside your question goes in one line to the lead who owns it.
- **Never agree on a common list.** Two institutes may advise opposite things. Both stand in the report with their reasons, and the author decides.
- **Agreement counts because nobody arranged it.** When institutes that had not seen each other name the same passage, the report puts this passage first. The program refuses identical wording.

## The opinion

Write a connected paragraph that a reader outside the field can follow. Say what the work establishes for your question, how it does so, and where it ends. Then name what stands and should be kept, with its passage. Never open with a list of faults and never praise in general words. For a thesis or a book the opinion also answers the [question to the whole](taste-desk.md#a-thesis-or-a-book).

## The advice

Give one to five pieces, **the most important first**. An author who receives twenty points of equal weight does not know where to begin.

| Field | Content |
| --- | --- |
| `kind` | `TEXT` when the material at hand is enough, `RESEARCH` when the author needs new evidence, a new derivation or a new comparison. `do` says which of them |
| `where`, `quote` | the place and the passage, word for word. When something is missing, quote the passage after which it belongs |
| `problem` | what is missing or wrong there |
| `why` | what the reader cannot believe, understand or use as long as it stays so |
| `do` | one action in one sentence that begins with a verb |
| `done` | how anybody can see that it has been done |

- **Advise on the thought before the wording.** Repairing sentences around a missing step wastes the author's time.
- **Never offer a closing sentence as the way out,** and never ask for a sentence that announces a limit or a failed test. Ask for the [reason and its consequence](paragraph-review.md#no-result-is-left-at-its-verdict).
- **Never hide new research as a small change.** If the step needs evidence that the work does not have, the kind is `RESEARCH`.
- **Advice earns no credit.** A proposal of the reviewer never raises a score. It counts in a new version in which the author has carried it out.
- **The advice of the desk leads deeper, and that of the institutes makes the work stronger.** Both may be right at the same time.

## What the program does

`institute_review.py plan` binds every new plan to this rule and takes `--language en` or `--language zh-Hant`. `seal` refuses a judgment without an opinion and searches every passage in the manuscript. `prepare-exchange` writes the three opinions side by side into a file that ends in `.opinions.md`. `role-perspectives` does the same. Plans made before this rule are checked as before. The program sees that the parts are there. Whether the advice is wise stays with those who wrote it.

```json
"opinion": {
  "view": "One connected paragraph on the question of this institute.",
  "stands": {"what": "What should be kept.", "quote": "The passage that carries it."},
  "advice": [{"kind": "RESEARCH", "where": "Section 4", "quote": "The passage.", "problem": "...", "why": "...", "do": "...", "done": "..."}]
}
```
