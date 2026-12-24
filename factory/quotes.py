"""One Climbs quote cards for Facebook (2 a day): a small sans-serif lead line and a big serif quote with one word
in italics, on a calm background (black most days, sometimes cream or navy). Original quotes from
factory/quotes_bank.json; when fewer than 15 are left and GEMINI_API_KEY exists, Gemini writes 30 more.
  python factory/quotes.py make [--no-publish]   -> out/quote.png, then posts it to the Facebook page through Buffer
  python factory/quotes.py sheet                 -> out/quotes_sheet.png (preview of 6 cards)"""
import json, os, random, re, sys
import cairocffi as cairo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "factory"))
BANK = os.path.join(ROOT, "factory", "quotes_bank.json")
USED = os.path.join(ROOT, "state", "quotes_used.json")
OUT = os.path.join(ROOT, "out")
W = H = 1080
THEMES = [  # (background, lead colour, quote colour, weight)
    ((0.0, 0.0, 0.0), (0.72, 0.72, 0.72), (0.96, 0.96, 0.95), 6),     # black (like the reference)
    ((0.95, 0.93, 0.88), (0.42, 0.40, 0.37), (0.10, 0.10, 0.10), 2),  # cream
    ((0.05, 0.08, 0.15), (0.62, 0.68, 0.78), (0.95, 0.95, 0.97), 2),  # navy
]


