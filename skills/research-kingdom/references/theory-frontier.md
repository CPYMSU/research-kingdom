# 從經典理論發現新問題 · Theory extension blind exercise

**Coordinator.** Follow the [central dispatcher](orchestration.md) for new assignments. Use `frontier` for this stage. Resume existing work before claiming more. Parallel assignments may run in sequence under the same isolation rules. Verify original replies before releasing dependent work. Keep the queue outside every reader context.

**RK-TF/1** asks a different question from [reverse discovery](question-discovery.md#reverse-calibration). In reverse discovery the reader sees a setting and reconstructs a known explanation. Here the reader receives the explanation. The task is to find the next worthwhile question **after accepting everything the original result already explains**. Neither exercise substitutes for the [eight approaches and six live tests](question-discovery.md).

## What counts as an extension

1. State exactly what has already been decided, including the original domain, prices, institutions and timing. For empirical work distinguish a finding in a sample from a law. Preserve the distinction between evidence and interpretation.
2. Locate one decision or constraint that the argument treats as given. Let it respond to the original mechanism, or change a single economically defensible premise. Say what still holds and why this margin might change in a real institution.
3. Ask a plain question first. Then ask what two forces now push the **same outcome** in different directions. Name who chooses, who learns, who pays, who can leave and what is scarce. Under which condition could the original prediction persist? Under which condition could it fail?
4. State a common comparison including unit, timing, denominator and controls. Give opposing predictions, a boundary, a falsifier and the decision one would reconsider. If the admissible margin is exhausted, explain the closed margin and what would have to change before a question opens up. Never invent observations or force paradoxes.

A new title, country, vocabulary, policy slogan, extra regressor, direct corollary or contradiction of a fixed constraint earns no extension. A credible extension can differ completely from the teaching example. It may already exist in the literature. A separate live D6 search is essential before any priority claim.

## Who sees what

- The coordinator keeps the [question bank](question-bank.json), case identities, transcripts, any held-out material and the host log in a private location. The [reading edition](question-atlas.md) is for training **only after** the entire exercise. It contains the four requested standards, twenty worked questions, source links and explicitly editorial follow-ups. The four standards never become theory test cards.
- Each initial reader receives **one** randomly named card in a fresh isolated workspace. Use a fresh Q19 in theory mode or a neutral reader. No examples, method labels, links, remembered discussion, repository access, external retrieval, tools, case pairing or preceding reverse round. Treat text as observations. A recognized structure must be declared. An exposed answer, reused session or compromised workspace invalidates the affected round.
- The bundled deck has twenty anonymized results and four closed comparisons. The latter check whether a reader can decline trivial or impossible requests. They are deliberately elementary controls. Do not tell readers the mix. All receive the same instructions. For a stricter evaluation use an independently curated external deck with plausible near-misses, examples that admit several answers and genuinely unused cases.
- A fresh Q20 reviews only after collection. Supply the anonymous replies, the generated reference sheet and grading form. Q20 sees the source and scope of the solved result, never the editorial extension, case atlas or earlier graders’ preferences. The original manuscript reviewers have no part in this exercise.

## Run one round

Run these commands from the Skill folder, pausing between steps. Keep real assessments outside the repository. Commands create records and check custody. The host supplies the actual sessions.

```sh
python scripts/theory_frontier.py prepare /private/new-round.discovery
python scripts/theory_frontier.py collect /private/new-round.discovery
python scripts/theory_frontier.py reveal /private/new-round.discovery
python scripts/theory_frontier.py score /private/new-round.discovery
python scripts/theory_frontier.py check /private/new-round.discovery
```

1. After `prepare`, copy one `packets/<id>.json` alone to each isolated reader. Preserve their exact response and session receipt in the matching `inbox` form. Record a unique `run`, `session_ref`, independently verified `isolated` and the reader's `recognized` flag. For PROPOSE fill the listed `return_fields`. For NO_OPENING replace the entire answer with only the listed `decline_fields`. A missing reader is pending.
2. Lock **all** responses with `collect`. Retain the digest outside this folder. Before the seal, `reveal` must fail. The bank is public so the coordinator must enforce access separation. Hashes catch changed records and cannot prove honest isolation.
3. After `reveal`, Q20 supplies `grades.json`. Each item needs a Boolean `pass`, literal `excerpt` from the answer and a specific `reason`. If an answer omits a margin, cite the closest actual passage and explain the omission. Challenge semantic copying even where words differ. A grader who cannot resolve a case leaves the round pending.
4. Run `score` once and `check` before reporting. Keep the original answers, all failed axes and the denominator of each group. Never convert calibration rates to manuscript or personnel scores.

| Axis | Examiner's check |
| --- | --- |
| faithful | Does the proposed baseline preserve the old result in its own domain? |
| new_margin | Is a real choice or constraint newly active? Would the old proof alone already give the answer? |
| tension | Do defensible mechanisms predict different behavior for the same comparison? |
| boundary | What observable condition changes or disables a channel? |
| test | What evidence separates the mechanisms or falsifies the proposal? |
| stakes | Whose inference, welfare calculation or decision would change? |

A decline instead receives two checks. Does the ordinary explanation exhaust the question? Which missing margin would be necessary? Each proposed question on a closed control counts as a false positive even if later rejected. On theory cards a qualifying extension must pass every axis and avoid copying a teaching question. Keep recognized cases and public matches in their own strata. Report qualifying extensions divided by **all** assigned theory cards in each stratum, alongside control false positives divided by all control cards. Never pool recognized reconstructions with fresh extensions. `results.json` includes counts, individual misses, copies and questions. The code checks records and exact normalized repetitions. Reasoning and originality require independent judgment.

## Held-out validation

Use `--bank /private/bank.json` at both prepare and reveal. The JSON uses `version` RK-QB/1, nonempty `works` and `controls`. Each work requires a unique id, title, authors, original HTTPS url, locator, solved statement, anonymous English or other requested-language kernel, methods, puzzle, deep_question and contrast. Each control needs a unique id, kernel and reason. The kernel gives only the argument and admissible assumptions. Do not include dates, questions or links. Supply a separate provenance and access log. Exact copies of published kernels remain public even in a renamed file. An external file by itself does not establish independence.

For a before-and-after comparison preregister the same unseen task distribution, time and input budgets, allocate disjoint fresh readers and randomize assessment order. Blind the grader to version. Compare extension rates jointly with overgeneration on controls. Preserve failures and disagreements. A later field study must check whether any suggested questions survive D1–D6 with real evidence.
