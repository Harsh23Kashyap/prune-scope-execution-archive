# Prune Scope — prospective finite constraint-transfer study

## Source and purpose

Source: Zaniolo, Yang, Interlandi, Das, Shkapsky and Condie, *Fixpoint Semantics and Optimization of Recursive Datalog Programs with Aggregates*, arXiv:1707.05681v2 (20 actual PDF pages, 2017). Definition 1 requires gamma(T(I)) = gamma(T(gamma(I))) for **every** interpretation I, not just states observed from one seed. The 2018 ICLP extended abstract, DOI10.4230/OASIcs.ICLP.2018.9, supplies the related bill-of-materials example and templates. Both sources were read completely before this protocol; important equations, programs and experiment figures were visually checked.

The proposed application is a small constraint-transfer inspector: exhibit what pruning loses, compare a universal finite certificate with a run-only check, and export the exact interpretation witnessing a failure. It will not certify arbitrary Datalog, reproduce DeALS performance or infer a practical optimizer speedup.

## Primary authored family

The entire finite universe is p(group,cost), group in {A,B}, cost in {0,1,2}: six atoms and 64 interpretations. Sets have no duplicate tuples. Bit position = group_index*3+cost. Each program has a single shared partial unary map f:{0,1,2}->{disabled,0,1,2}, all 64 maps in lexicographic product order; a directed edge subset over (A,A),(A,B),(B,A),(B,B), all 16 masks; one of three exact exit-fact templates E: empty, {A0}, {A0,B2}; and per-group min or max gamma. Thus 64*16*3*2 = **6,144 primary programs**.

T(I) = E union {p(v,f(c)): p(u,c) in I, edge(u,v), f(c) enabled}. This is a finite positive immediate-consequence operator with explicit closed-domain tables, not an implicit truncation of unbounded arithmetic. It does not unconditionally union I. The same map on all edges and fixed two-group schema are material restrictions.

For every program, record gamma(T(I)) and gamma(T(gamma(I))) for all 64 interpretations. Equality for all interpretations is the conventional exact finite reference. All comparisons use exact integers/sets, no tolerances.

## Two candidate bases and hypotheses

Pair basis: all two-atom interpretations whose atoms have the same group, three unordered cost pairs per group, **six** states. Hypothesis: its decision agrees with the full finite reference on every primary program.

Reason to test the restricted basis: if pruning removes a source atom x whose one-step image affects the final extremum, keep x and the more-extreme retained atom y from the same source group. Because this unary T distributes over union apart from its fixed E, the pair {x,y} should retain a witness. This is an informal scope-specific argument, not a new general theorem or machine-checked proof.

Contextual basis: those six pairs plus all interpretations formed by one same-group pair and one atom from the other group, **18** additional triples, **24** states total. Hypothesis: also agrees with the full reference on primary programs. Count all six/24 checks without early exit. Record subset/check budgets, not a wall-clock speedup: the audit still enumerates all 64 states. An exhaustive conventional checker remains the strongest control; candidate accuracy cannot exceed it.

## Registered nonlinear scope controls

All 64 partial maps, three trigger costs, two target groups, three E templates and two extrema: **2,304 binary-join programs**. T(I) = E union {p(target,f(x)): p(A,x) in I, p(B,y) in I, y=trigger, f(x) enabled}. The body now has two recursive atoms. Use the same six/24 bases without modification. Hypothesis: pair-only checks can miss failures requiring a context atom, while the contextual basis reduces such misses. No post-outcome expansion, new basis or new primary endpoint. Any contextual errors stay visible.

Both cohorts together: **8,448 programs / 540,672 universal interpretation checks**. Report cohort-specific valid/invalid decisions, pair/contextual false-safe and false-unsafe counts, minimal witnesses ordered by (cardinality, numeric mask), and witness-size distributions. No sampling, p-values or population inference.

## Reachable-run diagnostic

Independently follow both T and gamma-after-T from the empty interpretation. Stop at a fixed point or first repeated mask, recording the whole sequence and terminal condition; at most64 distinct states exist. Test the PreM equation on each **unpruned reachable** interpretation. Report programs where this restricted check misses a universal failure. A passed run-only check is never labelled a certificate for the full universe. Do not treat a repeated cycle as convergence. This is a descriptive secondary diagnostic, not a substitute for the primary reference.

## Source-bound semantic reproductions

1. Examples7/8: all729 ordered four-node DAGs, each potential forward edge absent or weight1/2, with each of the four sources: **2,916 cases**. Implement the literal exit arcs and strict positive-extension guard. Compare all-path-cost stratified minima with min-in-recursion and an independently implemented conventional shortest-path reference. Save actual candidate derivation/retention counts and rounds. Do not infer DeALS/JVM/runtime performance, reproduce its benchmark timings, or add source distance zero when the source program does not derive it.
2. AppendixC Example11: implement the **printed** guard J<=10, J!=5, J1=J+2 and fixed facts2/5. The printed program permits12 although its prose stops at10. Save this source-transcription discrepancy explicitly, with no silent guard correction. A separately labelled J<10 authored variant matches the prose boundary. Both should retain the point that max-pushing can fail. This observation is not an author-confirmed erratum or the research novelty.

## Validation and fidelity

Commit this protocol and INPUT_SPEC before implementing or executing the registered cohorts. Preflight only on a separate four-cost calibration universe and the explicitly identified source fixture; do not inspect registered-grid outputs. Commit implementation before the first collector. Refuse to overwrite output directories. Do not inspect partial outcomes while a collector runs.

An independent checker imports neither model nor collector. Recreate every catalog entry and all 64 direct set-valued comparisons; compare every packed result, basis decision, reachable trace, minimal witness and reported summary. Recompute the source DAG cohort independently and inspect source fixture traces. Check packed file lengths/hashes and terminal receipts. Repeat the full collection in a new directory and require exact-byte equality. Seal protocol/spec/model/collector/checker/first results after validation; subsequent UI work must not alter them. Preserve first failures and uncertainties.

## Application and limits

The application should lead with an actual failure witness and the lost consequence, show the two operator pipelines as labelled SVG, let a reviewer choose among all saved programs/interpretations and exact method decisions, and retain source fixture views. Make the six-state scope and stronger conventional reference visible. Save notes/export a data-bound review, reject failed/checksum-mismatched data, support keyboard and responsive use. Dynamic values are not editable prose. Do not claim source performance, real compiler integration, novelty of pair testing, arbitrary joins, count/sum support, unbounded domains, distributed execution or a formal proof.

Paper PDFs and private intake/outreach stay outside the curated public repository. Keep scholarly attribution, licenses and the printed/prose discrepancy. No Gmail access and no outreach sends.
