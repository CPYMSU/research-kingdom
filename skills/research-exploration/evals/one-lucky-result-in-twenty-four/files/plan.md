# Plan, frozen on 3 March before any result (invented)

We compute 24 pairs of an outcome and an explanatory variable. Each pair has 240 monthly observations.

A pair is kept only if all three conditions hold:

1. p is below 0.01, because 24 pairs are tried;
2. the coefficient has the same sign in both halves of the sample;
3. next month's value of the explanatory variable has no effect (placebo p above 0.10).

At most two pairs can be kept. Keeping none is an acceptable result.
