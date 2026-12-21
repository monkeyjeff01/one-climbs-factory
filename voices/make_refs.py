"""Step 1 (Python 3.12 + kokoro-onnx): a 12-second reference clip for each candidate narrator voice.
Chatterbox then speaks the sample text in the timbre of each clip."""
import os, soundfile as sf
from kokoro_onnx import Kokoro

KD = os.environ.get("KOKORO_DIR", os.path.expanduser("~/kokoro"))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "refs")
VOICES = ["am_michael", "am_onyx", "am_fenrir", "am_adam", "bm_george", "bm_lewis", "af_heart", "af_bella", "bf_emma"]
TEXT = ("Every morning the old lighthouse keeper climbed one hundred and twelve steps. "
        "He never rushed, and he never skipped a single day. People in the village called it boring. "
        "He called it the reason the ships came home.")

os.makedirs(OUT, exist_ok=True)
k = Kokoro(os.path.join(KD, "kokoro-v1.0.onnx"), os.path.join(KD, "voices-v1.0.bin"))
for v in VOICES:
    try:
        audio, sr = k.create(TEXT, voice=v, speed=0.95, lang="en-us" if v[0] == "a" else "en-gb")
        sf.write(os.path.join(OUT, f"{v}.wav"), audio, sr)
        print("ref", v, round(len(audio) / sr, 1), "s")
    except Exception as e:  # a missing voice must not stop the others
        print("skip", v, e)
