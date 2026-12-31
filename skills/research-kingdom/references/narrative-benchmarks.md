# How a whole argument moves

See [joins in their authors' own words](author-joins.md) first. Open the [chapter atlas](narrative-atlas.md) for all 13 doctoral records and 11 books. Use the [long form](long-form.md) to test what the manuscript supports. The atlas offers selected passages and editorial reconstructions. An award carries no points and does not validate a particular work. Local degree requirements and publisher instructions still govern delivery.

## Select after the independent readings

Keep the two initial readers blind to candidate structures and suggested answers. Locate the first difficulty in the author's text. Pick a primary example of the same form and a different comparison. Give the reason and one limit in the working language. Use each example to generate a question the manuscript could fail. If neither fits, report the mismatch and seek a closer primary work. Preserve attribution to coauthors. Never count an edition or a return to the same case as independent replication.

| Manuscript difficulty | Primary | Contrast | What to ask |
| --- | --- | --- | --- |
| Thesis on an observed decision | ostrom-d | simon-b | Whose authority converts a judgment into action? |
| Thesis centred on a proof | nash-d | krugman-d | Which assumptions permit an empirical interpretation? |
| Thesis by essays | krugman-d | friedman-b | Where do parallel studies rule out different explanations? |
| Institutions that appear durable | ostrom-b | north-b | Does apparent success survive a changed setting? |
| Individual actions become a collective pattern | schelling-b | krugman-b | What would aggregation alone produce? |
| A principle encounters a competing cost | buchanan-b | hayek-b | When does another criterion reverse the choice? |
| An organisation decides | simon-b | kahneman-b | What could each actor know when the choice was made? |
| History turns | institutions-b | north-b | What initiated divergence and what preserved it? |
| Two measures disagree | sen-b | kahneman-b | Which experience or feasible choice does each omit? |
| One explanation fits several datasets | friedman-b | krugman-d | What additional observation separates the rivals? |
| Regional patterns suggest a trade policy | krugman-b | schelling-b | Does the intervening mechanism survive the change of unit? |
| Concepts recur far apart | kahneman-b | ostrom-b | What does the later use change about the earlier case? |
| A policy survey feels like a list | hayek-b | sen-b | Which common question makes the cases comparable? |
| Rules change as actors learn | north-b | ostrom-d | What did the earlier decision make easier to do later? |

Run `python scripts/narrative.py --form thesis` or `--form monograph` to list the entries. Run `python scripts/narrative.py krugman-d` to read a single entry. Each numbered row is our proposed reading of a transition. A passage flag points to selected text on at least one side. A structural flag permits a question about order only. Verify both passages before attributing an explicit inference to an author. Use the first chapter number in a row as its `step`. A closing row can guide the ending but cannot substitute for a transition.

## Build a map for the new work

Run from the skill directory. Use private paths. These examples assume the named files exist.

```sh
python scripts/long_form.py card thesis --study A=a.md --study B=b.md --chapters 4 --primary krugman-d --contrast friedman-b --out thesis.json --language zh-Hant
python scripts/long_form.py card monograph --study A=a.md --study B=b.md --manuscript book.docx --chapters 6 --primary north-b --contrast ostrom-b --out book.json --language zh-Hant
```

Fill the ordinary record and its `narrative` section. Then run `python scripts/long_form.py check thesis.json --require-map` or the corresponding command for the book. For an existing record, create a separate template with the same form, transfer only its empty narrative section to a working copy and preserve all source bindings. Do not overwrite the original. Without a manuscript the map is a proposal. For a partial draft map the written portion separately from planned chapters.

1. For each chapter record its title, study IDs, task, new result or change in judgment (`gain`), and exact loss if removed (`remove`). A theory or synthesis chapter can have an empty study list. Map every included study somewhere. Multiple chapters may use the same study. Supply a unique consecutive passage of at least eight non-space characters from each written chapter, in reading order. Check that the sample really belongs to that chapter.
2. For each adjacent pair, choose a relation below. Add a further row for a distant return or a premise several chapters back. Enter the atlas ID, step, unresolved question, discriminating observation or proof (`test`), how it changes the earlier reading (`reread`) and why the analogy could fail (`limit`). Across multiple links use both readings. With only one link explain the comparison in `difference`. A manuscript locator establishes presence. The reviewer still checks meaning.
3. For a thesis copy one recorded defence claim exactly into `defence`, then write the strongest `objection` and the supported `reply`. Preserve its ACHIEVED or TARGET stage. Trace every other claim through the provisions. For a book contrast `initial` with `revised` and carry the change into a genuinely new case in `new_case`. State an outcome that would force a different reading.
4. Draft from the map. Open with a puzzle and the best rival. Close each chapter on what is established and what is still undecided. At the next opening identify the new unit, case or assumption and why it matters. In the conclusion revisit the opening evidence with the new interpretation and its boundary. Remove the planning labels from the prose.
5. Deliver a chapter-by-chapter report alongside the study report. Name the weakest link, the minimum missing evidence, and which downstream claims would change. Keep manuscript evidence separate from editorial interpretation. Originality, truth, causal identification, completeness of the supplied chapter list and the quality of the prose require human judgment.

| Relation | Required comparison | Deletion or reversal test |
| --- | --- | --- |
| premise | Show the precise input the later derivation consumes | Rework the derivation without it |
| parallel | Hold a question fixed across populations or settings | Swap the chapters and explain what survives |
| rival | Give distinct predictions on a shared observation | Identify the observation both fit |
| scale | State the aggregation rule, weights and composition | Hold composition fixed or disaggregate |
| return | Revisit a case after obtaining new information | Remove the new observation and re-read the old case |
| boundary | Test an exception or changed assumption | State the narrower claim that survives |

Chapter order is a reading path. Study dependencies form a separate graph. In an essay thesis, a comparison can support the synthesis directly through `whole.steps`. Do not invent a necessary study edge just because two chapters are adjacent. A historical feedback loop belongs in the system diagram. Show the later outcome changing an earlier judgment at a new date.

## Close readings across works

**Two uses of a failed prediction.** Krugman's first essay ends by qualifying how much apparent deviation from purchasing power parity survives simultaneity concerns. The second opens a question about speculation. The third permits instability in a model but asks whether policy better accounts for the French case. A reader can accept the first essay and reject the historical attribution. By contrast, Friedman explicitly asks in chapter 6 whether relative income could also fit the evidence of chapters 4 and 5. Chapter 8 considers a special insurance payment. For an essay thesis, put both rival predictions beside the proposed new observation. State the assumptions under which the payment separates them.

**A bridge can skip eight chapters.** In chapter 31 Kahneman invokes the outside view from chapter 23. Planning is broadened to a reference class of comparable projects. Risk policy broadens the unit to repeated choices. The shared operation is a change of comparison set. Optimistic plans and aversion to a single loss need different tests. Record 23 → 31 separately from 30 → 31. The closing discussion revisits the three pairs of concepts in reverse order.

**A temporary force and a durable result.** Krugman's third lecture considers the possibility that an industrial centre persists after protection is removed. He then asks how closely Canadian history resembles the mechanism, and what counts as policy success. Read this alongside North 9–11 on learning, persistence and divergence and Acemoglu and Robinson 11–14 on feedback and escape. Distinguish the date of the initial event, the first costly commitment, the first feasible chance to reverse, and what actually happened then. With no reversal opportunity, leave irreversibility open. With interval data, report the interval. An observed break in a time series alone cannot establish a point of no return.

**The unit of judgment.** Simon I and XI locate decisions across an organisation. Sen 6–8 asks how public scrutiny and agency change what people can do, while chapter 12 returns to responsibility. For each actor reconstruct the feasible menu, information then available, choice and observed consequence. A contemporaneous forecast supports an expectation. A missed target alone gives no measure of the prior belief. Ask whether the actor had the authority and resources to act differently.

**Where chapter order can be changed.** Compare Hayek's policy applications in 18–24 with the paired cost arguments in Buchanan and Tullock 6–8. Switching two applications may leave the test of a principle unchanged. Omitting the cost of reaching a decision changes the ranking problem itself. For each chapter ask separately whether the reader needs it here and whether the conclusion needs it at all.

**A pattern without a preference.** Schelling 2–4 makes it worth checking arithmetic constraints before inferring individual thresholds. Krugman's first two lectures distinguish regional concentration from industry localisation. Hold capacity, counts and geography fixed and compare the aggregate pattern against a feasible allocation without the proposed behavioural response. If the pattern remains, seek direct decision evidence before attributing motives.

## Four extended examples

### Groundwater · Elinor Ostrom, 1965

[Public Entrepreneurship, UCLA doctoral dissertation in political science](https://dlc.dlib.indiana.edu/dlc/items/6e50251c-2937-45ac-a639-a3debf9f5e77) · [scan](https://dlc.dlib.indiana.edu/dlcrest/api/core/bitstreams/02522d87-9b86-4f86-b4da-a436d12ef6f7/content). Use printed pages.

**Text.** The opening identifies several undertakings within one basin, including supplemental supply, a legal division of pumping rights and a barrier to salt water. At the end of IV (pp. 264–268), members can agree on financing the barrier but the association cannot itself levy the tax. Near unanimity also takes time. The following studies examine separate instruments, including imported water (V), adjudication (VI) and the barrier (VII). In the concluding discussion (pp. 582–583) the problem returns as one of changing incentives when nobody can simply impose the preferred outcome.

**Reading.** An agreement can explain coordination while leaving execution unexplained. The tax example reaches forward across several chapters. Treating V as the immediate answer to the tax question would misread the sequence.

**Transfer.** For each consequential decision, locate the information available then, the parties' stated expectations, their powers, the action actually taken and the physical result. A meeting record can establish agreement. Trace authorisation, expenditure and operation separately. If the actor could already act alone, look elsewhere for the delay.

### Games · John F. Nash Jr., 1950

[Non-Cooperative Games, Princeton doctoral dissertation in mathematics](https://library.princeton.edu/sites/g/files/toruqf6021/files/documents/Non-Cooperative_Games_Nash.pdf). Use the thesis scan, including the abstract and contents, distinct from the later journal article.

**Text.** The abstract distinguishes the scope of the game from the mathematical result. Sections 2–3 define terms and address existence. After a three-person poker example (§8), §9 (p. 21) asks how the concepts connect with observation and considers a population interpretation. Section 10 (pp. 25–26) turns to modelling negotiations in cooperative games.

**Reading.** The result can be complete on its own terms while the interpretation still needs assumptions. The application raises a fresh modelling problem.

**Transfer.** Write separately what exists under the assumptions, what observable pattern an interpretation predicts and what evidence would distinguish it from another interpretation. In a purely formal thesis, test the logic by changing an assumption. In an empirical thesis, an illustration alone leaves the observed behaviour unresolved.

### Commons · Elinor Ostrom, 1990

[Governing the Commons, Cambridge](https://www.cambridge.org/core/books/governing-the-commons/A8BB63BC4A1433A50A3FB92EDBBB97D5) in a library copy. Locate by chapter across editions.

**Text.** The preface traces the original basin study and credits William Blomquist's later investigation of what survived. Chapter 1 sets out models of collective action. After enduring arrangements in 3, chapter 4 compares negotiations in Raymond, West and Central Basins. Chapter 5 ends with arrangements that solve immediate problems yet may prove fragile. Chapter 6 opens by revisiting the models of chapter 1 and specifying the scale and dependence of the cases.

**Reading.** The earlier thesis asks how people built arrangements. In the book the case helps compare how rules change and whether they endure. Later observation supplies information the original account could not contain. A fragile case separates present performance from survival.

**Transfer.** Bring back the opening case with a later observation or a comparison that changes its evidentiary role. Show a reader who accepts every successful case why a failure or an intermediate case narrows the claim. If all cases fit equally well, identify the missing comparison.

### Consent · James M. Buchanan and Gordon Tullock, 1962

[The Calculus of Consent, collected works vol. 3, Liberty Fund](https://files.libertyfund.org/files/1063/Buchanan_0102-03_EBk_v6.0.pdf) · [chapter 20](https://www.econlib.org/library/Buchanan/buchCv3.html?chapter_num=21). Retain both authors in attribution.

**Text.** Chapter 3 develops collective choice from individual decisions. Chapter 6 introduces two costs of choosing rules. Chapter 7 examines unanimity. Chapter 8 explicitly picks up the cost of organising a decision. Chapter 20 reopens the assumptions about motivation, information and rationality that limit the account.

**Reading.** A rule attractive for protecting dissenters can be costly to implement. The earlier chapter supplies a reason to take the rule seriously before the second consideration changes the choice.

**Transfer.** Hold the decision and population fixed. Show which harm a proposed remedy reduces, who bears the new cost and under what conditions the ranking reverses. Check whether both costs are observed on comparable terms before claiming an optimum.

## Apply the readings to the actual chapters

Keep a short comparison alongside the private long-form record. For each major transition write down the following in the working language. Reuse an existing comparison when the same move recurs.

1. **Source.** Name the edition, passage and action in the source. Separate your interpretation from the author's statements. Identify one difference that makes literal imitation unsafe.
2. **Manuscript.** Locate the last supported finding, the two live explanations and the next observation or proof that separates them. Cite both sides of the transition. A proposed link stays a proposal until the author writes it and the evidence supports it.
3. **Consequence.** Re-read the earlier result after the later one. State which part changes and what would be lost on deleting the chapter. If chapters can trade places, examine whether they are parallel comparisons belonging under one question.
4. **Return.** For a thesis, identify the defence claim, its indispensable premises and the strongest surviving objection. For a book, restate the opening judgment, give the difficult case and show what the reader would now judge differently in a fresh case. Report the first unresolved link and the evidence needed.

**Worked transfer, hypothetical.** A trading network recovers sales while suppliers change. Temporary substitution and durable commitment both predict this. Compare buyers who regain a feasible old offer under similar delivered prices, financing and service. Observe renewal, switching and the history of dedicated investment. Compare against buyers with little such investment and investigate prior differences in expected demand. If both groups switch back alike, narrow the investment claim. If no old offer became feasible, the test is still open. A dated forecast or minutes can document an expectation. Sales alone cannot. A persistent share under continuing restrictions cannot date a point of no return.

**Maintain the examples.** Add a case only after checking the opening, an actual transition and the return or final application in the relevant edition. A catalogue or abstract alone is a lead. Preserve locators, coauthors, evidence limits and one failed transfer. Keep extracts out of the manuscript evidence fields. Recheck the primary text before quoting. The existing [Keynes reading](long-form.md#a-real-book) remains an independent comparison.
