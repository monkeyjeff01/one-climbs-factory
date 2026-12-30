import os,json,base64,wave,urllib.request
H={"X-API-Key":os.environ["CARTESIA_API_KEY"].strip(),"Cartesia-Version":"2025-04-16","Content-Type":"application/json"}
os.makedirs("out",exist_ok=True)
def req(u,b=None): return urllib.request.urlopen(urllib.request.Request(u,data=b and json.dumps(b).encode(),headers=H),timeout=120)
r=json.loads(req("https://api.cartesia.ai/voices?language=es&limit=100").read()); vs=r.get("data",r) if isinstance(r,dict) else r
json.dump([{k:v.get(k) for k in("id","name","description","gender","country")} for v in vs if v.get("is_public",True)],open("out/voces.json","w"),ensure_ascii=False,indent=0)
for x in json.load(open("lineas.json")):
    b={"model_id":"sonic-3","transcript":x["texto"],"voice":{"mode":"id","id":x["voz"]},"language":"es","add_timestamps":True,"output_format":{"container":"raw","encoding":"pcm_s16le","sample_rate":44100}}
    if x.get("gen"): b["generation_config"]=x["gen"]
    pcm=[];pal=[]
    try:
        for l in req("https://api.cartesia.ai/tts/sse",b):
            l=l.decode("utf8","replace").strip()
            if not l.startswith("data:"): continue
            e=json.loads(l[5:])
            if e.get("type")=="chunk": pcm.append(base64.b64decode(e["data"]))
            elif e.get("type")=="timestamps":
                t=e["word_timestamps"]; pal+=[[w,a,c] for w,a,c in zip(t["words"],t["start"],t["end"])]
            elif e.get("type")=="error": print("ERROR",e)
    except urllib.error.HTTPError as e: print("HTTP",e.code,e.read()[:300]); continue
    with wave.open(f"out/{x['id']}.wav","wb") as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(44100);w.writeframes(b"".join(pcm))
    json.dump(pal,open(f"out/{x['id']}.json","w"),ensure_ascii=False); print("OK",x["id"],pal)
