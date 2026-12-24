"""Paso 1 (Python 3.12 + kokoro-onnx): clips de referencia en español para dar timbre a Chatterbox."""
import os, soundfile as sf
from kokoro_onnx import Kokoro
KD = os.environ.get("KOKORO_DIR", os.path.expanduser("~/kokoro"))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "refs")
os.makedirs(OUT, exist_ok=True)
TEXT = ("Cada mañana, antes de que salga el sol, hay una promesa esperándote. "
        "No importa lo que pasó ayer. Hoy es un nuevo comienzo, y no caminas solo.")
k = Kokoro(os.path.join(KD, "kokoro-v1.0.onnx"), os.path.join(KD, "voices-v1.0.bin"))
for v in ["em_alex", "em_santa", "ef_dora"]:
    try:
        a, sr = k.create(TEXT, voice=v, speed=0.92, lang="es")
        sf.write(os.path.join(OUT, f"{v}.wav"), a, sr); print("ref", v)
    except Exception as e:
        print("skip", v, e)
