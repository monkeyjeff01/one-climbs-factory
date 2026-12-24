"""Paso 2 (Python 3.11 + chatterbox-tts multilingüe, CPU): muestras en español para Habla Dios,
con el mismo tratamiento de voz grave de One Climbs. Salida: habla/voz/out/*.mp3"""
import os, subprocess, time
import torch
_load = torch.load
torch.load = lambda *a, **k: _load(*a, **{**k, "map_location": k.get("map_location", "cpu")})
import torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
TEXT = ("Cuando te falten las fuerzas, déjame sostenerte. "
        "No estás solo. Yo estoy contigo, hoy y siempre.")
VOICE_FX = ("aresample=24000,asetrate=23280,aresample=24000,atempo=0.9278,"
            "equalizer=f=170:t=q:w=1:g=2.5,equalizer=f=3000:t=q:w=1.3:g=1.5,highshelf=f=9000:g=-2,"
            "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5,aecho=0.8:0.55:28:0.10,"
            "loudnorm=I=-16:TP=-1.5")
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
opts = [("1-chatterbox", None), ("2-hombre-alex", "em_alex"), ("3-hombre-santa", "em_santa"), ("4-mujer-dora", "ef_dora")]
for name, ref in opts:
    kw = {}
    if ref:
        p = os.path.join(HERE, "refs", ref + ".wav")
        if not os.path.exists(p):
            continue
        kw["audio_prompt_path"] = p
    t = time.time()
    wav = m.generate(TEXT, language_id="es", exaggeration=0.5, cfg_weight=0.4, **kw)
    w = os.path.join(OUT, name + ".wav"); ta.save(w, wav, m.sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-af", VOICE_FX, "-ar", "44100", "-b:a", "160k",
                    os.path.join(OUT, "voz-habla-" + name + ".mp3")], check=True)
    os.remove(w); print(name, round(time.time() - t), "s")
