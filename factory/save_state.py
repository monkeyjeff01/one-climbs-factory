"""Guarda el historial en GitHub sin perderlo cuando otro flujo subió cambios al mismo tiempo.

Uso: python3 factory/save_state.py "mensaje" ruta1 ruta2 ...

Antes, si dos flujos tocaban state/published.json a la vez, el `git pull --rebase` chocaba, el
cambio no se subía y el bucle terminaba "bien" igualmente. El turno quedaba sin marcar y la
siguiente ejecución volvía a publicar el mismo short (de ahí los duplicados en Facebook).
Ahora: guarda nuestra versión, toma la última de GitHub, mezcla las listas JSON (union) y sube.
Si no logra subir, falla de verdad para que se note. Solo biblioteca estándar.
"""
import json, os, subprocess, sys, time


def git(*a, check=True):
    return subprocess.run(["git", *a], check=check, capture_output=True, text=True)


def merge(theirs, ours):
    if isinstance(theirs, list) and isinstance(ours, list):
        seen = {json.dumps(x, sort_keys=True) for x in theirs}
        return theirs + [x for x in ours if json.dumps(x, sort_keys=True) not in seen]
    if isinstance(theirs, dict) and isinstance(ours, dict):
        out = dict(theirs)
        for k, v in ours.items():
            out[k] = merge(theirs[k], v) if k in theirs and isinstance(v, (list, dict)) else v
        return out
    return ours


def main():
    msg, paths = sys.argv[1], [p for p in sys.argv[2:] if os.path.exists(p)]
    if not paths:
        print("Nada que guardar."); return
    git("add", "-A", *paths)
    changes = [l.split("\t") for l in git("diff", "--cached", "--name-status", "--no-renames").stdout.splitlines()]
    if not changes:
        print("Sin cambios en el historial."); return
    saved = {}
    for st, f in changes:
        saved[f] = None if st == "D" else open(f, "rb").read()
    for attempt in range(6):
        git("fetch", "-q", "origin", "main")
        git("reset", "-q", "--hard", "origin/main")
        for f, data in saved.items():
            if data is None:
                if os.path.exists(f): os.remove(f)
                continue
            os.makedirs(os.path.dirname(f) or ".", exist_ok=True)
            if f.endswith(".json") and os.path.exists(f):
                try:
                    merged = merge(json.load(open(f)), json.loads(data))
                    json.dump(merged, open(f, "w"), indent=0 if isinstance(merged, list) else 1, ensure_ascii=False)
                    continue
                except Exception:   # JSON roto: gana nuestra version
                    pass
            open(f, "wb").write(data)
        git("add", "-A", *saved.keys(), check=False)
        if git("diff", "--cached", "--quiet", check=False).returncode == 0:
            print("El historial ya estaba al dia."); return
        git("commit", "-q", "-m", msg)
        if git("push", "-q", "origin", "HEAD:main", check=False).returncode == 0:
            print(f"Historial guardado (intento {attempt + 1})."); return
        time.sleep(5 + 5 * attempt)
    sys.exit("No se pudo guardar el historial en GitHub tras 6 intentos.")


if __name__ == "__main__":
    main()
