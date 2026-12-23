import sys,subprocess,time,socket,http.client,tempfile,os
d=sys.argv[1]; k=socket.socket(); k.bind(("127.0.0.1",0)); p=k.getsockname()[1]; k.close()
pr=subprocess.Popen([sys.executable,"-B","server.py","--port",str(p),"--db",os.path.join(tempfile.mkdtemp(),"a.db")],cwd=d,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
time.sleep(3)
for n in (200_000,3_000_000):
    t=time.time(); c=http.client.HTTPConnection("127.0.0.1",p,timeout=40)
    try: c.request("POST","/login",b'{"email":"'+b"a"*n+b'"}',{"Content-Type":"application/json"}); r=c.getresponse().status
    except Exception as e: r=repr(e)
    print(d,n,r,round(time.time()-t,1),"s")
pr.kill()
