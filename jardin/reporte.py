"""Jardineria Actual: reporte de alcance de lo publicado (para revisar que funciona y que no).

  python jardin/reporte.py  ->  reporte/jardin.json

Secretos: FB_USER_TOKEN."""
import json, os, sys, time, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lote import http, page_token, GRAPH, PAGE_ID

POST_METRICS = ["post_impressions_unique", "post_impressions", "post_media_view", "post_total_media_view_unique",
                "post_impressions_organic_unique", "post_impressions_fan_unique", "post_impressions_nonviral_unique",
                "post_clicks", "post_reactions_by_type_total"]
VIDEO_METRICS = ["total_video_views", "total_video_views_unique", "total_video_impressions_unique",
                 "total_video_avg_time_watched", "total_video_complete_views", "blue_reels_play_count",
                 "post_impressions_unique", "fb_reels_total_plays"]
PAGE_METRICS = ["page_follows", "page_daily_follows_unique", "page_daily_unfollows_unique", "page_impressions_unique",
                "page_media_view", "page_post_engagements", "page_views_total"]


def get(path, pt, **q):
    q["access_token"] = pt
    return http("GET", f"{GRAPH}/{path}?" + urllib.parse.urlencode(q))


def metric(obj, name, pt, edge="insights"):
    try:
        r = get(f"{obj}/{edge}", pt, metric=name)
        d = r.get("data") or []
        if d:
            v = d[0].get("values") or [{}]
            return v[-1].get("value", d[0].get("total_value"))
        return None
    except Exception as e:
        return "ERR " + str(e)[:90]


def main():
    pt = page_token()
    out = {"generated": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())}
    try:
        info = get(PAGE_ID, pt, fields="name,followers_count,fan_count")
    except Exception as e:
        info = {"err": str(e)[:150]}
    out["page"] = info
    out["page_insights"] = {}
    for m in PAGE_METRICS:
        try:
            r = get(f"{PAGE_ID}/insights", pt, metric=m, period="day", since="2026-12-19", until=time.strftime("%Y-%m-%d"))
            out["page_insights"][m] = [(v.get("end_time", "")[:10], v.get("value")) for d in r.get("data", []) for v in d.get("values", [])]
        except Exception as e:
            out["page_insights"][m] = "ERR " + str(e)[:120]
    posts = []
    from lote import STATE_F
    state = json.load(open(STATE_F, encoding="utf-8"))["scheduled"]
    now = time.strftime("%Y-%m-%d %H:%M", time.gmtime(time.time() - 4 * 3600))
    for pid, s in sorted(state.items(), key=lambda x: x[1]["when"]):
        if s["when"] > now:
            continue
        row = {"id": pid, "when": s["when"], "kind": s["kind"], "fb": s["fb"]}
        try:
            if s["kind"] == "reel":
                row["v"] = {m: metric(s["fb"], m, pt, "video_insights") for m in VIDEO_METRICS}
                try:
                    row["info"] = get(s["fb"], pt, fields="post_id,permalink_url,length")
                except Exception as e:
                    row["info"] = "ERR " + str(e)[:120]
                psid = (row["info"] or {}).get("post_id") if isinstance(row["info"], dict) else None
            else:
                try:
                    psid = get(s["fb"], pt, fields="page_story_id").get("page_story_id")
                except Exception as e:
                    psid = None; row["info"] = "ERR " + str(e)[:120]
            if psid:
                if "_" not in psid:
                    psid = f"{PAGE_ID}_{psid}"
                row["post"] = psid
                row["m"] = {m: metric(psid, m, pt) for m in POST_METRICS}
        except Exception as e:
            row["err"] = str(e)[:200]
        posts.append(row)
    out["posts"] = posts
    try:
        out["reels_edge"] = get(f"{PAGE_ID}/video_reels", pt, limit=20, fields="id,created_time,description").get("data")
    except Exception as e:
        out["reels_edge"] = "ERR " + str(e)[:150]
    os.makedirs("reporte", exist_ok=True)
    json.dump(out, open("reporte/jardin.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("posts:", len(posts), "seguidores:", info.get("followers_count"))


if __name__ == "__main__":
    main()
