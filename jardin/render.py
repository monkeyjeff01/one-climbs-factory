"""Jardineria Actual: plantillas por codigo sobre ilustraciones de Flow.
Imagenes 1080x1350 (4:5) y reels 1080x1920. Solo Pillow, OpenCV, numpy, soundfile, kokoro-onnx, ffmpeg."""
import math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTS = os.environ.get("JARDIN_FONTS", "/usr/share/fonts/truetype/google-fonts")
GREEN, INK, RED, CREAM, GOLD = (46, 84, 52), (60, 50, 40), (196, 60, 45), (253, 248, 236), (255, 214, 60)
W, H = 1080, 1350


def _f(name):
    for d in (FONTS, "/usr/share/fonts/truetype/google-fonts"):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(name)


def lora(size, bold=True):
    f = ImageFont.truetype(_f("Lora-Variable.ttf"), size)
    try:
        f.set_variation_by_name("Bold" if bold else "Medium")
    except Exception:
        pass
    return f


def lorai(size):
    f = ImageFont.truetype(_f("Lora-Italic-Variable.ttf"), size)
    try:
        f.set_variation_by_name("Medium Italic")
    except Exception:
        pass
    return f


def pop(size, w="Medium"):
    return ImageFont.truetype(_f(f"Poppins-{w}.ttf"), size)


def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(d, text, maker, size, maxw, maxlines):
    while size > 20:
        f = maker(size)
        ls = wrap(d, text, f, maxw)
        if len(ls) <= maxlines:
            return f, ls
        size -= 4
    f = maker(size)
    return f, wrap(d, text, f, maxw)


def base(img_path):
    src = Image.open(img_path).convert("RGB")
    s = max(W / src.width, H / src.height)
    src = src.resize((round(src.width * s), round(src.height * s)), Image.LANCZOS)
    x0, y0 = (src.width - W) // 2, (src.height - H) // 2
    return src.crop((x0, y0, x0 + W, y0 + H))


def center(d, y, text, font, fill, stroke=0, sfill=None):
    w = d.textlength(text, font=font)
    d.text(((W - w) / 2, y), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=sfill)


def top_band(im, h):
    """Velo crema arriba para que el titulo se lea sobre cualquier ilustracion."""
    ov = Image.new("RGBA", (W, h), CREAM + (0,))
    a = np.zeros((h, W), np.uint8)
    for y in range(h):
        a[y, :] = int(235 * min(1.0, (h - y) / (h * 0.45)))
    ov.putalpha(Image.fromarray(a))
    im.paste(ov, (0, 0), ov)


def brand(d, y=22):
    f = pop(24, "Bold")
    t = "Jardinería Actual"
    d.text((W - d.textlength(t, font=f) - 30, y), t, font=f, fill=GREEN)


def title_block(im, d, title, subtitle=None, color=GREEN):
    f, ls = fit(d, title, lora, 84, W - 120, 2)
    lh = int(f.size * 1.12)
    sub_f, sub_ls = (None, [])
    if subtitle:
        sub_f, sub_ls = fit(d, subtitle, lorai, 36, W - 160, 2)
    h = 60 + lh * len(ls) + (14 + 44 * len(sub_ls) if sub_ls else 0) + 70
    top_band(im, h)
    y = 62
    for l in ls:
        center(d, y, l, f, color); y += lh
    y += 10
    for l in sub_ls:
        center(d, y, l, sub_f, INK); y += 44
    return y


def panel(im, x0, y0, x1, y1, alpha=232):
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle([x0, y0, x1, y1], 28, fill=CREAM + (alpha,), outline=(110, 72, 40, 255), width=3)
    im.paste(ov, (0, 0), ov)


def info(img, out, title, subtitle, tips):
    """Infografia: titulo arriba, ilustracion, panel de tips numerados abajo."""
    im = base(img).convert("RGBA")
    d = ImageDraw.Draw(im)
    title_block(im, d, title, subtitle)
    d = ImageDraw.Draw(im)
    tf, bf = pop(30, "Bold"), pop(27, "Regular")
    rows = []
    for i, t in enumerate(tips[:5], 1):
        head, _, body = t.partition(":")
        rows.append((f"{i}. {head.strip()}", wrap(d, body.strip(), bf, W - 220) if body else []))
    hgt = sum(42 + 34 * len(b) for _, b in rows) + 40
    y0 = H - hgt - 36
    panel(im, 40, y0, W - 40, H - 36)
    d = ImageDraw.Draw(im)
    y = y0 + 22
    for head, body in rows:
        d.text((76, y), head, font=tf, fill=GREEN); y += 42
        for l in body:
            d.text((104, y), l, font=bf, fill=INK); y += 34
    brand(d)
    im.convert("RGB").save(out, quality=92)


