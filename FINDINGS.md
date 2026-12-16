# Prune Scope findings

## What the finite census establishes

The frozen study contains 8,448 authored programs over six possible atoms, with all 64 interpretations checked for each program: 540,672 exact PreM-equation comparisons. The independent checker recreated every operator using direct tuple sets, without importing the model or collector, and verified every packed outcome, witness, trace, summary field and terminal hash. A fresh complete local repeat was byte-identical. Thirteen scientific files are sealed.

| Cohort | Programs | Universally valid | Universally invalid | Pair-only false-safe decisions | Contextual false-safe decisions |
|---|---:|---:|---:|---:|---:|
| Unary rule | 6,144 | 2,742 | 3,402 | 0 | 0 |
| Binary join | 2,304 | 834 | 1,470 | 1,470 | 0 |

All invalid unary programs have a two-atom minimal witness. All invalid binary-join programs have a three-atom minimal witness. The six same-group pairs therefore agree with the full reference on the registered unary family, but give a false universal certificate on every invalid binary-join program. The 24-state contextual basis agrees with the full reference on both registered families. Neither method can be more accurate than exhaustive checking; the observed benefit is a smaller decision basis for these finite families, not a better semantic reference.

The pair and contextual budgets are six and 24 interpretation comparisons per program, versus 64 for the full reference. These are logical checking budgets, not measured speedups. The research audit computed all 64 outcomes anyway, then checked the candidate bases. No compiler runtime, parallel performance or practical workload benefit was measured. The contextual result is not a theorem for arbitrary joins or larger domains.

## Reachability is a different scope

A check restricted to the complete unpruned run from the selected exit facts passes despite a universal counterexample in 2,696 unary programs and 1,415 binary-join programs. These are false-safe decisions **relative to a universal PreM claim**, not evidence that all those particular seed runs return wrong answers. A run-specific check can answer a legitimate narrower question. It must not be promoted to a guarantee over unvisited interpretations or future inputs.

The pruned iteration enters a cycle in 552 unary and 54 binary-join programs. Cycles are recorded separately from fixed points. Among programs whose pruned run reaches a fixed point, its final result differs from the projection of the original fixed point in 154 unary and one binary-join program. An invalid universal transfer condition is sufficient to reject this certificate, but does not imply every seed run disagrees.

## Source-bound semantic reproductions

For the paper's shortest-path formulations, the authored cohort covers all 729 ordered four-node DAGs whose potential forward edges are absent or have weight one or two, with each of four sources. All-path-cost stratified minima, pushed minima and the conventional shortest-path reference agree on all 2,916 cases. The independent checker also enumerated paths and recomputed a Floyd–Warshall reference. Across the cohort, the naive implementations generated 11,282 all-path and 8,296 pushed-min candidate derivations, including repeated proposals and the final stable round. These operation counts are specific to our small naive evaluators; they do not reproduce DeALS plans, timings, seminaive performance or the paper's large datasets.

A transcription check of Appendix C Example 11 keeps the printed guard J<=10, J!=5, J1=J+2. Its literal closure includes 12, whereas the adjacent prose stops at 10. The max-pushed version stops at five in either case. A separately labelled authored J<10 variant matches the prose boundary and ends at ten. Both preserve the source's known point that this max constraint cannot be pushed. This is a version-specific source note, not an author-confirmed erratum or the claimed contribution.

## Contribution and limits

The contribution is a prospective finite comparison and an inspectable application of witness scope: show the lost fact, the two operator pipelines, the restricted certificate and the stronger exhaustive reference. It can help someone review a proposed rewrite within the published finite grammar. The pair-witness intuition is restricted to unary union-preserving operators; novelty of this testing idea is not claimed.

The costs are three closed-domain values, maps are explicit partial lookup tables, there are only two groups, and the same unary map is shared on all selected edges. The nonlinear family uses a specific two-atom body and trigger. None of this certifies arbitrary Datalog, unbounded arithmetic, other aggregates, arbitrary joins, real compilers or distributed executions. The paper's proofs, DeALS implementation, count/sum examples and large-graph performance were read but not reproduced. No outreach has been sent.
