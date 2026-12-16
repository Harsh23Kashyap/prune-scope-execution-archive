"""Independently expand every application row back to its complete scientific record."""
from pathlib import Path
from itertools import product
import base64, hashlib, json
R = Path(__file__).resolve().parents[1]
raw = (R / 'site/data.json').read_bytes()
d = json.loads(raw)
source = json.loads((R / 'analysis/first/programs.json').read_text())
assert len(d['programs']) == len(source) == 8448
assert d['config'] == json.loads((R / 'INPUT_SPEC.json').read_text())
assert d['maps'] == [list(x) for x in product([None, 0, 1, 2], repeat=3)]
assert d['columns'] == ['cohort', 'map_id', 'edge_mask_or_trigger', 'target_group', 'seed_mask', 'mode',
                        'failures', 'minimal_witness', 'pair_witness', 'contextual_witness',
                        'reachable_witness', 'full_trace', 'pruned_trace', 'final_projection_equal']
for index, (v, expected) in enumerate(zip(d['programs'], source)):
    cohort = 'unary' if v[0] == 0 else 'binary_join'
    number = index + 1 if cohort == 'unary' else index - 6144 + 1
    restored = {'id': ('unary-' if cohort == 'unary' else 'join-') + f'{number:05d}',
                'cohort': cohort, 'mapping_id': v[1], 'mapping': d['maps'][v[1]],
                'seed': v[4], 'mode': 'min' if v[5] == 0 else 'max',
                'valid_for_all64': v[6] == 0, 'failing_interpretations': v[6],
                'minimal_witness': v[7], 'minimal_witness_size': v[7].bit_count() if v[7] is not None else None,
                'reference_checks_evaluated': 64, 'pair_checks_evaluated': 6, 'contextual_checks_evaluated': 24,
                'pair_pass': v[8] is None, 'contextual_pass': v[9] is None,
                'pair_witness': v[8], 'contextual_witness': v[9],
                'unpruned_trace': v[11], 'pruned_trace': v[12],
                'reachable_only_pass': v[10] is None, 'reachable_witness': v[10],
                'final_projection_equal': v[13]}
    if cohort == 'unary':
        assert v[3] is None
        restored['edges'] = v[2]
    else:
        restored.update({'trigger': v[2], 'target': v[3]})
    assert restored == expected, expected['id']
assert base64.b64decode(d['packed_outcomes_base64'], validate=True) == (R / 'analysis/first/outcomes.bin').read_bytes()
assert d['summary'] == json.loads((R / 'analysis/first/summary.json').read_text())
assert d['source_counterexamples'] == json.loads((R / 'analysis/first/source_counterexamples.json').read_text())
source_bytes = (R / 'site/source.json').read_bytes()
assert source_bytes == (R / 'analysis/first/source_cases.json').read_bytes()
assert d['source_file'] == {'path': 'source.json', 'bytes': len(source_bytes), 'sha256': hashlib.sha256(source_bytes).hexdigest()}
for example in d['presentation_examples'].values():
    row = source[example['index']]
    assert example['id'] == row['id'] and example['witness'] == row['minimal_witness']
sha = hashlib.sha256(raw).hexdigest()
assert (R / 'site/data.sha256').read_text().strip() == sha
seals = json.loads((R / 'SCIENTIFIC_SEALS.json').read_text())
assert len(seals) == 13
for name, digest in seals.items():
    assert hashlib.sha256((R / name).read_bytes()).hexdigest() == digest, name
print(json.dumps({'passed': True, 'complete_program_metadata_rows_restored': len(source),
                  'packed_interpretation_outcomes_source_equal': 540672,
                  'complete_lazy_source_cases': 2916, 'scientific_seals_unchanged': len(seals),
                  'data_sha256': sha}, indent=2))
if (R/'site/index.html').exists():
    app=hashlib.sha256((R/'site/app.mjs').read_bytes()).hexdigest()[:12]
    engine=hashlib.sha256((R/'site/semantics.mjs').read_bytes()).hexdigest()[:12]
    assert f'src="app.mjs?v={app}"' in (R/'site/index.html').read_text()
    assert './semantics.mjs?v='+engine in (R/'site/app.mjs').read_text()
