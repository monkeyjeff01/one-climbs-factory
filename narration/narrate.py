"""Generates the narration of a script with Chatterbox (CPU), one WAV per line, plus timings.json.
Usage: python3.11 narration/narrate.py narration/scripts/<id>.json | pending[:N]  [voice]
voice: "default" (Chatterbox's own voice) or the name of a reference clip in voices/refs/<name>.wav"""
import json, os, sys, time
import torch

_load = torch.load
torch.load = lambda *a, **k: _load(*a, **{**k, "map_location": k.get("map_location", "cpu")})
import torchaudio as ta
from chatterbox.tts import ChatterboxTTS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = [a for a in sys.argv[1:] if not a.startswith("--shard=")]
shard = next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--shard=")), "")   # "i/n": only lines k with k % n == i
si, sn = (int(x) for x in shard.split("/")) if shard else (0, 1)
arg = args[0]
voice = args[1] if len(args) > 1 else json.load(open(os.path.join(ROOT, "config.json"))).get("narrator_voice", "default")
SDIR = os.path.join(ROOT, "narration", "scripts")
if arg.startswith("pending"):   # "pending" or "pending:3": every script (or the first N) that has no narration yet
    n = int(arg.split(":")[1]) if ":" in arg else 999
    todo = [os.path.join(SDIR, f) for f in sorted(os.listdir(SDIR)) if f.endswith(".json")
            and not os.path.exists(os.path.join(ROOT, "narration", "out", f[:-5], "timings.json"))][:n]
else:
    todo = [arg]
print("Guiones:", [os.path.basename(x) for x in todo], flush=True)
if not todo:
    sys.exit(0)
model = ChatterboxTTS.from_pretrained(device="cpu")
kw = {} if voice == "default" else {"audio_prompt_path": os.path.join(ROOT, "voices", "refs", f"{voice}.wav")}
for sp in todo:
    script = json.load(open(sp))
    out = os.path.join(ROOT, "narration", "out", script["id"])
    os.makedirs(out, exist_ok=True)
    timings = []
    t0 = time.time()
    for i, ln in enumerate(script["lines"]):
        if i % sn != si or os.path.exists(os.path.join(out, f"{i:03d}.wav" if len(script["lines"]) > 99 else f"{i:02d}.wav")):
            continue
        torch.manual_seed(1234 + i)   # same text -> same delivery when it is made again
        wav = model.generate(ln["text"], exaggeration=ln.get("exaggeration", 0.6), cfg_weight=ln.get("cfg", 0.4), **kw)
        name = f"{i:03d}.wav" if len(script["lines"]) > 99 else f"{i:02d}.wav"
        p = os.path.join(out, name)
        ta.save(p, wav, model.sr)
        timings.append({"i": i, "file": name, "seconds": round(wav.shape[-1] / model.sr, 3)})
        print(script["id"], i, timings[-1]["seconds"], "s", ln["text"][:50], flush=True)
    json.dump({"voice": voice, "sr": model.sr, "lines": timings, "took_s": round(time.time() - t0)}, open(os.path.join(out, f"timings_{si}of{sn}.json" if shard else "timings.json"), "w"), indent=1)
    print(script["id"], "total", sum(t["seconds"] for t in timings), "s of audio in", round(time.time() - t0), "s", flush=True)
