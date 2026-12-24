"""Habla Dios: reel de solo letras (sin voz). Cielo de amanecer con luz y partículas doradas;
el mensaje aparece palabra por palabra, la palabra clave en dorado. Voz de narrador (es-US-AlonsoNeural,
elegida por el usuario el 24-dic, sin música, con reverb/eco profundo de catedral). Si la voz falla, sale con música suave como antes.
Cierra siempre con "Te habla... Dios" (voz y pantalla), pedido por el usuario el 24-dic.
Uso: text_reel.py indice salida.mp4 [--stills t1,t2,...]"""
import json, math, os, random, subprocess, sys
import cairocffi as cairo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
W, H, FPS = 1080, 1920, 30
SERIF = "Instrument Serif"
SANS = "Inter"

# (arriba, medio, horizonte, luz)
PALETTES = [
    ((0.05, 0.07, 0.16), (0.30, 0.20, 0.32), (0.95, 0.62, 0.34), (1.00, 0.86, 0.58)),   # amanecer dorado
    ((0.07, 0.05, 0.14), (0.42, 0.20, 0.30), (0.96, 0.52, 0.42), (1.00, 0.80, 0.66)),   # atardecer rosado
    ((0.02, 0.05, 0.12), (0.08, 0.18, 0.32), (0.42, 0.58, 0.72), (0.90, 0.94, 1.00)),   # noche con luz
]
GOLD = (1.0, 0.82, 0.42)
VOICE = "es-US-AlonsoNeural"
CLOSING_SAY = "Te habla... Dios."
VOICE_POLISH = ("highpass=f=70,equalizer=f=120:t=q:w=0.9:g=2,"
                "acompressor=threshold=-22dB:ratio=2.5:attack=5:release=90:makeup=2")


def reverb_ir(path, secs=3.2, sr=48000):
    """Respuesta de impulso de catedral: reflejos tempranos + cola larga y oscura (reverb/eco profundo)."""
    import numpy as np, wave
    n = int(sr * secs); t = np.arange(n) / sr; rng = np.random.default_rng(11)
    ir = np.zeros((n, 2), np.float32)
    for c in range(2):
        tail = rng.standard_normal(n) * np.exp(-6.9 * t / secs)
        k = np.exp(-np.arange(64) / 9.0); k /= k.sum()          # cola más oscura (pasa-bajos)
        tail = np.convolve(tail, k, mode="same")
        tail[:int(0.04 * sr)] = 0                                 # pre-delay
        for d, g in [(0.045, .55), (0.071, .45), (0.103, .38), (0.149, .30), (0.22, .26), (0.33, .2)]:
            tail[int((d + 0.004 * c) * sr)] += g                  # ecos tempranos
        ir[:, c] = tail
    ir /= np.abs(ir).sum(axis=0).max() / 5
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(ir, -1, 1) * 32767).astype("<i2").tobytes())


def speak(blocks_text, out_prefix):
    """Una pista de voz por frase. Devuelve [(wav, segundos)] o None si no se pudo."""
    try:
        import asyncio, edge_tts
        res = []
        for i, text in enumerate(blocks_text):
            mp3 = f"{out_prefix}.s{i}.mp3"
            wav = f"{out_prefix}.s{i}.wav"
            asyncio.run(edge_tts.Communicate(text, VOICE, rate="-8%").save(mp3))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af", VOICE_POLISH,
                            "-ar", "48000", "-ac", "1", wav], check=True)
            os.remove(mp3)
            d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                               "-of", "csv=p=0", wav]).decode().strip())
            res.append((wav, d))
        return res
    except Exception as e:
        print("voz no disponible, sigo con música:", e)
        return None


