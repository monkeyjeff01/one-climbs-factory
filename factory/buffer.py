"""Minimal Buffer API client: list channels, upload a video file, create posts.
Docs: https://developers.buffer.com  (GraphQL at https://api.buffer.com, uploads at https://uploads.buffer.com)
"""
import base64, json, os, time, urllib.request, urllib.error

API = "https://api.buffer.com"
UPLOADS = "https://uploads.buffer.com/uploads"


def _key():
    k = os.environ.get("BUFFER_API_KEY", "").strip()
    if not k:
        raise SystemExit("Falta el secreto BUFFER_API_KEY en GitHub (Settings > Secrets and variables > Actions).")
    return k


def _request(url, data=None, headers=None, method="POST"):
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            body = r.read().decode() or "{}"
            return r.status, json.loads(body)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} en {url}: {e.read().decode()[:800]}")


def gql(query, variables=None):
    status, out = _request(API, json.dumps({"query": query, "variables": variables or {}}).encode(),
                           {"Content-Type": "application/json", "Authorization": f"Bearer {_key()}"})
    if out.get("errors"):
        raise RuntimeError("Error de Buffer: " + json.dumps(out["errors"])[:800])
    return out["data"]


def organizations():
    return gql("query GetOrganizations { account { organizations { id name } } }")["account"]["organizations"]


def channels(org_id):
    q = """query GetChannels($organizationId: OrganizationId!) {
      channels(input: { organizationId: $organizationId }) { id name service }
    }"""
    return gql(q, {"organizationId": org_id})["channels"]


def upload_video(path, org_id):
    """Single-request tus upload. Returns the asset id."""
    size = os.path.getsize(path)
    b64 = lambda s: base64.b64encode(s.encode()).decode()
    meta = f"filename {b64(os.path.basename(path))},organizationId {b64(org_id)}"
    with open(path, "rb") as f:
        data = f.read()
    status, out = _request(UPLOADS, data, {
        "Authorization": f"Bearer {_key()}", "Tus-Resumable": "1.0.0",
        "Content-Type": "application/offset+octet-stream", "Upload-Length": str(size), "Upload-Metadata": meta})
    asset = out.get("asset", out)
    if "id" not in asset:
        raise RuntimeError("Buffer no devolvió un id de video: " + json.dumps(out)[:500])
    return asset["id"], asset.get("status", "processing")


def _still_processing(msg):
    """True only while Buffer is still processing the video. (A plain "ready" test also matched "already",
    which turned "Limit reached: you have already scheduled..." into 30 minutes of pointless retries.)"""
    m = msg.lower()
    if "limit" in m or "maximum" in m:
        return False
    return "processing" in m or "not ready" in m or "still being processed" in m


def create_post(channel, text, asset_id, title, draft=False, ai_generated=False, long=False, thumb_ms=1500):
    service = channel["service"]
    meta = {}
    if service == "youtube":
        meta = {"youtube": {"title": title[:100], "privacy": "public", "type": "regularVideo" if long else "short", "madeForKids": False,
                            "categoryId": "22", "notifySubscribers": True, "isAiGenerated": ai_generated}}
    elif service == "tiktok":
        meta = {"tiktok": {"title": title[:90], "isAiGenerated": ai_generated}}
    elif service == "facebook":
        meta = {"facebook": {"type": "post" if long else "reel"}}
    q = """mutation CreatePost($input: CreatePostInput!) {
      createPost(input: $input) {
        ... on PostActionSuccess { post { id } }
        ... on MutationError { message }
      }
    }"""
    inp = {"text": text, "channelId": channel["id"], "schedulingType": "automatic", "mode": "shareNow",
           "assets": [{"video": {"id": asset_id, "metadata": {"thumbnailOffset": thumb_ms}}}], "metadata": meta}
    if draft:
        inp["saveToDraft"] = True; inp["mode"] = "addToQueue"
    # the asset may still be processing: retry with growing waits (5 s, 10 s, ... max 60 s)
    wait = 5
    tries = 40 if long else 12
    last = ""          # a 100+ MB long video can take 20-30 min in Buffer
    for attempt in range(tries):
        try:
            res = gql(q, {"input": inp})["createPost"]
            if "post" in res:
                return res["post"]["id"]
            msg = res.get("message", "")
            if not _still_processing(msg):
                raise RuntimeError(msg)
            last = msg
        except RuntimeError as e:
            if attempt == tries - 1 or not _still_processing(str(e)):
                raise
        time.sleep(wait); wait = min(wait * 2, 60)
    raise RuntimeError("El video no terminó de procesarse en Buffer. Último mensaje: " + last)


def upload_image(path, org_id):
    """Same tus upload as the videos; returns the asset id."""
    aid, _ = upload_video(path, org_id)
    return aid


def create_image_post(channel, text, asset_id, alt):
    q = """mutation CreatePost($input: CreatePostInput!) {
      createPost(input: $input) {
        ... on PostActionSuccess { post { id } }
        ... on MutationError { message }
      }
    }"""
    inp = {"text": text, "channelId": channel["id"], "schedulingType": "automatic", "mode": "shareNow",
           "assets": [{"image": {"id": asset_id, "metadata": {"altText": alt[:400]}}}],
           "metadata": {"facebook": {"type": "post"}}}
    wait = 5
    for attempt in range(10):
        res = gql(q, {"input": inp})["createPost"]
        if "post" in res:
            return res["post"]["id"]
        msg = res.get("message", "")
        if "process" not in msg.lower() and "ready" not in msg.lower():
            raise RuntimeError(msg)
        time.sleep(wait); wait = min(wait * 2, 60)
    raise RuntimeError("La imagen no terminó de procesarse en Buffer.")
