"""Verify external review attestations for a specific commit, without running external scanners."""
import json,os,subprocess
from pathlib import Path
commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
evidence=json.loads(Path(os.environ['HMS_EVIDENCE']).read_text())
if evidence.get('revision')!=commit:raise SystemExit('Review revision mismatch')
for name in ['Gitleaks','Checkov','Trivy','OWASP ZAP']:
    if evidence.get(name)!='approved':raise SystemExit('Missing approval: '+name)
print('All external review decisions recorded.')
