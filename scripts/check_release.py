"""Verify saved evidence, complete UI projection, and a fresh exact finite repeat."""
from pathlib import Path
import subprocess,sys,json
R=Path(__file__).resolve().parents[1]
for cmd in [['scripts/check_site.py'],['scripts/check.py','analysis/first'],['scripts/collect.py','--out','analysis/fresh'],['scripts/check.py','analysis/fresh']]:
 subprocess.run([sys.executable,*cmd],cwd=R,check=True)
subprocess.run(['node','scripts/check_frontend.mjs'],cwd=R,check=True)
files=['programs.json','outcomes.bin','source_cases.json','source_counterexamples.json','summary.json','TERMINAL.json']
checks={f:(R/'analysis/first'/f).read_bytes()==(R/'analysis/fresh'/f).read_bytes() for f in files}
(R/'analysis/fresh/EXACT_REPEAT.json').write_text(json.dumps(checks,indent=2)+'\n');assert all(checks.values()),checks
print('Complete fresh finite repeat is byte-identical; independent source and frontend checks pass')
