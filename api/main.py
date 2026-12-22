"""One process per domain. SQLite is used only by the offline tests."""
import os, secrets, json, sqlite3, time
from contextlib import contextmanager
from fastapi import Request, FastAPI, HTTPException, Header, Depends
from pydantic import BaseModel, Field
from fastapi.staticfiles import StaticFiles
from fastapi.responses import Response
import httpx

role = os.environ['ROLE']
key = os.environ['STAFF_KEY']
domains = ['patients','doctors','appointments','pharmacy','billing','laboratory','records','notifications']
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
seed = {'patients':['Demo Patient A','Demo Patient B'], 'doctors':['Dr Demo • General','Dr Sample • Dental'],
        'pharmacy':['Demo stock • 20 units']}
offline = os.getenv('TEST_DB')
class Entry(BaseModel):
    title: str = Field(min_length=1,max_length=120)
    detail: str = Field(default='',max_length=240)

def staff(x_staff_key:str=Header(default='')):
    if not key or not secrets.compare_digest(key.encode(),x_staff_key.encode()):
        raise HTTPException(401,'Staff key required')

@contextmanager
def db():
    if offline:
        conn=sqlite3.connect(offline)
    else:
        import psycopg
        conn=psycopg.connect(host='postgres',user='hms',dbname='hms',password=os.environ['DB_PASS'],connect_timeout=4)
    try:
        with conn:
            yield conn
    finally:
        conn.close()

def execute(c,q,*args):
    return c.execute(q if offline else q.replace('?','%s'),args)

def init():
    with db() as c:
        c.execute('CREATE TABLE IF NOT EXISTS entries (domain TEXT, id TEXT, title TEXT, detail TEXT, created BIGINT, PRIMARY KEY(domain,id))')
        for domain,items in seed.items():
            for i,t in enumerate(items):
                execute(c,'INSERT INTO entries VALUES (?,?,?,?,?) ON CONFLICT DO NOTHING',domain,str(i),t,'Fictional example',i)

def broker():
    import pika
    return pika.BlockingConnection(pika.ConnectionParameters('rabbitmq',credentials=pika.PlainCredentials('hms',os.environ['MQ_PASS']),socket_timeout=3,blocked_connection_timeout=5))

def cache():
    import redis
    return redis.Redis(host='redis',password=os.environ['CACHE_PASS'],socket_timeout=2,socket_connect_timeout=2)

@app.get('/health')
def health():
    return {'service':role,'ok':True}

@app.get('/ready')
def ready():
    if role!='web':
        with db() as c:
            c.execute('SELECT 1 FROM entries LIMIT 1')
    return health()

@app.get('/items',dependencies=[Depends(staff)])
def listing():
    if role not in domains: raise HTTPException(404)
    if not offline and role=='doctors':
        try:
            hit=cache().get('directory')
            if hit: return json.loads(hit)
        except Exception: pass
    with db() as c:
        rows=execute(c,'SELECT id,title,detail FROM entries WHERE domain=? ORDER BY created DESC LIMIT 200',role)
        out=[dict(zip(['id','title','detail'],r)) for r in rows]
    if not offline and role=='doctors':
        try: cache().setex('directory',15,json.dumps(out))
        except Exception: pass
    return out

@app.post('/items',dependencies=[Depends(staff)],status_code=201)
def create(item:Entry):
    if role not in domains or role=='notifications': raise HTTPException(403)
    if not item.title.strip(): raise HTTPException(422)
    uid=secrets.token_hex(12)
    with db() as c:
        execute(c,'INSERT INTO entries VALUES (?,?,?,?,?)',role,uid,item.title.strip(),item.detail,time.time_ns())
    queued=False
    if role=='appointments' and not offline:
        try:
            with broker() as b:
                ch=b.channel()
                ch.queue_declare(queue='bookings',durable=True)
                ch.confirm_delivery()
                ch.basic_publish(exchange='',routing_key='bookings',body=uid.encode())
                queued=True
        except Exception: print('Notification unavailable',flush=True)
    return {'id':uid,'queued':queued}

@app.api_route('/api/{domain}',methods=['GET','POST'],dependencies=[Depends(staff)])
async def gateway(domain:str,request:Request):
    if role!='web' or domain not in domains: raise HTTPException(404)
    async with httpx.AsyncClient(timeout=12,trust_env=False) as client:
        try:
            r=await client.request(request.method,'http://'+domain+':8000/items',content=await request.body(),
                headers={'X-Staff-Key':key,'Content-Type':'application/json'})
        except httpx.HTTPError: raise HTTPException(503,'Service unavailable')
    return Response(r.content,status_code=r.status_code,media_type='application/json',headers={'Cache-Control':'no-store'})

if role=='web':
    app.mount('/',StaticFiles(directory='dist',html=True))
if __name__=='__main__':
    if role=='init': init()
    if role=='worker':
        with broker() as b:
            ch=b.channel()
            ch.queue_declare(queue='bookings',durable=True)
            def consume(channel,method,properties,body):
                with db() as c:
                    execute(c,'INSERT INTO entries VALUES (?,?,?,?,?) ON CONFLICT DO NOTHING','notifications',body.decode(),'Booking received',body.decode(),time.time_ns())
                channel.basic_ack(method.delivery_tag)
            ch.basic_consume('bookings',consume)
            ch.start_consuming()
