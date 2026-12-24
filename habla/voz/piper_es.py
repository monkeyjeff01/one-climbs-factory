"""Voces Piper en español (gratis, corren en GitHub). Cada una: muestra directa (piper-*.mp3)
y referencia para que Chatterbox la imite (refs/<nombre>.wav)."""
import os, subprocess, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
REFS = os.path.join(HERE, "refs"); OUT = os.path.join(HERE, "out")
for d in (REFS, OUT): os.makedirs(d, exist_ok=True)
HF = "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/"
VOICES = [("mx-claude", "es_MX/claude/high/es_MX-claude-high", None),
          ("mx-ald", "es_MX/ald/medium/es_MX-ald-medium", None),
          ("es-davefx", "es_ES/davefx/medium/es_ES-davefx-medium", None),
          ("es-sharvard-hombre", "es_ES/sharvard/medium/es_ES-sharvard-medium", 0),
          ("es-sharvard-mujer", "es_ES/sharvard/medium/es_ES-sharvard-medium", 1),
          ("ar-daniela", "es_AR/daniela/high/es_AR-daniela-high", None)]
TEXT = "Cuando te falten las fuerzas, déjame sostenerte. No estás solo. Yo estoy contigo, hoy y siempre."
REF_TEXT = ("Cada mañana, antes de que salga el sol, hay una promesa esperándote. "
            "No importa lo que pasó ayer. Hoy es un nuevo comienzo, y no caminas solo.")
FX = os.environ["VOICE_FX"]
for name, path, spk in VOICES:
    try:
        m = os.path.join(HERE, os.path.basename(path) + ".onnx")
        if not os.path.exists(m):
            urllib.request.urlretrieve(HF + path + ".onnx", m)
            urllib.request.urlretrieve(HF + path + ".onnx.json", m + ".json")
        extra = ["--speaker", str(spk)] if spk is not None else []
        for txt, wav in [(TEXT, os.path.join(OUT, name + ".wav")), (REF_TEXT, os.path.join(REFS, name + ".wav"))]:
            subprocess.run(["piper", "--model", m, "--output_file", wav, "--length_scale", "1.08"] + extra,
                           input=txt.encode(), check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(OUT, name + ".wav"), "-af", FX,
                        "-ar", "44100", "-b:a", "160k", os.path.join(OUT, "voz-piper-" + name + ".mp3")], check=True)
        os.remove(os.path.join(OUT, name + ".wav")); print("ok", name)
    except Exception as e:
        print("skip", name, e)