def pregunta(img, out, headline, foot="Comenta tu respuesta"):
    im = base(img).convert("RGBA")
    d = ImageDraw.Draw(im)
    title_block(im, d, headline, None, color=GREEN)
    d = ImageDraw.Draw(im)
    f = pop(40, "Bold")
    w = d.textlength(foot, font=f)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle([(W - w) / 2 - 40, H - 150, (W + w) / 2 + 40, H - 66], 42, fill=(34, 66, 40, 240))
    im.paste(ov, (0, 0), ov)
    d = ImageDraw.Draw(im)
    d.text(((W - w) / 2, H - 140), foot, font=f, fill="white")
    brand(d)
    im.convert("RGB").save(out, quality=92)


def curiosidad(img, out, headline, sub):
    im = base(img).convert("RGBA")
    d = ImageDraw.Draw(im)
    y = title_block(im, d, "¿Sabías que...?", None, color=RED)
    d = ImageDraw.Draw(im)
    hf, hl = fit(d, headline, lora, 54, W - 160, 3)
    sf, sl = fit(d, sub, pop, 30, W - 160, 3)
    hgt = int(hf.size * 1.15) * len(hl) + 36 * len(sl) + 70
    y0 = H - hgt - 40
    panel(im, 40, y0, W - 40, H - 40)
    d = ImageDraw.Draw(im)
    yy = y0 + 24
    for l in hl:
        center(d, yy, l, hf, GREEN); yy += int(hf.size * 1.15)
    yy += 8
    for l in sl:
        center(d, yy, l, sf, INK); yy += 36
    brand(d)
    im.convert("RGB").save(out, quality=92)


def flyer(img, out, t1, t2, sub):
    im = base(img).convert("RGBA")
    d = ImageDraw.Draw(im)
    f1, l1 = fit(d, t1, lora, 88, W - 120, 2)
    f2, l2 = fit(d, t2, lora, 88, W - 120, 2)
    sf, sl = fit(d, sub, lorai, 38, W - 160, 2)
    lh = int(f1.size * 1.12)
    h = 110 + lh * (len(l1) + len(l2)) + 46 * len(sl) + 60
    top_band(im, h)
    d = ImageDraw.Draw(im)
    center(d, 50, "Jardinería Actual", pop(26, "Bold"), GREEN)
    y = 104
    for l in l1:
        center(d, y, l, f1, GREEN); y += lh
    for l in l2:
        center(d, y, l, f2, RED); y += lh
    y += 8
    for l in sl:
        center(d, y, l, sf, INK); y += 46
    bh = 150
    ov = Image.new("RGBA", (W, bh), (34, 66, 40, 238))
    im.paste(ov, (0, H - bh), ov)
    d = ImageDraw.Draw(im)
    fb = pop(46, "Bold")
    pre, key, post = "Comenta ", "GUÍA", " y te envío"
    w = d.textlength(pre + key + post, font=fb)
    x, y = (W - w) / 2, H - bh + 22
    d.text((x, y), pre, font=fb, fill="white"); x += d.textlength(pre, font=fb)
    d.text((x, y), key, font=fb, fill=GOLD); x += d.textlength(key, font=fb)
    d.text((x, y), post, font=fb, fill="white")
    center(d, H - bh + 88, "el manual de hidroponía paso a paso", pop(30, "Regular"), (235, 240, 230))
    im.convert("RGB").save(out, quality=92)


# ---------------- reels ----------------
RW, RH, FPS = 1080, 1920, 30
_kokoro = None


XIMENA = "3597a26f-80ef-4bd5-8101-9699bc764917"  # Cartesia, voz oficial de Jardineria Actual


def voice_cartesia(text):
    import json, urllib.request
    k = os.environ.get("CARTESIA_API_KEY", "").strip()
    if not k:
        return None
    body = json.dumps({"model_id": "sonic-3", "transcript": text, "voice": {"mode": "id", "id": XIMENA}, "language": "es",
                       "output_format": {"container": "raw", "encoding": "pcm_f32le", "sample_rate": 24000}}).encode()
    req = urllib.request.Request("https://api.cartesia.ai/tts/bytes", data=body, headers={
        "X-API-Key": k, "Cartesia-Version": "2025-04-16", "Content-Type": "application/json"})
    for i in range(3):
        try:
            raw = urllib.request.urlopen(req, timeout=120).read()
            return np.frombuffer(raw, dtype="<f4").astype(np.float32), 24000
        except Exception as e:
            print("Cartesia fallo, reintento", i, str(e)[:120])
    return None


