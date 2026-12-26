"""Reel de Habla Dios a partir de clips de Flow (Veo): une los clips, añade un eco suave a la voz,
pone el cierre "Te habla… Dios" (texto + voz grave con reverb) y lo programa en la página.

Uso: flow_reel.py "URL1,URL2" "AAAA-MM-DD HH:MM"   (hora RD)
Variables: CAPTION (texto del post), TITLE (opcional), NO_POST=1 para solo hacer el video.
"""
import datetime as dt, os, subprocess, sys, urllib.request
import cairocffi as cairo
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import text_reel as TR

W, H, FPS = 1080, 1920, 30
OUT = os.path.join(os.path.dirname(HERE), "out", "habla")
os.makedirs(OUT, exist_ok=True)


def run(*a):
    subprocess.run(list(a), check=True)


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).decode().strip())


def closing_png(bg, path):
    """Ultimo fotograma oscurecido con "Te habla… / Dios" como en los reels de texto."""
    s = cairo.ImageSurface.create_from_png(bg)
    c = cairo.Context(s)
    c.set_source_rgba(0, 0, 0, 0.62); c.paint()
    cs = 104
    c.select_font_face(TR.SERIF, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(cs)
    p1 = "Te habla…"; w1 = c.text_extents(p1)[4]
    yc = H * 0.45
    c.move_to((W - w1) / 2, yc); c.set_source_rgb(1, 1, 1); c.show_text(p1)
    c.select_font_face(TR.SERIF, cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(cs * 1.25)
    w2 = c.text_extents("Dios")[4]
    y2 = yc + cs * 1.35
    rg = cairo.RadialGradient(W / 2, y2 - cs * 0.4, 0, W / 2, y2 - cs * 0.4, 320)
    rg.add_color_stop_rgba(0, *TR.GOLD, 0.25); rg.add_color_stop_rgba(1, *TR.GOLD, 0)
    c.set_source(rg); c.paint()
    c.move_to((W - w2) / 2, y2); c.set_source_rgb(*TR.GOLD); c.show_text("Dios")
    s.write_to_png(path)


def build(urls, out):
    parts = []
    for i, u in enumerate(urls):
        raw = f"{OUT}/clip{i}.mp4"
        urllib.request.urlretrieve(u, raw)
        norm = f"{OUT}/norm{i}.mp4"
        run("ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-vf",
            f"scale={W}:{H}:flags=lanczos,fps={FPS},format=yuv420p", "-af", "aresample=48000,aformat=channel_layouts=stereo",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", norm)
        parts.append(norm)
    # cierre
    last = f"{OUT}/last.png"
    run("ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.1", "-i", parts[-1], "-frames:v", "1", last)
    card = f"{OUT}/card.png"
    closing_png(last, card)
    voice = TR.speak([TR.CLOSING_SAY], f"{OUT}/close")
    cd = 3.2
    vin = ["-f", "lavfi", "-t", f"{cd}", "-i", "anullsrc=r=48000:cl=stereo"] if not voice else ["-i", voice[0][0]]
    run("ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-t", f"{cd}", "-i", card, *vin,
        "-vf", "fade=t=in:d=0.5,format=yuv420p", "-af", f"adelay=300|300,apad,atrim=0:{cd},aresample=48000,aformat=channel_layouts=stereo",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{OUT}/close.mp4")
    parts.append(f"{OUT}/close.mp4")
    lst = f"{OUT}/list.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    joined = f"{OUT}/joined.mp4"
    run("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", joined)
    # eco de catedral suave sobre todo el audio (identidad de Habla Dios)
    ir = f"{OUT}/ir.wav"
    TR.reverb_ir(ir)
    d = dur(joined)
    run("ffmpeg", "-y", "-loglevel", "error", "-i", joined, "-i", ir, "-filter_complex",
        f"[0:a]asplit[dry][w];[w][1:a]afir=dry=0:wet=1,highpass=f=180,volume=0.35[rv];"
        f"[dry][rv]amix=inputs=2:normalize=0,atrim=0:{d:.2f},loudnorm=I=-15:TP=-1.5[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out)
    print("Video listo:", out, f"{dur(out):.1f} s")


def post(out, when, caption, title):
    import schedule as S
    t = dt.datetime.strptime(when, "%Y-%m-%d %H:%M").replace(tzinfo=S.RD)
    pt = S.page_token()
    r = S.http("POST", f"{S.GRAPH}/{S.CFG['page_id']}/videos",
               {"title": title[:90], "description": caption, "published": "false",
                "scheduled_publish_time": str(int(t.timestamp())), "access_token": pt}, {"source": out}, timeout=1800)
    print("Programado:", when, r)


if __name__ == "__main__":
    urls = [u.strip() for u in sys.argv[1].split(",") if u.strip()]
    when = sys.argv[2]
    out = f"{OUT}/flow_reel.mp4"
    build(urls, out)
    cap = os.environ.get("CAPTION", "")
    if os.environ.get("NO_POST") != "1":
        post(out, when, cap, os.environ.get("TITLE") or cap.split("\n")[0])
