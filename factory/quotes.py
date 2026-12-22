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
    words = [(w, w.lower().strip(".,;:!?") in em) for w in q["main"].split()]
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


def make(publish=True):
    os.makedirs(OUT, exist_ok=True)
    bank = json.load(open(BANK))
    used = json.load(open(USED)) if os.path.exists(USED) else []
    left = [q for q in bank if q["main"] not in used]
    if len(left) < 15:
        bank = refill(bank); left = [q for q in bank if q["main"] not in used]
    if not left:
        used = used[-20:]; left = [q for q in bank if q["main"] not in used]
    q = random.Random().choice(left)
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
    asset = buffer.upload_image(path, org)
    text = f"{q['lead']} {q['main']}".strip() + "\n\n#oneclimbs #mindset #discipline"
    for ch in chans:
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
            make(publish="--no-publish" not in sys.argv)
        except SystemExit as e:
            if e.code not in (0, None):
                import notify
                notify.send(f"❌ One Climbs (frases): {e}")
            raise
    elif cmd == "sheet":
        sheet()
    else:
        print(__doc__)