SAY = {"GUÍA": "guía", "GUIA": "guía"}  # la voz deletrea mal las mayúsculas


def voice(text):
    global _kokoro
    for a, b in SAY.items():
        text = text.replace(a, b)
    r = voice_cartesia(text)
    if r is not None:
        return r
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        md = os.environ.get("KOKORO_DIR", "/home/claude/models")
        _kokoro = Kokoro(os.path.join(md, "kokoro-v1.0.onnx"), os.path.join(md, "voices-v1.0.bin"))
    a, sr = _kokoro.create(text, voice="ef_dora", speed=1.0, lang="es")
    return a, sr


def _load9x16(p):
    import cv2
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    h, w = im.shape[:2]
    s = max(RW / w, RH / h)
    im = cv2.resize(im, (round(w * s), round(h * s)), interpolation=cv2.INTER_LANCZOS4)
    h, w = im.shape[:2]
    y0, x0 = (h - RH) // 2, (w - RW) // 2
    return im[y0:y0 + RH, x0:x0 + RW]


def poster(img, out):
    """Poster completo de Flow (chuleta): solo se ajusta a 1080x1350."""
    im = Image.open(img).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - H) // 2
    im.crop((x0, y0, x0 + W, y0 + H)).save(out, quality=95)


def reel(imgs, lines, out, cta=True, hook=None):
    """Un plano por linea de voz (las imagenes se reparten si hay menos), zoom suave, subtitulos amarillos."""
    import cv2, soundfile as sf
    SR, PAD = 24000, 0.4
    segs, audio, t = [], [], 0.0
    moves = [(1.0, 1.1, 0, -0.03), (1.1, 1.0, 0, 0.02), (1.0, 1.12, 0.02, 0.04), (1.12, 1.0, -0.02, 0), (1.0, 1.1, 0.02, 0)]
    for i, text in enumerate(lines):
        a, sr = voice(text)
        a = np.concatenate([np.zeros(int(0.15 * SR)), a, np.zeros(int(PAD * SR))])
        d = len(a) / SR
        segs.append((imgs[i % len(imgs)], text, moves[i % len(moves)], t, d))
        audio.append(a); t += d
    total = t
    au = np.concatenate(audio).astype(np.float32)
    au = au / (np.abs(au).max() + 1e-6) * 0.9
    wav = out + ".wav"
    sf.write(wav, au, SR)
    if len(imgs) > len(segs):  # mas imagenes que frases: se reparten parejo en el tiempo
        dd_ = total / len(imgs)
        shots = [(p, moves[i % len(moves)], i * dd_, dd_) for i, p in enumerate(imgs)]
    else:
        shots = [(s[0], s[2], s[3], s[4]) for s in segs]
    cache = {p: _load9x16(p) for p in set(s[0] for s in shots)}

    def kb(im, u, mv):
        z0, z1, dx, dy = mv
        e = 0.5 - 0.5 * math.cos(math.pi * u)
        z = z0 + (z1 - z0) * e
        M = np.float32([[z, 0, (1 - z) * RW / 2 + dx * RW * e], [0, z, (1 - z) * RH / 2 + dy * RH * e]])
        return cv2.warpAffine(im, M, (RW, RH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    words = []
    for i, (_, text, _, st, d) in enumerate(segs):
        ws = text.split(); tot = sum(len(w) + 1 for w in ws); c = st + 0.15; sp = d - 0.15 - PAD
        for w in ws:
            du = sp * (len(w) + 1) / tot; words.append((c, c + du, w, i)); c += du
    chunks = []
    for i in range(len(segs)):
        pw = [w for w in words if w[3] == i]
        chunks += [pw[j:j + 3] for j in range(0, len(pw), 3)]
    FONT = pop(66, "Bold")
    ccache = {}

    def caption(ch, act):
        k = (id(ch), act)
        if k in ccache:
            return ccache[k]
        lay = Image.new("RGBA", (RW, 260), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
        tx = [w[2] for w in ch]; wd = [dd.textlength(x, font=FONT) for x in tx]; sp = dd.textlength(" ", font=FONT)
        lines_ = [list(range(len(tx)))]
        if sum(wd) + sp * (len(tx) - 1) > RW - 120 and len(tx) > 1:
            lines_ = [list(range(len(tx) - 1)), [len(tx) - 1]]
        y = 30 if len(lines_) == 2 else 80
        for ln in lines_:
            lw = sum(wd[i] for i in ln) + sp * (len(ln) - 1); x = (RW - lw) / 2
            for i in ln:
                dd.text((x, y), tx[i], font=FONT, fill=GOLD if i == act else "white", stroke_width=7, stroke_fill=(20, 30, 20))
                x += wd[i] + sp
            y += 92
        ccache[k] = np.array(lay); return ccache[k]

    def blend(fr, ov, y, alpha=1.0):
        a = (ov[:, :, 3:4].astype(np.uint16) * int(alpha * 255)) // 255
        roi = fr[y:y + ov.shape[0]]
        roi[:] = ((ov[:, :, :3] * a + roi * (255 - a)) // 255).astype(np.uint8)

    br = Image.new("RGBA", (RW, 80), (0, 0, 0, 0)); bd = ImageDraw.Draw(br); sf_ = pop(30, "Bold")
    tt = "Jardinería Actual"; bw = bd.textlength(tt, font=sf_)
    bd.rounded_rectangle([(RW - bw) / 2 - 22, 14, (RW + bw) / 2 + 22, 66], 26, fill=(34, 66, 40, 215))
    bd.text(((RW - bw) / 2, 18), tt, font=sf_, fill="white"); BRAND = np.array(br)
    cta_l = Image.new("RGBA", (RW, 200), (0, 0, 0, 0)); cd = ImageDraw.Draw(cta_l); F2 = pop(58, "Bold")
    pre, key = "Comenta ", "GUÍA"; cw = cd.textlength(pre + key, font=F2)
    cd.rounded_rectangle([(RW - cw) / 2 - 40, 30, (RW + cw) / 2 + 40, 150], 60, fill=(34, 66, 40, 240))
    cd.text(((RW - cw) / 2, 50), pre, font=F2, fill="white")
    cd.text(((RW - cw) / 2 + cd.textlength(pre, font=F2), 50), key, font=F2, fill=GOLD); CTA = np.array(cta_l)

    HOOK = None
    if hook:  # titular grande en el primer plano: el resultado se entiende en el primer segundo
        hl = Image.new("RGBA", (RW, 420), (0, 0, 0, 0)); hd_ = ImageDraw.Draw(hl)
        fh, ls = fit(hd_, hook, lambda z: pop(z, "Bold"), 92, RW - 160, 3)
        lh = fh.size + 18; y = (420 - lh * len(ls)) // 2
        bw_ = max(hd_.textlength(l, font=fh) for l in ls)
        hd_.rounded_rectangle([(RW - bw_) / 2 - 40, y - 26, (RW + bw_) / 2 + 40, y + lh * len(ls) + 16], 40, fill=(34, 66, 40, 235))
        for l in ls:
            center(hd_, y, l, fh, GOLD); y += lh
        HOOK = np.array(hl)
    N = int(round(total * FPS))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{RW}x{RH}",
                           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    XF = 0.4
    for f in range(N):
        tt_ = f / FPS
        si = max(i for i, s in enumerate(segs) if s[3] <= tt_ + 1e-9)
        st = segs[si][3]
        hi = max(i for i, s in enumerate(shots) if s[2] <= tt_ + 1e-9)
        p, mv, hs, hd = shots[hi]
        fr = kb(cache[p], min(1.0, (tt_ - hs) / hd), mv)
        if hi + 1 < len(shots) and tt_ > hs + hd - XF and shots[hi + 1][0] != p:
            n = shots[hi + 1]; a = (tt_ - (hs + hd - XF)) / XF
            fr = cv2.addWeighted(fr, 1 - a, kb(cache[n[0]], 0.0, n[1]), a, 0)
        fr = np.ascontiguousarray(fr)
        blend(fr, BRAND, 70)
        if HOOK is not None and tt_ < segs[0][4]:
            blend(fr, HOOK, 180, min(1.0, (segs[0][4] - tt_) / 0.3))
        cur = [w for w in words if w[0] <= tt_ < w[1]]
        if cur:
            ch = next(c for c in chunks if cur[0] in c); blend(fr, caption(ch, ch.index(cur[0])), 1240)
        if cta and si == len(segs) - 1 and tt_ > st + 0.6:
            blend(fr, CTA, 1500, min(1.0, (tt_ - st - 0.6) / 0.3))
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    os.remove(wav)
    return total
