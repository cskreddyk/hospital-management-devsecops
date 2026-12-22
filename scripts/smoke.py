from urllib.request import urlopen, Request
from pathlib import Path
import json, time,os
key=os.environ.get('STAFF_KEY') or dict(x.split('=',1) for x in Path('.env').read_text().splitlines())['STAFF_KEY']
def call(path,data=None):
    req=Request('http://127.0.0.1:8080/api/'+path,data=json.dumps(data).encode() if data else None,headers={'X-Staff-Key':key,'Content-Type':'application/json'})
    with urlopen(req,timeout=20) as r:return json.load(r)
assert call('patients')
assert call('doctors')
r=call('appointments',{'title':'Demo appointment','detail':'Synthetic smoke test'})
assert r['queued'],r
for i in range(15):
    if any(x['detail']==r['id'] for x in call('notifications')):break
    time.sleep(1)
else:raise SystemExit('Booking saved, notification not received')
print('Directory, booking and notification checks passed.')
