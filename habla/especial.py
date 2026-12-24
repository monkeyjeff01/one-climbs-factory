"""Programa una imagen especial en Habla Dios (fuera de la cola normal).
Uso: especial.py URL_IMAGEN "AAAA-MM-DD HH:MM" (hora RD)  — el texto viene en la variable CAPTION."""
import datetime as dt, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schedule as S

url, when = sys.argv[1], sys.argv[2]
cap = os.environ["CAPTION"]
path = "/tmp/especial.jpg"
urllib.request.urlretrieve(url, path)
assert open(path, "rb").read(3) == b"\xff\xd8\xff", "la imagen no es JPEG"
t = dt.datetime.strptime(when, "%Y-%m-%d %H:%M").replace(tzinfo=S.RD)
pt = S.page_token()
r = S.http("POST", f"{S.GRAPH}/{S.CFG['page_id']}/photos",
           {"caption": cap, "published": "false", "scheduled_publish_time": str(int(t.timestamp())), "access_token": pt},
           {"source": path})
print("Programada:", when, r)
