"""Bind browser module URLs to the exact current application bytes."""
from pathlib import Path
import hashlib,re
R=Path(__file__).resolve().parents[1]
engine=hashlib.sha256((R/'site/semantics.mjs').read_bytes()).hexdigest()[:12]
p=R/'site/app.mjs';s=p.read_text();s=re.sub(r'([\'"])\./semantics\.mjs(?:\?v=[a-f0-9]+)?\1',lambda m:m[1]+'./semantics.mjs?v='+engine+m[1],s);p.write_text(s)
app=hashlib.sha256(p.read_bytes()).hexdigest()[:12]
p=R/'site/index.html';s=p.read_text();s=re.sub(r'src="app\.mjs(?:\?v=[a-f0-9]+)?"','src="app.mjs?v='+app+'"',s);p.write_text(s)
print('Bound application',app,'and semantics',engine)
