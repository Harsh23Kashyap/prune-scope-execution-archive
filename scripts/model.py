"""Exact finite immediate-consequence operators; no external engine dependency."""
from itertools import combinations, product
from heapq import heappop, heappush


def gamma(mask, mode, costs=3, groups=2):
    result = 0
    for group in range(groups):
        values = [c for c in range(costs) if mask & (1 << (group * costs + c))]
        if values:
            cost = min(values) if mode == 'min' else max(values)
            result |= 1 << (group * costs + cost)
    return result


def bases(costs=3):
    pairs, triples = [], []
    for group in range(2):
        for first, second in combinations(range(costs), 2):
            pair = (1 << (group * costs + first)) | (1 << (group * costs + second))
            pairs.append(pair)
            for context in range(costs):
                triples.append(pair | (1 << ((1 - group) * costs + context)))
    order = lambda mask: (mask.bit_count(), mask)
    return sorted(pairs, key=order), sorted(set(pairs + triples), key=order)


def unary_image(mask, mapping, edges, costs=3):
    result = 0
    for source in range(2):
        for c in range(costs):
            if not mask & (1 << (source * costs + c)) or mapping[c] is None:
                continue
            for target in range(2):
                if edges & (1 << (source * 2 + target)):
                    result |= 1 << (target * costs + mapping[c])
    return result


def binary_image(mask, mapping, trigger, target):
    if not mask & (1 << (3 + trigger)):
        return 0
    return sum(1 << (target * 3 + v) for v in set(
        mapping[c] for c in range(3) if mask & (1 << c) and mapping[c] is not None))


def trajectory(table):
    states = [0]
    seen = {0: 0}
    while True:
        value = table[states[-1]]
        states.append(value)
        if value in seen:
            return {'states': states,
                    'terminal': 'fixed_point' if states[-1] == states[-2] else 'cycle',
                    'repeat_from': seen[value]}
        seen[value] = len(states) - 1


def catalog():
    maps = list(product([None, 0, 1, 2], repeat=3))
    number = 0
    for mapping_id, mapping in enumerate(maps):
        for edges in range(16):
            image = [unary_image(i, mapping, edges) for i in range(64)]
            for seed in [0, 1, 33]:
                for mode in ['min', 'max']:
                    number += 1
                    yield {'id': f'unary-{number:05d}', 'cohort': 'unary',
                           'mapping_id': mapping_id, 'mapping': list(mapping),
                           'edges': edges, 'seed': seed, 'mode': mode}, image
    number = 0
    for mapping_id, mapping in enumerate(maps):
        for trigger in range(3):
            for target in range(2):
                image = [binary_image(i, mapping, trigger, target) for i in range(64)]
                for seed in [0, 1, 33]:
                    for mode in ['min', 'max']:
                        number += 1
                        yield {'id': f'join-{number:05d}', 'cohort': 'binary_join',
                               'mapping_id': mapping_id, 'mapping': list(mapping),
                               'trigger': trigger, 'target': target,
                               'seed': seed, 'mode': mode}, image


def evaluate(program, image):
    pairs, contextual = bases()
    assert len(pairs) == 6 and len(contextual) == 24
    aggregate = [gamma(i, program['mode']) for i in range(64)]
    table = [i | program['seed'] for i in image]
    left = [aggregate[table[i]] for i in range(64)]
    right = [aggregate[table[aggregate[i]]] for i in range(64)]
    failing = [i for i in range(64) if left[i] != right[i]]
    ordered = sorted(failing, key=lambda i: (i.bit_count(), i))
    full_trace = trajectory(table)
    pruned_trace = trajectory([aggregate[i] for i in table])
    reachable_failures = [i for i in full_trace['states'] if left[i] != right[i]]
    pair_checks = [left[i] == right[i] for i in pairs]
    contextual_checks = [left[i] == right[i] for i in contextual]
    row = dict(program)
    row.update({'valid_for_all64': not failing, 'failing_interpretations': len(failing),
                'minimal_witness': ordered[0] if ordered else None,
                'minimal_witness_size': ordered[0].bit_count() if ordered else None,
                'reference_checks_evaluated': 64, 'pair_checks_evaluated': len(pair_checks),
                'contextual_checks_evaluated': len(contextual_checks),
                'pair_pass': all(pair_checks),
                'contextual_pass': all(contextual_checks),
                'pair_witness': next((i for i in pairs if left[i] != right[i]), None),
                'contextual_witness': next((i for i in contextual if left[i] != right[i]), None),
                'unpruned_trace': full_trace, 'pruned_trace': pruned_trace,
                'reachable_only_pass': not reachable_failures,
                'reachable_witness': reachable_failures[0] if reachable_failures else None,
                'final_projection_equal': aggregate[full_trace['states'][-1]] == pruned_trace['states'][-1]
                    if pruned_trace['terminal'] == 'fixed_point' else None})
    return row, [a | (b << 6) for a, b in zip(left, right)]


def source_dag(edges, source, prune):
    exits = {(v, w) for u, v, w in edges if u == source}
    state = set()
    trace = []
    candidates = 0
    while True:
        proposals = list(exits)
        proposals += [(v, d + w) for u, d in state for x, v, w in edges
                      if x == u and d + w > d]
        candidates += len(proposals)
        nxt = set(proposals)
        if prune:
            best = {}
            for v, d in nxt:
                best[v] = min(d, best.get(v, d))
            nxt = set(best.items())
        trace.append([list(t) for t in sorted(nxt)])
        if nxt == state:
            return {'trace': trace, 'rounds_including_stable': len(trace),
                    'candidate_derivations_including_repeats': candidates,
                    'retained_final': len(nxt), 'result': [list(t) for t in sorted(nxt)]}
        state = nxt


def shortest_paths(edges, source):
    distances = {source: 0}
    heap = [(0, source)]
    while heap:
        d, u = heappop(heap)
        if d != distances[u]:
            continue
        for x, v, w in edges:
            if x == u and d + w < distances.get(v, float('inf')):
                distances[v] = d + w
                heappush(heap, (d + w, v))
    return [[v, d] for v, d in sorted(distances.items()) if v != source]


def source_counterexample(inclusive):
    state = frozenset()
    full = []
    while True:
        nxt = frozenset({2, 5} | {j + 2 for j in state
                                if (j <= 10 if inclusive else j < 10) and j != 5})
        full.append(sorted(nxt))
        if nxt == state:
            break
        state = nxt
    state = frozenset()
    pushed = []
    while True:
        proposed = {2, 5} | {j + 2 for j in state
                             if (j <= 10 if inclusive else j < 10) and j != 5}
        nxt = frozenset({max(proposed)})
        pushed.append(sorted(nxt))
        if nxt == state:
            break
        state = nxt
    return {'printed_guard_inclusive': inclusive, 'full_trace': full,
            'pushed_trace': pushed, 'full_final_max': max(full[-1]),
            'pushed_final_max': max(pushed[-1]),
            'scope': 'Printed source guard' if inclusive else 'Authored strict-boundary variant matching prose'}
