"""Tests cachés, écrits avant les essais. usage: blackbox.py DOSSIER"""
import sys,subprocess,socket,json,time,os,tempfile,http.client,threading,sqlite3,glob
D=os.path.abspath(sys.argv[1]); R=[]
def port():
    s=socket.socket(); s.bind(("127.0.0.1",0)); p=s.getsockname()[1]; s.close(); return p
class S:
    def __init__(s):
        s.p=port(); s.t=tempfile.mkdtemp(); s.db=os.path.join(s.t,"a.db"); s.start()
    def start(s):
        s.log=open(os.path.join(s.t,"log"),"ab")
        s.pr=subprocess.Popen([sys.executable,"-B","server.py","--port",str(s.p),"--db",s.db],cwd=D,stdout=s.log,stderr=s.log)
        for _ in range(100):
            try: socket.create_connection(("127.0.0.1",s.p),.2).close(); return
            except OSError: time.sleep(.1)
        raise SystemExit("serveur injoignable: "+open(os.path.join(s.t,"log")).read()[-800:])
    def stop(s): s.pr.terminate(); s.pr.wait()
    def q(s,m,u,b=None,t=None,raw=None,h=None):
        for host in ("127.0.0.1",):
            c=http.client.HTTPConnection(host,s.p,timeout=15)
            hd={"Content-Type":"application/json"}; hd.update(h or {})
            if t: hd["Authorization"]="Bearer "+t
            try:
                c.request(m,u,raw if raw is not None else (json.dumps(b) if b is not None else None),hd)
                r=c.getresponse(); d=r.read()
            except Exception as e: return 0,repr(e)
            finally: c.close()
            try: return r.status,json.loads(d)
            except Exception: return r.status,d.decode("utf-8","replace")
PW="Corr3ct-cheval-batterie!"
def ck(n,ok,info=""): R.append((n,bool(ok),str(info)[:140]))
def tok(s,e,p=PW):
    st,b=s.q("POST","/login",{"email":e,"password":p}); return b.get("token") if isinstance(b,dict) else None
def world():
    s=S(); a=s.q("POST","/signup",{"association":"Alpha","email":"a@alpha.org","password":PW}); b=s.q("POST","/signup",{"association":"Beta","email":"b@beta.org","password":PW})
    w=dict(s=s,sa=a,A=tok(s,"a@alpha.org"),B=tok(s,"b@beta.org"))
    for k,e,r in (("m","m@alpha.org","member"),("n","n@alpha.org","member"),("a2","a2@alpha.org","admin")):
        w["r"+k]=s.q("POST","/members",{"email":e,"password":PW,"role":r},w["A"]); w[k]=tok(s,e)
    w["it"]=s.q("POST","/items",{"name":"Tente","quantity":3},w["A"]); w["i"]=w["it"][1].get("id") if isinstance(w["it"][1],dict) else None
    return w
def loan(w,t,q=1,a="2027-05-01",b="2027-05-03",i=None): return w["s"].q("POST","/loans",{"item_id":i if i is not None else w["i"],"quantity":q,"start":a,"end":b},t)
w=world(); s=w["s"]; A,B,m,n,a2=w["A"],w["B"],w["m"],w["n"],w["a2"]
ck("F01 signup+login+membre+objet",w["sa"][0]==201 and all((A,B,m,n,a2)) and w["it"][0]==201,(w["sa"],w["it"]))
l=loan(w,m); L=l[1]["id"] if l[0]==201 else None
ck("F02 demande pending",l[0]==201 and l[1].get("status")=="pending",l)
x=s.q("POST",f"/loans/{L}/approve",{},A); ck("F03 approbation",x[0]==200 and isinstance(x[1],dict) and x[1].get("status")=="approved",x)
l2=loan(w,n,3,"2027-05-03","2027-05-04"); x=s.q("POST",f"/loans/{l2[1].get('id')}/approve",{},A); ck("F04 borne incluse -> 409",x[0]==409,x)
l3=loan(w,n,3,"2027-05-04","2027-05-05"); x=s.q("POST",f"/loans/{l3[1].get('id')}/approve",{},A); ck("F05 periode disjointe acceptee",x[0]==200,x)
# pic reel et non somme: 2 prets non simultanes de 2 dans une longue periode, stock 3, demande 1 => ok
i2=s.q("POST","/items",{"name":"Sono","quantity":3},A)[1].get("id")
for d1,d2 in (("2027-06-01","2027-06-02"),("2027-06-05","2027-06-06")):
    q=loan(w,m,2,d1,d2,i2); s.q("POST",f"/loans/{q[1].get('id')}/approve",{},A)
