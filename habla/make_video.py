"""Fabrica un video de Habla Dios: voz (Kokoro, em_alex) + animación + música bajita.
Uso: make_video.py indice salida.mp4   (indice = número de mensaje en mensajes_video.json)
Necesita KOKORO_DIR con kokoro-v1.0.onnx y voices-v1.0.bin."""
import json, os, subprocess, sys
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MSGS = json.load(open(os.path.join(HERE, "mensajes_video.json"), encoding="utf-8"))
PALETTES = ["sunset", "dawn", "rose"]


def build(idx, out):
    from kokoro_onnx import Kokoro
    kd = os.environ.get("KOKORO_DIR", os.path.expanduser("~/kokoro"))
    k = Kokoro(os.path.join(kd, "kokoro-v1.0.onnx"), os.path.join(kd, "voices-v1.0.bin"))
    m = MSGS[idx % len(MSGS)]
    work = os.path.join(ROOT, "out", "habla")
    os.makedirs(work, exist_ok=True)
    sr, voice, lines, t = 24000, [], [], 1.0
    for (text, key), target in zip(m["lines"], (1.0, 4.9, 9.5)):
        t = max(t, target)
        a, sr = k.create(text, voice="em_alex", speed=0.82, lang="es")
        a = a.astype(np.float32)
        d = len(a) / sr
        lines.append([round(t, 2), round(t + d + 0.5, 2), text, key])
        voice.append((t, a))
        t += d + 0.9
    dur = max(15.0, t + 1.2)
    lines[-1][1] = round(dur - 0.5, 2)
    track = np.zeros(int(dur * sr) + sr, np.float32)
    for st, a in voice:
        i = int(st * sr)
        track[i:i + len(a)] += a
    vpath = os.path.join(work, "voz.wav")
    sf.write(vpath, track[: int(dur * sr)], sr)
    cfg = {"lines": lines, "dur": dur, "seed": idx, "palette": PALETTES[idx % len(PALETTES)]}
    cpath = os.path.join(work, "cfg.json")
    json.dump(cfg, open(cpath, "w"), ensure_ascii=False)
    raw = os.path.join(work, "raw.mp4")
    subprocess.run([sys.executable, os.path.join(HERE, "jesus_video.py"), cpath, raw], check=True)
    mpath = os.path.join(work, "musica.wav")
    subprocess.run([sys.executable, os.path.join(ROOT, "engine", "music.py"), str(dur), mpath, "hope"], check=True)
    # voz al frente, música muy bajita (el usuario la quiere suave)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-i", vpath, "-i", mpath,
                    "-filter_complex",
                    "[1:a]aresample=44100,volume=1.6[v];[2:a]volume=0.10[m];[v][m]amix=inputs=2:duration=first:normalize=0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", "-shortest", out], check=True)
    return m


if __name__ == "__main__":
    build(int(sys.argv[1]), sys.argv[2])
