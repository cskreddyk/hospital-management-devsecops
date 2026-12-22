import os,secrets
with open(os.open('.env',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'w') as f:
    for k in ('STAFF_KEY','DB_PASS','CACHE_PASS','MQ_PASS'):
        print(k+'='+secrets.token_hex(24),file=f)
print('Created .env. Open it locally for STAFF_KEY. Never commit or share it.')
