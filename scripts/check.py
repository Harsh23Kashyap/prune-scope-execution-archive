"""Independent direct-set audit of every finite interpretation; no model imports."""
from pathlib import Path
from itertools import product, combinations
from collections import Counter
import hashlib, json, struct, sys
R = Path(__file__).resolve().parents[1]
O = Path(sys.argv[1])
if not O.is_absolute():
    O = R / O
spec = json.loads((R / 'INPUT_SPEC.json').read_text())
programs = json.loads((O / 'programs.json').read_text())
packed = (O / 'outcomes.bin').read_bytes()
assert len(programs) == 8448 and len(packed) == 8448 * 64 * 2
atoms = [(g, c) for g in range(2) for c in range(3)]
interpretations = [{atom for bit, atom in enumerate(atoms) if i & (1 << bit)} for i in range(64)]


def encode(relation):
    return sum(1 << atoms.index(atom) for atom in relation)


def reduce_set(relation, mode):
    result = set()
    for group in range(2):
        costs = [c for g, c in relation if g == group]
        if costs:
            result.add((group, min(costs) if mode == 'min' else max(costs)))
    return result


order = lambda i: (len(interpretations[i]), i)
pairs = sorted([i for i, rel in enumerate(interpretations)
                if len(rel) == 2 and len({g for g, c in rel}) == 1], key=order)
contextual = sorted([i for i, rel in enumerate(interpretations)
                     if i in pairs or len(rel) == 3 and
                     sorted(sum(g == group for g, c in rel) for group in range(2)) == [1, 2]], key=order)
assert len(pairs) == 6 and len(contextual) == 24


def expected_catalog():
    maps = list(product([None, 0, 1, 2], repeat=3))
    index = 0
    for map_id, mapping in enumerate(maps):
        for edges in range(16):
            for seed in [0, 1, 33]:
                for mode in ['min', 'max']:
                    index += 1
                    yield {'id': f'unary-{index:05d}', 'cohort': 'unary',
                           'mapping_id': map_id, 'mapping': list(mapping),
                           'edges': edges, 'seed': seed, 'mode': mode}
    index = 0
    for map_id, mapping in enumerate(maps):
        for trigger in range(3):
            for target in range(2):
                for seed in [0, 1, 33]:
                    for mode in ['min', 'max']:
                        index += 1
                        yield {'id': f'join-{index:05d}', 'cohort': 'binary_join',
                               'mapping_id': map_id, 'mapping': list(mapping),
                               'trigger': trigger, 'target': target,
                               'seed': seed, 'mode': mode}


def orbit(table):
    trace, previous = [0], {0: 0}
    while True:
        nxt = table[trace[-1]]
        trace.append(nxt)
        if nxt in previous:
            return {'states': trace, 'terminal': 'fixed_point' if trace[-2] == nxt else 'cycle',
                    'repeat_from': previous[nxt]}
        previous[nxt] = len(trace) - 1
        assert len(previous) <= 64


checks = 0
for index, expected in enumerate(expected_catalog()):
    row = programs[index]
    for key, value in expected.items():
        assert row[key] == value, (index, key)
    mapping, mode = expected['mapping'], expected['mode']
    base = interpretations[expected['seed']]
    edge_list = [(u, v) for bit, (u, v) in enumerate(product(range(2), repeat=2))
                 if expected.get('edges', 0) & (1 << bit)]

    def T(relation):
        result = set(base)
        if expected['cohort'] == 'unary':
            for group, cost in relation:
                if mapping[cost] is not None:
                    result.update((v, mapping[cost]) for u, v in edge_list if u == group)
        else:
            for left_group, left_cost in relation:
                for right_group, right_cost in relation:
                    if left_group == 0 and right_group == 1 and right_cost == expected['trigger'] and mapping[left_cost] is not None:
                        result.add((expected['target'], mapping[left_cost]))
        return result

    left, right, T_table = [], [], []
    for interpretation in interpretations:
        raw = T(interpretation)
        T_table.append(encode(raw))
        left.append(encode(reduce_set(raw, mode)))
        right.append(encode(reduce_set(T(reduce_set(interpretation, mode)), mode)))
        checks += 1
    assert struct.unpack_from('<64H', packed, index * 128) == tuple(a + 64 * b for a, b in zip(left, right)), row['id']
    failing = sorted([i for i in range(64) if left[i] != right[i]], key=order)
    original_trace = orbit(T_table)
    constrained_trace = orbit([encode(reduce_set(interpretations[i], mode)) for i in T_table])
    assert original_trace['terminal'] == 'fixed_point'
    reachable = [i for i in original_trace['states'] if left[i] != right[i]]
    expected.update({'valid_for_all64': not failing, 'failing_interpretations': len(failing),
                     'minimal_witness': failing[0] if failing else None,
                     'minimal_witness_size': len(interpretations[failing[0]]) if failing else None,
                     'reference_checks_evaluated': 64, 'pair_checks_evaluated': 6,
                     'contextual_checks_evaluated': 24,
                     'pair_pass': not any(left[i] != right[i] for i in pairs),
                     'contextual_pass': not any(left[i] != right[i] for i in contextual),
                     'pair_witness': next((i for i in pairs if left[i] != right[i]), None),
                     'contextual_witness': next((i for i in contextual if left[i] != right[i]), None),
                     'unpruned_trace': original_trace, 'pruned_trace': constrained_trace,
                     'reachable_only_pass': not reachable,
                     'reachable_witness': reachable[0] if reachable else None,
                     'final_projection_equal': encode(reduce_set(interpretations[original_trace['states'][-1]], mode)) == constrained_trace['states'][-1]
                        if constrained_trace['terminal'] == 'fixed_point' else None})
    assert row == expected, row['id']

