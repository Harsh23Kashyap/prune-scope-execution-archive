"""Project complete saved metadata and packed checks; source cohort loads on demand."""
from pathlib import Path
from itertools import product
import base64, hashlib, json
R = Path(__file__).resolve().parents[1]
O = R / 'analysis/first'
rows = json.loads((O / 'programs.json').read_text())
columns = ['cohort', 'map_id', 'edge_mask_or_trigger', 'target_group', 'seed_mask', 'mode',
           'failures', 'minimal_witness', 'pair_witness', 'contextual_witness',
           'reachable_witness', 'full_trace', 'pruned_trace', 'final_projection_equal']
projected = [[0 if r['cohort'] == 'unary' else 1, r['mapping_id'], r.get('edges', r.get('trigger')),
              r.get('target'), r['seed'], 0 if r['mode'] == 'min' else 1,
              r['failing_interpretations'], r['minimal_witness'], r['pair_witness'],
              r['contextual_witness'], r['reachable_witness'], r['unpruned_trace'],
              r['pruned_trace'], r['final_projection_equal']] for r in rows]
source = (O / 'source_cases.json').read_bytes()
(R / 'site/source.json').write_bytes(source)
examples = {}
for name, predicate in [
    ('unary_failure', lambda r: r['cohort'] == 'unary' and r['mode'] == 'min' and r['final_projection_equal'] is False),
    ('join_context', lambda r: r['cohort'] == 'binary_join' and r['mode'] == 'max' and r['pair_pass'] and not r['valid_for_all64'] and r['seed'] == 0),
    ('run_scope', lambda r: r['seed'] != 0 and r['reachable_only_pass'] and not r['valid_for_all64'])]:
    i = next(i for i, row in enumerate(rows) if predicate(row))
    examples[name] = {'index': i, 'id': rows[i]['id'], 'witness': rows[i]['minimal_witness']}
doc = {'schema': 1, 'config': json.loads((R / 'INPUT_SPEC.json').read_text()),
       'columns': columns, 'maps': [list(x) for x in product([None, 0, 1, 2], repeat=3)],
       'programs': projected,
       'packed_outcomes_base64': base64.b64encode((O / 'outcomes.bin').read_bytes()).decode(),
       'summary': json.loads((O / 'summary.json').read_text()),
       'source_counterexamples': json.loads((O / 'source_counterexamples.json').read_text()),
       'source_file': {'path': 'source.json', 'bytes': len(source), 'sha256': hashlib.sha256(source).hexdigest()},
       'presentation_examples': examples,
       'example_selection_scope': 'Chosen for interface explanation after completed analysis, not a new scientific endpoint.'}
raw = (json.dumps(doc, separators=(',', ':'), allow_nan=False) + '\n').encode()
(R / 'site/data.json').write_bytes(raw)
(R / 'site/data.sha256').write_text(hashlib.sha256(raw).hexdigest() + '\n')
print('Projected', len(raw), 'main bytes;', len(source), 'lazy source bytes')
