"""Importa imágenes nuevas de Habla Dios desde enlaces temporales (Flow) a la cola.
Uso: importar.py lote.json   (lista de [archivo, url]). Textos y estilo salen de lote2.py."""
import json, os, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lote2, lote_dos
meta = {x["file"]: x for x in lote2.items() + lote_dos.items()}
pairs = json.load(open(sys.argv[1]))
qf = os.path.join(HERE, "queue", "images.json")
q = json.load(open(qf, encoding="utf-8"))
have = {x["file"] for x in q}
ok = 0
for f, url in pairs:
    dst = os.path.join(HERE, "queue", "images", f)
    try:
        urllib.request.urlretrieve(url, dst)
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
        have.add(f)
    ok += 1
    print("✅", f, len(b) // 1024, "KB")
json.dump(q, open(qf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{ok} de {len(pairs)} importadas. Cola: {len(q)} imágenes.")
