"""Importa imágenes nuevas de Habla Dios desde enlaces temporales (Flow) a la cola.
Uso: importar.py lote.json   (lista de [archivo, url], textos de lote2.py; o lista de objetos
{"file", "url", "caption", "style", "queue"}: queue "preguntas" va a queue/preguntas.json)."""
import json, os, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lote2, lote_dos
meta = {x["file"]: x for x in lote2.items() + lote_dos.items()}
pairs = json.load(open(sys.argv[1], encoding="utf-8"))
QS = {}


def qload(name):
    if name not in QS:
        f = os.path.join(HERE, "queue", name + ".json")
        QS[name] = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []
    return QS[name]


UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
ok = 0
for e in pairs:
    if isinstance(e, dict):
        f, url, qn = e["file"], e["url"], e.get("queue", "images")
        meta[f] = {"caption": e["caption"], "style": e.get("style", qn), "look": e.get("look", qn)}
    else:
        (f, url), qn = e, "images"
    q = qload(qn)
    have = {x["file"] for x in q}
    dst = os.path.join(HERE, "queue", "images", f)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
            open(dst, "wb").write(r.read())
        b = open(dst, "rb").read()
        assert b[:3] == b"\xff\xd8\xff" and len(b) > 100_000, "no es una imagen válida"
    except Exception as e:
        print("❌", f, e)
        if os.path.exists(dst):
            os.remove(dst)
        continue
    if f not in have:
        m = meta[f]
        q.append({"file": f, "caption": m["caption"], "style": m["style"], "look": m["look"]})
    ok += 1
    print("✅", f, len(b) // 1024, "KB", "->", qn)
for name, q in QS.items():
    json.dump(q, open(os.path.join(HERE, "queue", name + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Cola {name}: {len(q)} imágenes.")
print(f"{ok} de {len(pairs)} importadas.")