source_cases = json.loads((O / 'source_cases.json').read_text())
assert len(source_cases) == 2916
forward_edges = list(combinations(range(4), 2))
for graph_id, weights in enumerate(product([None, 1, 2], repeat=6)):
    edges = [[u, v, w] for (u, v), w in zip(forward_edges, weights) if w is not None]
    for source in range(4):
        row = source_cases[graph_id * 4 + source]
        assert row['id'] == f'dag-{graph_id:03d}-source-{source}'
        assert row['graph_id'] == graph_id and row['edges'] == edges and row['source'] == source
        path_records = []

        def visit(node, cost, hops):
            for u, v, weight in edges:
                if u == node:
                    path_records.append((hops + 1, v, cost + weight))
                    visit(v, cost + weight, hops + 1)

        visit(source, 0, 0)
        for field, prune in [('all_paths', False), ('pushed_min', True)]:
            previous = set()
            trace = []
            candidates = 0
            for hop_limit in range(1, 5):
                candidates += sum(u == source for u, v, w in edges)
                candidates += sum(u == node for node, cost in previous for u, v, w in edges)
                values = {(v, cost) for hops, v, cost in path_records if hops <= hop_limit}
                if prune:
                    values = {(v, min(c for x, c in values if x == v)) for v, cost in values}
                trace.append([list(x) for x in sorted(values)])
                if values == previous:
                    break
                previous = values
            expected = {'trace': trace, 'rounds_including_stable': len(trace),
                        'candidate_derivations_including_repeats': candidates,
                        'retained_final': len(values), 'result': trace[-1]}
            assert row[field] == expected, (row['id'], field)
        distance = [[0 if u == v else 10**9 for v in range(4)] for u in range(4)]
        for u, v, w in edges:
            distance[u][v] = w
        for k in range(4):
            for u in range(4):
                for v in range(4):
                    distance[u][v] = min(distance[u][v], distance[u][k] + distance[k][v])
        answer = [[v, distance[source][v]] for v in range(4) if v != source and distance[source][v] < 10**9]
        assert row['stratified_min'] == row['pushed_min']['result'] == row['conventional_shortest_paths'] == answer
        assert row['all_agree'] is True

fixtures = json.loads((O / 'source_counterexamples.json').read_text())
for inclusive, row in zip([True, False], fixtures):
    traces = []
    for push in [False, True]:
        current, trace = set(), []
        while True:
            nxt = {2, 5}
            for value in current:
                if value != 5 and (value <= 10 if inclusive else value < 10):
                    nxt.add(value + 2)
            if push:
                nxt = {max(nxt)}
            trace.append(sorted(nxt))
            if current == nxt:
                break
            current = nxt
        traces.append(trace)
    assert row == {'printed_guard_inclusive': inclusive, 'full_trace': traces[0], 'pushed_trace': traces[1],
                   'full_final_max': 12 if inclusive else 10, 'pushed_final_max': 5,
                   'scope': 'Printed source guard' if inclusive else 'Authored strict-boundary variant matching prose'}

summary = {'programs': len(programs), 'universal_interpretation_checks': checks,
           'pair_basis_comparisons': len(programs) * 6, 'contextual_basis_comparisons': len(programs) * 24,
           'source_dag_cases': len(source_cases), 'source_dag_disagreements': 0,
           'source_naive_candidate_derivations': sum(c['all_paths']['candidate_derivations_including_repeats'] for c in source_cases),
           'source_pruned_candidate_derivations': sum(c['pushed_min']['candidate_derivations_including_repeats'] for c in source_cases),
           'cohorts': {}}
for cohort in ['unary', 'binary_join']:
    rows = [p for p in programs if p['cohort'] == cohort]
    summary['cohorts'][cohort] = {
        'programs': len(rows), 'valid': sum(p['valid_for_all64'] for p in rows),
        'invalid': sum(not p['valid_for_all64'] for p in rows),
        'pair_false_safe': sum(p['pair_pass'] and not p['valid_for_all64'] for p in rows),
        'pair_false_unsafe': sum(not p['pair_pass'] and p['valid_for_all64'] for p in rows),
        'contextual_false_safe': sum(p['contextual_pass'] and not p['valid_for_all64'] for p in rows),
        'contextual_false_unsafe': sum(not p['contextual_pass'] and p['valid_for_all64'] for p in rows),
        'reachable_only_false_safe': sum(p['reachable_only_pass'] and not p['valid_for_all64'] for p in rows),
        'pruned_cycles': sum(p['pruned_trace']['terminal'] == 'cycle' for p in rows),
        'fixed_point_projection_disagreements': sum(p['final_projection_equal'] is False for p in rows),
        'minimal_witness_sizes': dict(sorted(Counter(str(p['minimal_witness_size']) for p in rows if not p['valid_for_all64']).items()))}
assert summary == json.loads((O / 'summary.json').read_text())
terminal = json.loads((O / 'TERMINAL.json').read_text())
assert terminal['complete'] is True
assert set(terminal['files']) == {'programs.json', 'outcomes.bin', 'source_cases.json', 'source_counterexamples.json', 'summary.json'}
for name, digest in terminal['files'].items():
    assert hashlib.sha256((O / name).read_bytes()).hexdigest() == digest, name
print(json.dumps({'passed': True, 'independent_no_model_imports': True,
                  'programs_checked': len(programs), 'interpretations_checked': checks,
                  'source_dag_cases_checked': len(source_cases), 'packed_outcomes_checked': checks,
                  'all_summary_fields_recomputed': True}, indent=2))
