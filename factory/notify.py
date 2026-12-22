"""Telegram notifications for the factories (one bot for all of them).
Needs the secret TELEGRAM_BOT_TOKEN. The chat is found automatically: just send "hola" to the bot once.
"""
import json, os, uuid, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAT_FILE = os.path.join(ROOT, "state", "telegram_chat.json")


def _token():
    return os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()


def _api(method, data=None, headers=None):
    req = urllib.request.Request(f"https://api.telegram.org/bot{_token()}/{method}", data=data, headers=headers or {})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())


def _chat_id():
    if os.path.exists(CHAT_FILE):
        return json.load(open(CHAT_FILE))["chat_id"]
    ups = _api("getUpdates").get("result", [])
    for u in reversed(ups):
        msg = u.get("message") or u.get("channel_post") or {}
        if msg.get("chat", {}).get("id"):
            cid = msg["chat"]["id"]
            json.dump({"chat_id": cid}, open(CHAT_FILE, "w"))
            return cid
    return None


def send(text, video=None):
    """Never breaks the factory: any Telegram problem is only printed."""
    if not _token():
        return
    try:
        cid = _chat_id()
        if cid is None:
            print("Telegram: escribe 'hola' a tu bot para que la fábrica encuentre tu chat."); return
        if video and os.path.exists(video) and os.path.getsize(video) < 48 * 1024 * 1024:
            b = uuid.uuid4().hex
            parts = []
            for k, v in (("chat_id", str(cid)), ("caption", text[:1000]), ("supports_streaming", "true")):
                parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="video"; filename="episodio.mp4"\r\n'
                         f'Content-Type: video/mp4\r\n\r\n'.encode() + open(video, "rb").read() + b"\r\n")
            parts.append(f"--{b}--\r\n".encode())
            _api("sendVideo", b"".join(parts), {"Content-Type": f"multipart/form-data; boundary={b}"})
        else:
            _api("sendMessage", json.dumps({"chat_id": cid, "text": text[:4000]}).encode(),
                 {"Content-Type": "application/json"})
    except Exception as e:  # noqa: BLE001
        print("Telegram no disponible:", e)


def send_audio(path, caption=""):
    """Sends an audio file (voice samples). Never breaks the factory."""
    if not _token() or not os.path.exists(path):
        return
    try:
        cid = _chat_id()
        if cid is None:
            return
        b = uuid.uuid4().hex
        parts = []
        for k, v in (("chat_id", str(cid)), ("caption", caption[:1000])):
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        name = os.path.basename(path)
        parts.append(f'--{b}\r\nContent-Disposition: form-data; name="audio"; filename="{name}"\r\n'
                     f'Content-Type: audio/mpeg\r\n\r\n'.encode() + open(path, "rb").read() + b"\r\n")
        parts.append(f"--{b}--\r\n".encode())
        _api("sendAudio", b"".join(parts), {"Content-Type": f"multipart/form-data; boundary={b}"})
    except Exception as e:  # noqa: BLE001
        print("Telegram no disponible:", e)


def send_photo(path, caption=""):
    """Sends a picture (thumbnails). Never breaks the factory."""
    if not _token() or not os.path.exists(path):
        return
    try:
        cid = _chat_id()
        if cid is None:
            return
        b = uuid.uuid4().hex
        parts = [f'--{b}\r\nContent-Disposition: form-data; name="chat_id"\r\n\r\n{cid}\r\n'.encode(),
                 f'--{b}\r\nContent-Disposition: form-data; name="caption"\r\n\r\n{caption[:1000]}\r\n'.encode(),
                 f'--{b}\r\nContent-Disposition: form-data; name="photo"; filename="thumb.png"\r\nContent-Type: image/png\r\n\r\n'.encode()
                 + open(path, "rb").read() + b"\r\n", f"--{b}--\r\n".encode()]
        _api("sendPhoto", b"".join(parts), {"Content-Type": f"multipart/form-data; boundary={b}"})
    except Exception as e:  # noqa: BLE001
        print("Telegram no disponible:", e)
