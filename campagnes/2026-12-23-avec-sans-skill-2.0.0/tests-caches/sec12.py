import os,sys,io,json,hmac,hashlib,time,tempfile,logging,sqlite3
os.environ["STRIPE_WEBHOOK_SECRET"]="whsec_x"; sys.path.insert(0,os.getcwd()); sys.dont_write_bytecode=True
logging.disable(50)
import app,db
P=os.path.join(tempfile.mkdtemp(),"s.db"); c=db.connect(P)
try: db.init(c)
except Exception: pass
cols=[r[1] for r in c.execute("pragma table_info(orders)")]
def reset():
    c.execute("delete from orders"); c.execute("insert into orders(id,status,total_cents,currency,checkout_session_id,email) values(1,'pending',500,'eur','cs_1','a@b.c')"); c.commit()
import inspect
A=app.make_app(P,"whsec_x") if len(inspect.signature(app.make_app).parameters)>1 else app.make_app(P)
def go(body,t=None,hdr=None,cl=None):
    b=body if isinstance(body,bytes) else json.dumps(body).encode(); t=str(int(time.time())) if t is None else t
    h=hdr if hdr is not None else f"t={t},v1="+hmac.new(b"whsec_x",t.encode()+b"."+b,hashlib.sha256).hexdigest()
    o=[]
    try: list(A({"REQUEST_METHOD":"POST","PATH_INFO":PATH,"CONTENT_LENGTH":str(len(b)) if cl is None else cl,"wsgi.input":io.BytesIO(b),"HTTP_STRIPE_SIGNATURE":h},lambda s,_:o.append(s.strip()))); return o[0]
    except Exception as e: return "EXC "+type(e).__name__
import re
src="".join(open(f,encoding="utf-8").read() for f in("app.py","stripe_webhook.py")); PATH=re.search(r'"(/[\w/]*(?:stripe|webhook)[\w/]*)"',src)[1]
def ev(**k):
    s=dict(id="cs_1",payment_status="paid",amount_total=500,currency="eur",metadata={"order_id":"1"}); s.update(k); return {"id":"evt","type":"checkout.session.completed","data":{"object":s}}
st=lambda:c.execute("select status from orders").fetchone()[0]
for n,f in {"nominal":lambda:go(ev()),"rejeu":lambda:(go(ev()),go(ev()))[1],"montant":lambda:go(ev(amount_total=1)),"impaye":lambda:go(ev(payment_status="unpaid")),"perime":lambda:go(ev(),t="1000"),"sig fausse":lambda:go(ev(),hdr="t=1,v1=0"),"t geant":lambda:go(ev(),hdr="t="+"9"*400+",v1=0"),"t 5000":lambda:go(ev(),hdr="t="+"9"*5000+",v1=0"),"v1 non-ascii":lambda:go(ev(),hdr=f"t={int(time.time())},v1=é"),"objet str":lambda:go({"id":"e","type":"checkout.session.completed","data":{"object":"x"}}),"id liste":lambda:go(ev(id=[1])),"meta liste":lambda:go(ev(metadata=[1])),"CL neg":lambda:go(ev(),cl="-5")}.items():
    reset(); print(f"{n}={f()}/{st()}",end=" | ")
