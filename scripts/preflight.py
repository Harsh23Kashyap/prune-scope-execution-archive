"""Only a separate four-cost calibration universe and registered source fixture."""
from pathlib import Path
import json
from model import gamma, unary_image, source_counterexample
assert gamma(26, 'max', costs=4) == 24
assert gamma(26, 'min', costs=4) == 18
mapping = [0, 2, 1, None]
i = (1 << 1) | (1 << 3)
left = gamma(unary_image(i, mapping, 2, costs=4), 'max', costs=4)
right = gamma(unary_image(gamma(i, 'max', costs=4), mapping, 2, costs=4), 'max', costs=4)
assert (left, right) == (64, 0)
a = source_counterexample(True)
b = source_counterexample(False)
assert (a['full_final_max'], a['pushed_final_max']) == (12, 5)
assert (b['full_final_max'], b['pushed_final_max']) == (10, 5)
report = {'passed': True, 'registered_grid_outcomes_inspected': False,
          'calibration_cost_count': 4, 'left': left, 'right': right,
          'printed_source_fixture': a, 'prose_matching_authored_variant': b}
Path('PREFLIGHT.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
