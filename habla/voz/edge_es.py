"""Voces neuronales en español (Microsoft, vía edge-tts, gratis). Salida cruda: habla/voz/out/edge-*.mp3"""
import asyncio, os, subprocess, sys
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "edge-tts"], check=True)
import edge_tts
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
TEXT = "Cuando te falten las fuerzas, déjame sostenerte. No estás solo. Yo estoy contigo, hoy y siempre."
VOICES = ["es-DO-EmilioNeural", "es-MX-JorgeNeural", "es-ES-AlvaroNeural", "es-CO-GonzaloNeural",
          "es-US-AlonsoNeural", "es-AR-TomasNeural", "es-VE-SebastianNeural", "es-PE-AlexNeural",
          "es-DO-RamonaNeural", "es-MX-DaliaNeural", "es-CO-SalomeNeural", "es-ES-ElviraNeural"]
async def main():
    for v in VOICES:
        try:
            await edge_tts.Communicate(TEXT, v, rate="-8%").save(os.path.join(OUT, f"edge-{v}.mp3")); print("ok", v)
        except Exception as e:
            print("skip", v, e)
asyncio.run(main())