def wrap(cr, words, maxw):
    lines, cur = [], []
    for w in words:
        test = cur + [w]
        cr.select_font_face("Instrument Serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        if cur and cr.text_extents(" ".join(x for x, _ in test))[4] > maxw:
            lines.append(cur); cur = [w]
        else:
            cur = test
    lines.append(cur)
    return lines


def card(q, path, seed=0):
    r = random.Random(seed)
    bg, lead_c, main_c = r.choices([t[:3] for t in THEMES], weights=[t[3] for t in THEMES])[0]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cr = cairo.Context(surf)
    cr.set_source_rgb(*bg); cr.paint()
    q = dict(q, main=q["main"].replace("'", "’"), lead=q.get("lead", "").replace("'", "’"))
    em = {w.lower().strip(".,;:!?") for w in q.get("em", "").split()}
    words = [(w, w.lower().strip(".,;:!?’") in em) for w in q["main"].split()]
    x0, maxw = 210, 660
    size = 64
    while True:
        cr.set_font_size(size)
        lines = wrap(cr, words, maxw)
        if len(lines) <= 5 or size <= 44:
            break
        size -= 4
    lh = size * 1.12
    lead_size = max(22, int(size * 0.36))
    block = lead_size * 3.4 + lh * len(lines)
    y = H / 2 - block / 2 + lead_size
    if q.get("lead"):
        cr.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(lead_size)
        cr.set_source_rgb(*lead_c); cr.move_to(x0, y); cr.show_text(q["lead"])
    y += lead_size * 3.4
    for ln in lines:
        x = x0
        for k, (w, it) in enumerate(ln):
            cr.select_font_face("Instrument Serif", cairo.FONT_SLANT_ITALIC if it else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
            cr.set_font_size(size); cr.set_source_rgb(*main_c)
            cr.move_to(x, y); cr.show_text(w + (" " if k < len(ln) - 1 else ""))
            x = cr.get_current_point()[0]
        y += lh
    cr.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(20)
    cr.set_source_rgba(*lead_c, 0.55); cr.move_to(x0, H - 90); cr.show_text("One Climbs")
    surf.write_to_png(path)


def layout(cr, q, x0, maxw, size0, max_lines):
    words = [(w, w.lower().strip(".,;:!?’'") in q["_em"]) for w in q["main"].split()]
    size = size0
    while True:
        cr.set_font_size(size)
        lines = wrap(cr, words, maxw)
        if len(lines) <= max_lines or size <= 40:
            return lines, size
        size -= 4


def reel(q, path, seed=0):
    """9:16 animated version (~10-13 s): lead line fades in, then the quote appears word by word, holds, fades out.
    Music: a random part of the channel song, at a calm level."""
    import subprocess
    r = random.Random(seed)
    bg, lead_c, main_c = r.choices([t[:3] for t in THEMES], weights=[t[3] for t in THEMES])[0]
    q = dict(q, main=q["main"].replace("'", "’"), lead=q.get("lead", "").replace("'", "’"))
    q["_em"] = {w.lower().strip(".,;:!?") for w in q.get("em", "").split()}
    RW, RH, FPS = 1080, 1920, 30
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, RW, RH); cr = cairo.Context(surf)
    cr.select_font_face("Instrument Serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    x0, maxw = 120, 840
    lines, size = layout(cr, q, x0, maxw, 84, 6)
    lh = size * 1.14; lead_size = max(30, int(size * 0.4))
    block = lead_size * 3.4 + lh * len(lines)
    y_lead = RH / 2 - block / 2 + lead_size
    nwords = sum(len(l) for l in lines)
    t_words = 1.3; step = 0.2
    total = round(t_words + nwords * step + 4.5, 2)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{RW}x{RH}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", path + ".v.mp4"],
                          stdin=subprocess.PIPE)
    ease = lambda u: 1 - (1 - max(0, min(1, u))) ** 3
    for i in range(int(total * FPS)):
        t = i / FPS
        z = 1 + 0.03 * t / total                       # very slow push-in
        cr.save(); cr.set_source_rgb(*bg); cr.paint()
        cr.translate(RW / 2, RH / 2); cr.scale(z, z); cr.translate(-RW / 2, -RH / 2)
        if q.get("lead"):
            a = ease(t / 0.8)
            cr.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(lead_size)
            cr.set_source_rgba(*lead_c, a); cr.move_to(x0, y_lead + 12 * (1 - a)); cr.show_text(q["lead"])
        y = y_lead + lead_size * 3.4; k = 0
        for ln in lines:
            x = x0
            for j, (w, it) in enumerate(ln):
                a = ease((t - t_words - k * step) / 0.45)
                cr.select_font_face("Instrument Serif", cairo.FONT_SLANT_ITALIC if it else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
                cr.set_font_size(size)
                txt = w + (" " if j < len(ln) - 1 else "")
                if a > 0:
                    cr.set_source_rgba(*main_c, a); cr.move_to(x, y + 18 * (1 - a)); cr.show_text(txt)
                x += cr.text_extents(txt)[4]; k += 1
            y += lh
        cr.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(30)
        cr.set_source_rgba(*lead_c, 0.55 * ease((t - 1.0) / 1.0)); cr.move_to(x0, RH - 220); cr.show_text("One Climbs")
        cr.restore()
        fo = max(0.0, (t - (total - 0.6)) / 0.6)
        if fo > 0:
            cr.set_source_rgba(0, 0, 0, min(1, fo)); cr.paint()
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()
    track = os.path.join(ROOT, json.load(open(os.path.join(ROOT, "config.json"))).get("music_track", ""))
    if os.path.isfile(track):
        st = r.choice(range(0, 160, 4))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", path + ".v.mp4", "-ss", str(st), "-i", track, "-map", "0:v", "-map", "1:a",
                        "-af", f"volume=0.8,afade=t=in:d=0.8,afade=t=out:st={total - 1.5:.2f}:d=1.5,loudnorm=I=-14:TP=-1.5",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.2f}", "-movflags", "+faststart", path], check=True)
        os.remove(path + ".v.mp4")
    else:
        os.replace(path + ".v.mp4", path)
    return total


def refill(bank):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return bank
    import gen_long
    have = [b["main"] for b in bank]
    prompt = (f"Write 30 NEW short original motivational quotes in English for the faceless page 'One Climbs' "
              f"(discipline, consistency, loneliness, self-respect, small habits, quiet strength, starting over, patience). "
              f"Each has: 'lead' = a short setup sentence (4-9 words), 'main' = the punchline (10-22 words), "
              f"'em' = ONE word from main to show in italics (the emotional key word). Tone: calm, deep, not cheesy, no hashtags, "
              f"no emojis, no famous people, not copied from anyone. Avoid these: {json.dumps(have[-60:])}. "
              f'Return ONLY a JSON array: [{{"lead": "...", "main": "...", "em": "..."}}]')
    try:
        txt, _ = gen_long.ask(prompt, key)
        new = json.loads(txt[txt.find("["): txt.rfind("]") + 1])
        ok = [n for n in new if isinstance(n, dict) and 6 <= len(str(n.get("main", "")).split()) <= 26 and n.get("em")]
        for n in ok:
            n["main"] = re.sub(r"\s+", " ", n["main"]).strip(); n["lead"] = str(n.get("lead", "")).strip()
        bank = bank + ok
        json.dump(bank, open(BANK, "w"), indent=1, ensure_ascii=False)
        print("Gemini añadió", len(ok), "frases")
    except Exception as e:  # noqa: BLE001
        print("Gemini no pudo escribir frases:", e)
    return bank


def make(publish=True, force_image=False):
    os.makedirs(OUT, exist_ok=True)
    bank = json.load(open(BANK))
    used = json.load(open(USED)) if os.path.exists(USED) else []
    left = [q for q in bank if q["main"] not in used]
    if len(left) < 15:
        bank = refill(bank); left = [q for q in bank if q["main"] not in used]
    if not left:
        used = used[-20:]; left = [q for q in bank if q["main"] not in used]
    q = random.Random().choice(left)
    fmt = json.load(open(os.path.join(ROOT, "config.json"))).get("quote_reel_until", "")
    as_reel = not force_image and bool(fmt) and __import__("datetime").datetime.utcnow().strftime("%Y-%m-%d") <= fmt
    if as_reel:
        path = os.path.join(OUT, "quote.mp4")
        secs = reel(q, path, seed=len(used))
        print(f"Reel de {secs} s")
    else:
        path = os.path.join(OUT, "quote.png")
        card(q, path, seed=len(used))
    print("Frase:", q["lead"], "|", q["main"])
    if not publish:
        return
    import buffer, notify
    org = buffer.organizations()[0]["id"]
    chans = [c for c in buffer.channels(org) if c["service"] == "facebook"]
    if not chans:
        raise SystemExit("No hay página de Facebook conectada en Buffer.")
    text = f"{q['lead']} {q['main']}".strip() + "\n\n#oneclimbs #mindset #discipline"
    for ch in chans:
        if as_reel:
            asset, _ = buffer.upload_video(path, org)
            pid = buffer.create_post(ch, text, asset, q["main"][:90], thumb_ms=8000)
        else:
            asset = buffer.upload_image(path, org)
            pid = buffer.create_image_post(ch, text, asset, q["main"])
        print(f"✅ facebook: post {pid}")
    used.append(q["main"]); json.dump(used[-1000:], open(USED, "w"), indent=0, ensure_ascii=False)
    notify.send(f"🖼 One Climbs publicó una frase en Facebook:\n{q['lead']} {q['main']}")


def sheet():
    bank = json.load(open(BANK))
    from PIL import Image
    tiles = []
    for i, q in enumerate(random.Random(3).sample(bank, 6)):
        p = os.path.join(OUT, f"_q{i}.png"); card(q, p, seed=i * 7 + 1); tiles.append(Image.open(p).resize((540, 540)))
    s = Image.new("RGB", (1620, 1080))
    for i, t in enumerate(tiles):
        s.paste(t, ((i % 3) * 540, (i // 3) * 540))
    s.save(os.path.join(OUT, "quotes_sheet.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "make":
        try:
            make(publish="--no-publish" not in sys.argv, force_image="--image" in sys.argv)
        except SystemExit as e:
            if e.code not in (0, None):
                import notify
                notify.send(f"❌ One Climbs (frases): {e}")
            raise
    elif cmd == "sheet":
        sheet()
    else:
        print(__doc__)
