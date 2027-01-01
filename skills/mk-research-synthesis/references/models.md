# Cross-study mathematics

Build a symbol table before composing equations. For each variable record meaning, level, measurement time, stock or flow, unit, deflator, transformation, support and error process. Different meanings require different IDs even when symbols coincide. Record explicit aggregation equations for changes of scale. Document objectives, constraints, equilibrium concept, shock timing, unobserved confounders and which parameters are invariant. A reduced form in one design need not survive another policy.

## Executable subset

The local checker accepts one-input affine structural restrictions of kind DERIVED or CONDITIONAL. Each finding represents y at t + lag equal to a + b x at t. A positive multiplicative factor converts a recorded unit to its canonical unit. For input factor u and output factor v, the canonical intercept is v a and slope is v b / u. Bounds are absolute lower and upper slopes. Under composition the new intercept is a2 + b2 a1 and the slope is b2 b1. Lags add on a common clock. The product envelope checks all four endpoint products at each step. It is a sensitivity range, not a joint confidence interval.

Paths in portfolio.json list ordered finding IDs. The checker blocks broken paths, incompatible clocks, samples, periods, designs and regimes, association-only models and instantaneous loops. Unsupported forms stop input validation. Keep them in the qualitative ledger or use a separately verified solver. For a delayed scalar loop with gain g and offset a, |g| < 1 gives contraction and fixed point a/(1-g) under repeated time-invariant conditions. Check initial histories, feasible domain and intervention invariance. A gain outside the contraction region alone does not establish irreversibility.

## Beyond the subset

1. For levels and logs derive the exact transformation and any retransformation correction. Rates, elasticities, odds and percentage points are distinct. Offsets and changing deflators require explicit equations.
2. For simultaneous models derive rank and identification conditions before solving. For states with delays augment the state vector. Check the Jacobian at each equilibrium and distinguish local stability from global return. Compare basins and reverse interventions before reporting hysteresis.
3. For overlapping studies use covariance-aware inference or joint resampling at the common dependence level. With unknown dependence report bounds and assumptions. Never treat products of confidence endpoints as a confidence set.
4. Recover each original model under its restrictions. Test units, sign reversal, zero response, out-of-support states, limiting cases and a numerical counterexample. Verify against a genuinely independent implementation when available. Ask MK Research Compute for authorized estimators and solvers. Keep unsupported cases open.

The example has normalized slopes 0.8, 1 and 0.5. In three quarters the conditional rule is K(t+3) = 25 + 0.4 K(t). The fixed point is 125/3 and the gain range is [0.2048, 0.6912]. No single note implies that return map. Two notes share one witness, one branch changes population and one failed prediction remains. These restrictions are invented for testing. They do not establish a real recovery mechanism.
