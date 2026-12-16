"""Execute the complete registered census once; never overwrite first output."""
from pathlib import Path
from itertools import combinations, product
from collections import Counter
import argparse, hashlib, json, struct
from model import catalog, evaluate, source_dag, shortest_paths, source_counterexample
R = Path(__file__).resolve().parents[1]


def write_json(path, value):
    path.write_text(json.dumps(value, separators=(',', ':'), allow_nan=False) + '\n')


def collect(out):
    out.mkdir(parents=True, exist_ok=False)
    spec = json.loads((R / 'INPUT_SPEC.json').read_text())
    programs, packed = [], bytearray()
    for program, image in catalog():
        row, outcomes = evaluate(program, image)
        programs.append(row)
        packed.extend(struct.pack('<64H', *outcomes))
        if len(programs) % 1024 == 0:
            print('COMPLETED PROGRAMS', len(programs), flush=True)
    assert len(programs) == spec['all_programs']
    write_json(out / 'programs.json', programs)
    (out / 'outcomes.bin').write_bytes(packed)
    source_cases = []
    edges_order = list(combinations(range(4), 2))
    for graph_id, weights in enumerate(product([None, 1, 2], repeat=6)):
        edges = [[u, v, w] for (u, v), w in zip(edges_order, weights) if w is not None]
        for source in range(4):
            full = source_dag(edges, source, False)
            pushed = source_dag(edges, source, True)
            minima = {}
            for target, cost in full['result']:
                minima[target] = min(cost, minima.get(target, cost))
            stratified_result = [list(t) for t in sorted(minima.items())]
            reference = shortest_paths(edges, source)
            source_cases.append({'id': f'dag-{graph_id:03d}-source-{source}',
                                 'graph_id': graph_id, 'edges': edges, 'source': source,
                                 'all_paths': full, 'pushed_min': pushed,
                                 'stratified_min': stratified_result,
                                 'conventional_shortest_paths': reference,
                                 'all_agree': stratified_result == pushed['result'] == reference})
    assert len(source_cases) == spec['source_cases']
    write_json(out / 'source_cases.json', source_cases)
    write_json(out / 'source_counterexamples.json', [source_counterexample(True), source_counterexample(False)])
    summary = {'programs': len(programs), 'universal_interpretation_checks': len(programs) * 64,
               'pair_basis_comparisons': sum(p['pair_checks_evaluated'] for p in programs),
               'contextual_basis_comparisons': sum(p['contextual_checks_evaluated'] for p in programs),
               'source_dag_cases': len(source_cases),
               'source_dag_disagreements': sum(not c['all_agree'] for c in source_cases),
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
    write_json(out / 'summary.json', summary)
    files = ['programs.json', 'outcomes.bin', 'source_cases.json', 'source_counterexamples.json', 'summary.json']
    write_json(out / 'TERMINAL.json', {'complete': True, 'files': {n: hashlib.sha256((out / n).read_bytes()).hexdigest() for n in files}})
    print('COLLECTION TERMINAL', len(programs), len(source_cases), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    collect(parser.parse_args().out)
