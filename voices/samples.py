"""Step 2 (Python 3.11 + chatterbox-tts, CPU): the same One Climbs narration in every candidate voice.
Writes voices/samples/NN_name.mp3, measures how long each one takes, and sends them to Telegram."""
import json, os, subprocess, sys, time
import torch

_load = torch.load
torch.load = lambda *a, **k: _load(*a, **{**k, "map_location": k.get("map_location", "cpu")})
import torchaudio as ta
from chatterbox.tts import ChatterboxTTS

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "factory"))
import notify

OUT = os.path.join(HERE, "samples")
os.makedirs(OUT, exist_ok=True)
TEXT = ("He was the slowest one on the mountain. Everyone passed him on the first day. "
        "Some of them laughed. But every single morning, while they were still deciding, "
        "he was already climbing. And one cold morning, the people who laughed looked up... "
        "and saw him standing at the top.")
DESC = {"default": "Chatterbox default", "am_michael": "US male, warm narrator", "am_onyx": "US male, deep",
        "am_fenrir": "US male, strong", "am_adam": "US male, young", "bm_george": "British male, mature",
        "bm_lewis": "British male, calm", "af_heart": "US female, warm", "af_bella": "US female, bright",
        "bf_emma": "British female, elegant"}

refs = sorted(f[:-4] for f in os.listdir(os.path.join(HERE, "refs")) if f.endswith(".wav")) if os.path.isdir(os.path.join(HERE, "refs")) else []
order = ["default"] + [v for v in DESC if v in refs]
t0 = time.time()
model = ChatterboxTTS.from_pretrained(device="cpu")
print("model loaded in", round(time.time() - t0), "s")
report = []
for i, v in enumerate(order, 1):
    t = time.time()
    kw = {} if v == "default" else {"audio_prompt_path": os.path.join(HERE, "refs", f"{v}.wav")}
    wav = model.generate(TEXT, exaggeration=0.6, cfg_weight=0.4, **kw)
    secs = wav.shape[-1] / model.sr
    took = time.time() - t
    wpath = os.path.join(OUT, f"{i:02d}_{v}.wav")
    ta.save(wpath, wav, model.sr)
    mp3 = wpath[:-4] + ".mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wpath, "-b:a", "128k", mp3], check=True)
    os.remove(wpath)
    line = f"Voz {i}: {DESC.get(v, v)} ({v}) - {secs:.0f}s de audio, tardo {took:.0f}s"
    print(line); report.append({"n": i, "voice": v, "desc": DESC.get(v, v), "audio_s": round(secs, 1), "took_s": round(took)})
    notify.send_audio(mp3, line)
json.dump(report, open(os.path.join(OUT, "report.json"), "w"), indent=1)
speed = sum(r["took_s"] for r in report) / max(1, sum(r["audio_s"] for r in report))
notify.send(f"🎙️ Muestras de voces listas ({len(report)}). Velocidad en GitHub: {speed:.1f} s de proceso por cada segundo de audio. "
            f"Un video de 12 min tardaria ~{speed * 720 / 60:.0f} min solo en la voz. Responde con el numero de la voz que te gusta.")
