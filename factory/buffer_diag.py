"""Diagnose why a long video never becomes postable in Buffer. Uploads a file and creates a YouTube DRAFT
(nothing is published), printing every Buffer answer."""
import glob, json, sys, time
import buffer

path = (glob.glob("../dl/*.mp4") or [None])[0]
print("archivo:", path)
org = buffer.organizations()[0]["id"]
yt = [c for c in buffer.channels(org) if c["service"] == "youtube"][0]
aid, st = buffer.upload_video(path, org)
print("asset:", aid, st, flush=True)
q = """mutation CreatePost($input: CreatePostInput!) {
  createPost(input: $input) { ... on PostActionSuccess { post { id } } ... on MutationError { message } } }"""
inp = {"text": "Prueba (borrador)", "channelId": yt["id"], "schedulingType": "automatic", "mode": "addToQueue",
       "saveToDraft": True, "assets": [{"video": {"id": aid, "metadata": {"thumbnailOffset": 300}}}],
       "metadata": {"youtube": {"title": "Prueba borrador", "privacy": "private", "type": "regularVideo",
                                "madeForKids": False, "categoryId": "22"}}}
for i in range(30):
    try:
        res = buffer.gql(q, {"input": inp})["createPost"]
    except Exception as e:
        res = {"exception": str(e)[:600]}
    print(time.strftime("%H:%M:%S"), json.dumps(res)[:600], flush=True)
    if "post" in res:
        print("BORRADOR CREADO:", res["post"]["id"]); break
    time.sleep(40)
