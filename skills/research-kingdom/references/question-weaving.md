# From a good question to the manuscript

**RK-QW/1.** The [discovery institute](question-discovery.md) finds questions and ends with a report. This page begins where that report ends. Use it when the author has chosen questions and wants them in a paper, a thesis, a book or an autoreferat.

**A question in a text is a promise.** The reader carries it until the answer comes. A question that is asked and left lying does more harm than no question, and four of them in a row read like an advertisement when nothing follows.

## Before a question enters the text

A discovery report proposes research. It proves nothing about this manuscript. Ask three things in this order.

1. **Is the premise true here?** "Why does X happen" claims that X happens. Find the passage, the number or the derivation that shows it. If the material at hand can test the premise, test it before writing a word, with the prediction written down first.
2. **Whose chance is meant?** Many puzzles confuse one member with its group. Count those who could have acted and did not. A group can take the larger part because it is large, while each of its members has the smaller chance. Then the question changes, and it usually becomes better.
3. **Who answers it, the evidence or the model?** Evidence answers what happened. A model answers what would follow, and under which condition. Say which of them speaks.

| What the check shows | What to do |
| --- | --- |
| The premise holds and the work answers the question | Ask it where the answer begins |
| The premise holds only under a condition | Put the condition into the question: "Under which condition ..." |
| The premise is false for the single case and true for the group, or the reverse | Ask the corrected question. Tell the author what changed and why |
| The premise cannot be seen in this material | Derive the result from stated assumptions, or keep the question for the next study |

**Never bend the evidence to save a question that the author likes.** Report the correction first, before the files.

## Where it stands

- **Once in the introduction.** One paragraph names the questions together, says what they have in common and where each is answered. Each is one plain sentence.
- **Once where it is answered.** The question opens the paragraph. The same paragraph, or the next, gives the answer. Use the best rival answer as the step between them, and say what would be seen if the rival were right.
- **In the conclusion only the answer.** State what the reader now judges differently. Do not ask again.
- **In the abstract an answered question or none.** An abstract never ends on a question and never lists them.
- **In a shorter companion text** every question that is kept brings its answer along.

A heading is no place for a question that the section does not decide. Headings fixed by an institution stay as they are.

## How the answer is built

1. **The question**, without its answer inside it.
2. **The two forces.** One plain sentence for each.
3. **The comparison that separates them.** One number on each side, or one worked example with its arithmetic.
4. **The rule.** The condition under which the answer turns round. A short inequality often says it best.
5. **What the reader has to look at from now on.** One sentence. It replaces the remark that more research is needed.

**An invented example.**

> "Why do the towns with the most fire stations lose the most houses to fire? The stations might be badly run. They might also stand where the houses burn. Among towns with equally old timber houses those with more stations lose fewer, so that the second reason decides. A town should therefore compare its losses with those of towns built like itself."

The premise is true for the group of towns. The suspicion that it raises is false for the single town. The paragraph needs both facts.

## Check it

Record each question in a private file and let the program find the passages. Put every quotation exactly as it stands in the text.

```json
{"protocol": "RK-QW/1", "questions": [{
  "id": "Q1",
  "question": "Why do the towns with the most fire stations lose the most houses to fire?",
  "premise": {"status": "OBSERVED", "quote": "the passage that shows it"},
  "answer": {"status": "ANSWERED", "quote": "so that the second reason decides"}
}]}
```

```sh
python scripts/question_weave.py /private/weave.json /private/manuscript.md --abstract /private/abstract.md
```

`premise.status` is `OBSERVED` or `DERIVED`. `UNKNOWN` stops the text. `answer.status` is `ANSWERED` or `CONDITIONAL`, and a conditional answer also needs its `condition`, quoted. The program refuses a question without its answer nearby, a passage that is not in the text and an abstract that asks without answering. It lists every other question in the text, so that none is forgotten. Whether the premise is true and the answer good remains a judgment. Give the new paragraphs to a reader who has not seen the record.

Credit follows the [usual rule](argument-review.md). What the author has written and proved counts in the next assessed version. The proposal counted for nothing.
