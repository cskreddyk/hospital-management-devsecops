"""Check structure only. Run from the root with PyYAML installed."""
import yaml,json,ast,subprocess
from pathlib import Path
p=Path
files=list(p('.').rglob('*.yaml'))
for file in files:
    content=file.read_text().replace('{{ .Values.image | quote }}','hms:local').replace('{{ .Release.Revision }}','1')
    for o in yaml.safe_load_all(content):assert isinstance(o,dict),file
for file in p('.').rglob('*.py'):ast.parse(file.read_text())
for file in p('.').rglob('*.sh'):subprocess.run(['bash','-n',str(file)],check=True)
json.loads(p('web/package.json').read_text())
resources=list(yaml.safe_load_all(p('k8s/base/resources.yaml').read_text()))
services=yaml.safe_load(p('compose.yaml').read_text())['services']
workloads={x['metadata']['name']:x['spec']['template'] for x in resources if x['kind'] in ['Deployment','StatefulSet','Job']}
assert set(services)==set(workloads)
for x in resources:
    if x['kind']=='Service':
        t=workloads[x['metadata']['name']]
        assert x['spec']['selector']==t['metadata']['labels']
        assert x['spec']['ports'][0]['targetPort']==t['spec']['containers'][0]['ports'][0]['containerPort']
for name,w in workloads.items():
    assert not w['spec']['automountServiceAccountToken']
    for env in w['spec']['containers'][0]['env']:
        if 'valueFrom' in env: assert env['valueFrom']['secretKeyRef']['key'] in p('scripts/init.py').read_text()
print(len(files),'YAML files,',len(resources),'base objects,',len(workloads),'matching workloads. Structural checks passed.')
