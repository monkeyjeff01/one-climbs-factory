"""Generates the narration of a script with Chatterbox (CPU), one WAV per line, plus timings.json.
Usage: python3.11 narration/narrate.py narration/scripts/<id>.json  [voice]
voice: "default" (Chatterbox's own voice) or the name of a reference clip in voices/refs/<name>.wav"""
import json, os, sys, time
import torch

_load = torch.load
torch.load = lambda *a, **k: _load(*a, **{**k, "map_location": k.get("map_location", "cpu")})
import torchaudio as ta
from chatterbox.tts import ChatterboxTTS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
script = json.load(open(sys.argv[1]))
voice = sys.argv[2] if len(sys.argv) > 2 else json.load(open(os.path.join(ROOT, "config.json"))).get("narrator_voice", "default")
out = os.path.join(ROOT, "narration", "out", script["id"])
os.makedirs(out, exist_ok=True)
model = ChatterboxTTS.from_pretrained(device="cpu")
kw = {} if voice == "default" else {"audio_prompt_path": os.path.join(ROOT, "voices", "refs", f"{voice}.wav")}
timings = []
t0 = time.time()
for i, ln in enumerate(script["lines"]):
    torch.manual_seed(1234 + i)   # same text -> same delivery when it is made again
    wav = model.generate(ln["text"], exaggeration=ln.get("exaggeration", 0.6), cfg_weight=ln.get("cfg", 0.4), **kw)
    p = os.path.join(out, f"{i:02d}.wav")
    ta.save(p, wav, model.sr)
    timings.append({"i": i, "file": f"{i:02d}.wav", "seconds": round(wav.shape[-1] / model.sr, 3)})
    print(i, timings[-1]["seconds"], "s", ln["text"][:50], flush=True)
json.dump({"voice": voice, "sr": model.sr, "lines": timings, "took_s": round(time.time() - t0)}, open(os.path.join(out, "timings.json"), "w"), indent=1)
print("total", sum(t["seconds"] for t in timings), "s of audio in", round(time.time() - t0), "s")