def ease(u):
    u = max(0.0, min(1.0, u))
    return 1 - (1 - u) ** 3


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def layout(cr, msg):
    """Cada frase del mensaje -> renglones de palabras, con tamaño que quepa."""
    maxw = 860
    for size in range(92, 50, -4):
        cr.select_font_face(SERIF, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        cr.set_font_size(size)
        sp = cr.text_extents("a a")[4] - cr.text_extents("aa")[4]
        blocks = []
        for text, key in msg["lines"]:
            text = text.replace("...", "…")
            rows, row, rw = [], [], 0
            for w in text.split():
                is_key = key and key.lower() in w.lower().strip(".,;:!?¿¡…")
                cr.select_font_face(SERIF, cairo.FONT_SLANT_ITALIC if is_key else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
                ww = cr.text_extents(w)[4]
                if row and rw + sp + ww > maxw:
                    rows.append((row, rw)); row, rw = [], 0
                rw += (sp if row else 0) + ww
                row.append((w, is_key, ww))
            rows.append((row, rw))
            blocks.append(rows)
        n = sum(len(b) for b in blocks)
        if n * size * 1.18 + (len(blocks) - 1) * size * 0.55 < 1000:
            return blocks, size, sp
    return blocks, size, sp


def render(idx, out, stills=None):
    msgs = json.load(open(os.path.join(HERE, "mensajes_video.json"), encoding="utf-8"))
    msg = msgs[idx % len(msgs)]
    rnd = random.Random(idx * 7 + 3)
    top, mid, hor, light = PALETTES[idx % len(PALETTES)]
    parts = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.5, 4.5), rnd.uniform(0.2, 0.7), rnd.uniform(0, 6.28)) for _ in range(70)]

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    blocks, size, sp = layout(cr, msg)
    lh = size * 1.18
    gap = size * 0.55
    total_h = sum(len(b) for b in blocks) * lh + (len(blocks) - 1) * gap
    y0 = H * 0.47 - total_h / 2 + size * 0.8

    # tiempos: cada frase entra palabra por palabra al ritmo de la voz; pausa para leer entre frases
    texts = [" ".join(w for r, _ in b for w, _, _ in r) for b in blocks]
    voice = None if stills else speak(texts + [CLOSING_SAY], out)
    step, t = 0.16, 0.3   # el texto arranca casi de inmediato (gancho en el primer segundo)
    timing, steps = [], []
    for bi, b in enumerate(blocks):
        nw = sum(len(r) for r, _ in b)
        timing.append(t)
        if voice:
            vd = voice[bi][1]
            steps.append(min(0.45, max(0.08, (vd * 0.85) / max(1, nw))))
            t += vd + 0.7
        else:
            steps.append(step)
            t += nw * step + max(1.6, nw * 0.32)
    # cierre: "Te habla... Dios"
    close_t = t + 0.2
    close_d = voice[-1][1] if voice else 1.8
    times = timing + [close_t]
    dur = round(close_t + close_d + 2.4, 2)

    def frame(t):
        # cielo
        g = cairo.LinearGradient(0, 0, 0, H)
        rise = ease(t / dur)
        g.add_color_stop_rgb(0, *top)
        g.add_color_stop_rgb(0.55, *mix(mid, hor, 0.15 * rise))
        g.add_color_stop_rgb(1, *mix(hor, light, 0.25 * rise))
        cr.set_source(g); cr.paint()
        # sol / luz que sube despacio
        sy = H * (1.02 - 0.08 * rise)
        for r, a in ((900, 0.35), (520, 0.35), (240, 0.45)):
            rg = cairo.RadialGradient(W / 2, sy, 0, W / 2, sy, r)
            rg.add_color_stop_rgba(0, *light, a)
            rg.add_color_stop_rgba(1, *light, 0)
            cr.set_source(rg); cr.paint()
        # rayos suaves
        cr.save(); cr.translate(W / 2, sy)
        for k in range(14):
            ang = -math.pi / 2 + (k - 6.5) * 0.17 + 0.03 * math.sin(t * 0.3 + k)
            cr.move_to(0, 0)
            cr.arc(0, 0, 2400, ang - 0.035, ang + 0.035)
            cr.close_path()
            cr.set_source_rgba(*light, 0.035)
            cr.fill()
        cr.restore()
        # partículas doradas que flotan
        for x, y, r, a, ph in parts:
            yy = (y - t * 22 * r) % (H + 40) - 20
            xx = x + 14 * math.sin(t * 0.6 + ph)
            tw = 0.6 + 0.4 * math.sin(t * 1.7 + ph)
            rg = cairo.RadialGradient(xx, yy, 0, xx, yy, r * 3)
            rg.add_color_stop_rgba(0, *GOLD, a * tw)
            rg.add_color_stop_rgba(1, *GOLD, 0)
            cr.set_source(rg); cr.arc(xx, yy, r * 3, 0, 6.29); cr.fill()
        # oscurecer detrás del texto para que se lea bien
        vg = cairo.RadialGradient(W / 2, H * 0.47, 100, W / 2, H * 0.47, 900)
        vg.add_color_stop_rgba(0, 0, 0, 0, 0.32)
        vg.add_color_stop_rgba(1, 0, 0, 0, 0)
        cr.set_source(vg); cr.paint()
        # texto (se desvanece antes del cierre)
        msg_a = 1 - ease((t - (close_t - 0.6)) / 0.6)
        y = y0
        for bi, b in enumerate(blocks):
            k = 0
            for row, rw in b:
                x = (W - rw) / 2
                for w, is_key, ww in row:
                    a = ease((t - timing[bi] - k * steps[bi]) / 0.5) * msg_a
                    if a > 0:
                        cr.select_font_face(SERIF, cairo.FONT_SLANT_ITALIC if is_key else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
                        cr.set_font_size(size)
                        dy = 22 * (1 - a)
                        cr.move_to(x + 3, y + dy + 4); cr.set_source_rgba(0, 0, 0, 0.35 * a); cr.show_text(w)
                        cr.move_to(x, y + dy)
                        cr.set_source_rgba(*(GOLD if is_key else (1, 1, 1)), a)
                        cr.show_text(w)
                    x += ww + sp; k += 1
                y += lh
            y += gap
        # cierre: "Te habla…" y luego "Dios" en dorado
        a1 = ease((t - close_t) / 0.6)
        if a1 > 0:
            cs = 104
            cr.select_font_face(SERIF, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(cs)
            p1 = "Te habla…"; w1 = cr.text_extents(p1)[4]
            cr.select_font_face(SERIF, cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(cs * 1.25)
            w2 = cr.text_extents("Dios")[4]
            yc = H * 0.45
            cr.select_font_face(SERIF, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(cs)
            cr.move_to((W - w1) / 2 + 3, yc + 4 + 18 * (1 - a1)); cr.set_source_rgba(0, 0, 0, 0.35 * a1); cr.show_text(p1)
            cr.move_to((W - w1) / 2, yc + 18 * (1 - a1)); cr.set_source_rgba(1, 1, 1, a1); cr.show_text(p1)
            a2 = ease((t - close_t - close_d * 0.55) / 0.7)
            if a2 > 0:
                cr.select_font_face(SERIF, cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(cs * 1.25)
                y2 = yc + cs * 1.35 + 18 * (1 - a2)
                rg = cairo.RadialGradient(W / 2, y2 - cs * 0.4, 0, W / 2, y2 - cs * 0.4, 320)
                rg.add_color_stop_rgba(0, *GOLD, 0.22 * a2); rg.add_color_stop_rgba(1, *GOLD, 0)
                cr.set_source(rg); cr.paint()
                cr.move_to((W - w2) / 2 + 3, y2 + 4); cr.set_source_rgba(0, 0, 0, 0.35 * a2); cr.show_text("Dios")
                cr.move_to((W - w2) / 2, y2); cr.set_source_rgba(*GOLD, a2); cr.show_text("Dios")
        # firma
        a = 0.85 * ease((t - 0.3) / 1.0)
        cr.select_font_face(SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(34)
        txt = "HABLA DIOS"
        e = cr.text_extents(txt)
        cr.move_to((W - e[4]) / 2, 250); cr.set_source_rgba(1, 1, 1, a * 0.8); cr.show_text(txt)
        cr.set_source_rgba(*GOLD, a * 0.8); cr.rectangle(W / 2 - 40, 280, 80, 3); cr.fill()
        # fundidos
        fade = max(ease(1 - t / 0.5), ease((t - (dur - 0.8)) / 0.8))
        if fade > 0:
            cr.set_source_rgba(0, 0, 0, fade); cr.paint()
        surf.flush()

    if stills:
        for s in stills:
            frame(s)
            surf.write_to_png(f"{out}_{s:05.2f}.png")
        return dur
    raw = out + ".v.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                           "-pix_fmt", "yuv420p", raw], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        frame(i / FPS)
        ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()
    if voice:
        ins, chain = [], []
        for i, (wav, _) in enumerate(voice):
            ins += ["-i", wav]
            ms = int(times[i] * 1000)
            chain.append(f"[{i + 1}:a]adelay={ms}|{ms}[a{i}]")
        ir = out + ".ir.wav"
        reverb_ir(ir)
        ins += ["-i", ir]
        mixf = ";".join(chain) + ";" + "".join(f"[a{i}]" for i in range(len(voice))) + \
            f"amix=inputs={len(voice)}:normalize=0:duration=longest,apad,atrim=0:{dur:.2f}," \
            "aformat=channel_layouts=stereo,asplit[dry][w];" \
            f"[w][{len(voice) + 1}:a]afir=dry=0:wet=1,highpass=f=180,volume=0.55[rv];" \
            f"[dry][rv]amix=inputs=2:normalize=0,atrim=0:{dur:.2f},loudnorm=I=-16:TP=-1.5[a]"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw] + ins +
                       ["-filter_complex", mixf, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "160k", "-t", f"{dur:.2f}", "-movflags", "+faststart", out], check=True)
        for wav, _ in voice:
            os.remove(wav)
        os.remove(raw); os.remove(ir)
        return dur
    music = out + ".m.wav"
    subprocess.run([sys.executable, os.path.join(ROOT, "engine", "music.py"), str(dur), music, "hope"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-i", music, "-map", "0:v", "-map", "1:a",
                    "-af", f"afade=t=in:d=1,afade=t=out:st={dur - 2:.2f}:d=2,loudnorm=I=-18:TP=-2",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", f"{dur:.2f}", "-movflags", "+faststart", out], check=True)
    os.remove(raw); os.remove(music)
    return dur


if __name__ == "__main__":
    st = None
    if "--stills" in sys.argv:
        st = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
    print(render(int(sys.argv[1]), sys.argv[2], st))
