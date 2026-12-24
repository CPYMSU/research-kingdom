# What has to hold for the main claim?

Use this when asked what a paper establishes, how much evidence is enough, whether a new analysis earns space, or why a reviewer remains unconvinced. Apply it in the commissioned scope. For a short question, an answer in the conversation is enough. Reuse existing claim, review and evidence IDs.

## Start with the exact inference

Write the narrowest useful conclusion in one sentence. Name the object, unit, comparison, period or assumptions, and strength of the verb. Separate the stronger conclusion a reader might infer. Keep the author's approved proposition distinct from this reconstruction. A formal [seven-sentence proposition](core-proposition-record.md#seven-sentence-core-proposition) is a way to express the argument. It does not prescribe seven proofs.

Work backwards. Ask **what would have to be true for this sentence to follow?** For each premise, record its locator, evidence or assumption, why it supports the next step, the strongest credible alternative and what would distinguish them. Continue only until every branch ends in checked observations, a derivation, an explicit maintained assumption, or a named gap. Count the longest chain of necessary inferences along a sufficient route. Count parallel prerequisites separately. A shared premise is checked once. Extra estimates on the same observations are dependent checks.

For a [mechanism](mechanism.md), trace events and decisions forward as well. A premise can support an explanation without causing the event. Use separate links for these purposes in a [mind map](mind-map.md).

## How much evidence is enough?

There is no fixed number of layers or regressions. A table lookup may require no intermediate inference. A conditional result needs the assumptions and the steps connecting them to the conclusion. For empirical arguments, test these common transitions where applicable.

| Proposed conclusion | Check that earns the next inference | If it fails |
| --- | --- | --- |
| The measure represents the object | Unit, coverage, denominator, composition, missing cases and validation against the intended construct | Name the observed measure and drop the unobserved interpretation |
| A relationship holds in a stated population | Comparable observations, uncertainty, dependence, influential units and credible alternatives in specification | State which estimate or comparison the evidence supports |
| A mechanism accounts for it | Distinct observable implications, relevant timing, intermediate outcomes and a comparison that can distinguish a rival | Explain the mechanism conditionally or leave it open |
| An intervention will help | Credible counterfactual, affected population, response to the proposed change, costs and relevant conditions | State the information a decision would require |

A mechanism is not a prerequisite for every causal design. A policy recommendation may need evidence beyond the estimated effect. For a proof, trace definitions, lemmas, boundary cases and the step connecting the conclusion to its assumptions. For interpretive work, trace source provenance, contextual meaning and the strongest competing reading.

- **All prerequisites.** Missing one blocks that route. A counterexample to a premise can defeat that argument while leaving the conclusion undecided.
- **Alternative routes.** One sound route can suffice. Explain why it remains valid in light of any conflicting evidence. An inconsistent result about the conclusion itself requires adjudication even when one route passes.
- **Stop or narrow.** If the chain breaks, locate the last supported claim and name the smallest observation or test that could change it. Explicit assumptions yield a conditional conclusion. Missing evidence cannot become an assumption silently. Null results do not establish equivalence.
- **Select by consequence.** Remove each proposed test mentally. If its absence changes the claim, leaves a material objection unanswered or hides contradictory evidence, retain the minimum necessary result in the appropriate place. Record other analyses privately, including unfavorable outcomes. Follow disclosure commitments. Never select a sample, method or time window because its result looks better.

## Return the reasoning to the reader

Lead with what is supported. Show how many dependent steps and parallel requirements this particular claim has, with the decisive evidence and the first unresolved step. Explain what breaks if one premise fails. For a revision, link the affected step to the actual objection and [revision decision](revision-opinions.md). Do not insert a review checklist in the paper.

For a branching or repeatedly revised argument, optionally run `python scripts/claim_support.py MAP.json` on a private map like the [fictional example](../assets/evaluation/claim-support.json). Each `requires` entry is a complete route, with all its IDs necessary. Alternative entries are separate routes. An observation has depth zero. The script reports the structural depth of the shortest proposed route as `required_depth`, including gaps. Its `depth` field reports the shortest route at the best available support level or null when blocked. It also lists alternatives, assumptions, unresolved premises and shared evidence families. Splitting a premise into smaller steps changes this count. It measures the structure of the recorded argument and carries no quality score. It checks the recorded logic, leaving scientific judgments and source verification with the reviewer. Use `--require-supported` only when checking a specific unconditional claim. A structurally valid map can describe an unresolved question.
