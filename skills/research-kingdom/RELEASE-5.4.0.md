# Research Kingdom 5.4.0 · 好問題怎麼寫進論文

5.1 到 5.3 讓品味學院學會提問，問題停在研究機會報告裡。5.4 補上後半段：作者選定問題之後，怎樣寫進論文、學位論文、著作和摘要本。

## What is new

- **[From a good question to the manuscript](https://github.com/CPYMSU/research-kingdom/blob/v5.4.0/skills/research-kingdom/references/question-weaving.md)** (`weave`). "Why does X happen" claims that X happens, so the premise is tested first. The page then says where a question stands, how its answer is built and what to do when the check changes the question.
- **One member or its group.** A group can take the larger part because it is large, while each member has the smaller chance. The premise check asks for this count every time.
- **`question_weave.py`** finds each question, the passage behind its premise and its answer in the manuscript. It stops an unknown premise, a question without a nearby answer and an abstract that asks without answering, and lists all other questions in the text.
- **[A short round](https://github.com/CPYMSU/research-kingdom/blob/v5.4.0/skills/research-kingdom/references/question-discovery.md#a-short-round-for-one-question)** for an author who asks in conversation whether one question is good. Its result is provisional. The full report after every review is unchanged.

## Use

```sh
python scripts/guide.py route weave
python scripts/question_weave.py weave.json manuscript.md --abstract abstract.md
```

Scores, decisions, roles and the dispatcher are unchanged. Reviews in progress keep their version.

## Limits

The program finds passages. Whether a premise is true and an answer good remains a judgment. The route was tried on one long manuscript with four questions. It has not been compared with other ways of writing.
