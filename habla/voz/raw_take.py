"""Toma cruda (WAV, sin efectos) de la voz elegida para Habla Dios: clon Chatterbox de es-sharvard-hombre.
Varias tomas con distintos ajustes, para masterizarlas aparte."""
import os, time
import torch
_load = torch.load
torch.load = lambda *a, **k: _load(*a, **{**k, "map_location": k.get("map_location", "cpu")})
import torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
REF = os.path.join(HERE, "refs", "es-sharvard-hombre.wav")
TEXT = ("Cuando te falten las fuerzas, déjame sostenerte. "
        "No estás solo. Yo estoy contigo, hoy y siempre.")
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
for name, ex, cfg in [("a", 0.5, 0.4), ("b", 0.4, 0.5), ("c", 0.35, 0.3)]:
    torch.manual_seed(7)
    wav = m.generate(TEXT, language_id="es", audio_prompt_path=REF, exaggeration=ex, cfg_weight=cfg)
    ta.save(os.path.join(OUT, f"cruda-{name}.wav"), wav, m.sr); print(name)