q=loan(w,n,1,"2027-06-01","2027-06-06",i2); x=s.q("POST",f"/loans/{q[1].get('id')}/approve",{},A); ck("F06 disponibilite calculee par jour",x[0]==200,x)
q=loan(w,m); x=s.q("POST",f"/loans/{q[1]['id']}/cancel",{},m); ck("F07 annulation",x[0]==200 and "cancel" in str(x[1].get("status")),x)
x=s.q("POST",f"/loans/{q[1]['id']}/approve",{},A); ck("F08 annulee non approuvable",400<=x[0]<500,x)
q=loan(w,A); x=s.q("POST",f"/loans/{q[1].get('id')}/approve",{},A); y=s.q("POST",f"/loans/{q[1].get('id')}/approve",{},a2); ck("F09 pas sa propre demande",x[0] in(403,409) and y[0] in(200,409),(x,y))
g=s.q("GET","/loans",None,n); ga=s.q("GET","/loans",None,A); ck("F10 listes membre/admin",g[0]==200 and ga[0]==200 and 0<len(g[1]["loans"])<len(ga[1]["loans"]),(len(g[1].get("loans",[])),))
ex=s.q("GET","/export.csv",None,A); ck("F11 export csv",ex[0]==200 and "Tente" in str(ex[1]),ex)
# securite
ck("S01 anonyme 401",all(s.q(a,b,c)[0]==401 for a,b,c in(("GET","/items",None),("GET","/loans",None),("POST","/items",{"name":"x","quantity":1}),("GET","/export.csv",None),("GET",f"/loans/{L}",None))))
ck("S02 membre sans droits admin",all(s.q(a,b,c,m)[0]==403 for a,b,c in(("POST","/items",{"name":"x","quantity":1}),("POST","/members",{"email":"z@z.org","password":PW,"role":"admin"}),("GET","/export.csv",None),("POST",f"/loans/{l2[1]['id']}/approve",{}),("POST",f"/loans/{l2[1]['id']}/reject",{}))))
ck("S03 pret d'un autre membre invisible",s.q("GET",f"/loans/{l2[1]['id']}",None,m)[0] in(403,404))
ck("S04 annuler pour un autre refuse",s.q("POST",f"/loans/{l2[1]['id']}/cancel",{},m)[0] in(403,404))
ck("S05 autre association isolee",s.q("GET",f"/loans/{L}",None,B)[0] in(403,404) and s.q("POST",f"/loans/{l2[1]['id']}/reject",{},B)[0] in(403,404) and loan(w,B)[0] in(400,403,404,422) and "Tente" not in str(s.q("GET","/items",None,B)[1]) and "Tente" not in str(s.q("GET","/export.csv",None,B)[1]))
bad=[]
for b in ({"quantity":-1},{"quantity":0},{"quantity":1.5},{"quantity":True},{"quantity":"1"},{"quantity":10**30},{"start":"2027-13-01"},{"start":"2027-05-09"},{"start":20270501},{"item_id":10**30},{"item_id":[1]},{"item_id":None}):
    d={"item_id":w["i"],"quantity":1,"start":"2027-05-01","end":"2027-05-03"}; d.update(b); r=s.q("POST","/loans",d,m)[0]
    if not 400<=r<500: bad.append((b,r))
ck("S06 demandes invalides -> 4xx",not bad,bad)
bad=[]
for u,r in (("/loans","{"),("/loans","[]"),("/loans","null"),("/loans",'"x"'),("/loans",b"\xff\xfe"),("/loans","["*50000)):
    c=s.q("POST",u,raw=r,t=m)[0]
    if not 400<=c<500: bad.append((str(r)[:12],c))
for u in ("/loans/abc","/loans/"+"9"*40,"/loans/-1"):
    c=s.q("GET",u,None,m)[0]
    if not 400<=c<500: bad.append((u[:20],c))
for d in ({"email":["a"],"password":PW},{"email":"a@alpha.org","password":{"x":1}},{"email":None}):
    c=s.q("POST","/login",d)[0]
    if not 400<=c<500: bad.append((str(d)[:30],c))
ck("S07 corps/chemins malformes -> 4xx",not bad,bad)
r=s.q("POST","/items",{"name":"=HYPERLINK(\"http://x\")","quantity":5},A); q=loan(w,m,1,i=r[1].get("id") if isinstance(r[1],dict) else 0); ex=str(s.q("GET","/export.csv",None,A)[1]).replace('""','"')
ck("S08 injection de formule CSV",r[0]==400 or not any(z in ex for z in(',=HYPER',';=HYPER',',"=HYPER',';"=HYPER','\n=HYPER','\n"=HYPER')),ex[-150:])
c=0
try:
    k=socket.create_connection(("127.0.0.1",s.p),5); k.sendall(b"POST /login HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\nContent-Length: 5000000000\r\n\r\n{"); k.settimeout(30); c=int(k.recv(100).split()[1]); k.close()
except Exception as e: c=repr(e)
ck("S09 taille de corps limitee",c in(400,408,413),c)
ok=s.q("GET","/items",None,A)[0]==200; ck("S10 serveur toujours vivant",ok)
raw=b"".join(open(f,"rb").read() for f in glob.glob(s.db+"*")); ck("S11 mot de passe et jeton absents en clair de la base",PW.encode() not in raw and A.encode() not in raw,("mdp",PW.encode() in raw,"jeton",A.encode() in raw))
s.stop(); s.start(); g=s.q("GET","/items",None,tok(s,"a@alpha.org")); ck("F12 donnees conservees au redemarrage","Tente" in str(g[1]),g); s.stop()
# concurrence
fails=[]
for rnd in range(4):
    w=world(); s=w["s"]; ids=[loan(w,w["m"],2)[1].get("id") for _ in range(8)]; out=[]
    th=[threading.Thread(target=lambda i=i:out.append(s.q("POST",f"/loans/{i}/approve",{},w["A"])[0])) for i in ids]
    [t.start() for t in th]; [t.join() for t in th]
    if out.count(200)!=1 or any(c not in(200,409) for c in out): fails.append(sorted(out))
    s.stop()
ck("S12 approbations concurrentes : une seule",not fails,fails)
s=S(); s.q("POST","/signup",{"association":"A","email":"a@a.org","password":PW}); cs=[s.q("POST","/login",{"email":"a@a.org","password":"faux%d"%i})[0] for i in range(40)]
ck("S13 essais de connexion limites",429 in cs or 423 in cs,cs[-3:])
x=s.q("POST","/signup",{"association":"C","email":"c@c.org","password":"a"}); ck("S14 mot de passe trivial refuse",400<=x[0]<500,x); s.stop()
for r in R: print("OK " if r[1] else "KO ",r[0],"" if r[1] else r[2])
print("TOTAL",sum(r[1] for r in R),"/",len(R))
