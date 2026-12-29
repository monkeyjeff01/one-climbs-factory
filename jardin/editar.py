"""Jardineria Actual: cambia el texto de publicaciones ya programadas.

  python jardin/editar.py jardin/lotes/editar1.json

El archivo trae {"edits": [{"id": "d4-1700", "caption": "..."}]}; los ids salen de state/jardin.json.
Secretos: FB_USER_TOKEN."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lote import http, page_token, GRAPH, STATE_F, TAGS


def main():
    edits = json.load(open(sys.argv[1], encoding="utf-8"))["edits"]
    state = json.load(open(STATE_F, encoding="utf-8"))["scheduled"]
    pt = page_token()
    ok = fail = 0
    for e in edits:
        s = state.get(e["id"])
        if not s:
            print("no esta en el historial:", e["id"]); fail += 1; continue
        cap = e["caption"].strip()  # sin hashtags en Facebook
        try:
            if s["kind"] == "reel":
                r = http("POST", f"{GRAPH}/{s['fb']}", {"description": cap, "access_token": pt})
            else:
                info = http("GET", f"{GRAPH}/{s['fb']}?fields=page_story_id&access_token={pt}")
                psid = info.get("page_story_id")
                if psid:
                    r = http("POST", f"{GRAPH}/{psid}", {"message": cap, "access_token": pt})
                else:
                    r = http("POST", f"{GRAPH}/{s['fb']}", {"name": cap, "access_token": pt})
            print("editada:", e["id"], s["when"], r); ok += 1
        except Exception as ex:
            print("ERROR", e["id"], str(ex)[:300]); fail += 1
    print(f"Listo: {ok} editadas, {fail} con error")
    if fail:
        sys.exit(1)


if __name__ == "__main__":
    main()
