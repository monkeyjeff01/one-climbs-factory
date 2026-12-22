"""Writes a new long (8-12 min) One Climbs story with Gemini and saves it to narration/long/queue/<id>.json.
Needs the GitHub secret GEMINI_API_KEY. Prints the path of the new script. Checks the result and asks again
(up to 4 times) when it doesn't follow the rules."""
import json, os, random, re, sys, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, "narration", "long", "queue")
USED = os.path.join(ROOT, "state", "long_used.json")
MODELS = ["gemini-2.5-flash", "gemini-flash-latest", "gemini-2.0-flash"]

SCENES = {"hook": "hero holds up / presents the idea (start of the story)", "talk": "hero standing, reacting",
          "walk": "hero walking", "sad": "hero sitting on the floor, down", "phone": "hero looking at a phone",
          "read": "hero reading / writing", "lift": "hero lifting weights", "crowd": "hero facing a group of 3 people (others laugh, judge, talk to him)",
          "alarm": "hero in bed with an alarm clock", "sit_up": "hero sitting up in bed", "desk": "hero at a desk working late",
          "wake_early": "hero waking up rested", "run": "hero running", "friends": "hero with 1-2 friendly people (hug, help, talk)",
          "summit": "hero celebrating, arms up", "closing": "hero talking straight to the viewer (only the final chapter)"}
SETTINGS = ["park", "park_night", "gym", "bedroom", "club", "street", "office", "rooftop", "beach", "hospital", "church", "school", "kitchen"]
EMOS = ["calm", "smile", "joy", "proud", "frustrated", "angry", "sad", "crying", "envy", "anxious", "despair", "tired", "smug", "surprised", "doubt", "love"]
TOPICS = ["saving money", "quitting a bad habit", "a failed business and starting over", "learning a skill late in life",
          "a father and son who stopped talking", "fear of public speaking", "losing weight the slow way", "a friendship that saved someone",
          "forgiving someone", "a student everyone gave up on", "waking up early", "leaving a toxic job", "caring for a sick parent",
          "a musician nobody believed in", "moving to a new country", "beating anxiety one day at a time", "a coach who changed a kid's life",
          "an old man who started running at 70", "a single mom going back to school", "a gamer who turned his hobby into a career",
          "the power of saying no", "a promise to a dying grandfather", "learning to swim as an adult", "building a small business from a kitchen",
          "being the last one picked and becoming the captain", "rebuilding after a breakup", "a teacher who never gave up",
          "walking 10,000 steps a day", "writing one page a day", "a twin who always lived in the shadow of the other"]


def ask(prompt, key):
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"responseMimeType": "application/json", "temperature": 1.0, "maxOutputTokens": 16000}}).encode()
    last = None
    for m in MODELS:
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", body,
                                     {"Content-Type": "application/json", "x-goog-api-key": key})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                out = json.loads(r.read())
            txt = "".join(p.get("text", "") for p in out["candidates"][0]["content"]["parts"])
            return txt, m
        except urllib.error.HTTPError as e:
            last = f"{m}: HTTP {e.code} {e.read().decode()[:300]}"
        except Exception as e:
            last = f"{m}: {e}"
        print("modelo falló ->", last, flush=True)
    raise RuntimeError(last)


def prompt_for(topic, used_titles, example):
    return f"""You write scripts for "One Climbs", a faceless YouTube channel of animated stick-figure stories (English).
Write ONE new long story (8 to 11 minutes when narrated) about: {topic}.
Do NOT reuse any of these titles or their ideas: {json.dumps(used_titles[-40:])}

STYLE: emotional, simple words, short punchy sentences, a narrator telling the story of ONE main character (give them a first name).
Real-life struggles, specific details (numbers, places, small moments), dialogue lines from other people, a fall in the middle,
a turning point, a strong ending and a lesson. No violence, no politics, no religion, no brands, no real people. Family friendly.

STRUCTURE (each chapter 12-22 lines):
- Cold open (no chapter): 6-9 lines that hook the viewer and promise the payoff.
- 7 to 9 chapters titled "CHAPTER N · TITLE" (2-4 words, uppercase), with a real arc: problem, first try, hard part, failure, doubters, change, big moment, result.
- A final chapter titled "THE LESSON" of 6-8 lines where the hero speaks to the viewer, ending with a question for the comments and "I'll see you in the next climb."

EACH LINE is one JSON object:
  "text": what the narrator says (4 to 18 words, ONE sentence or two very short ones),
  "scene": one of {json.dumps(list(SCENES))}  (meaning: {json.dumps(SCENES)}),
  "setting": one of {json.dumps(SETTINGS)},
  "emo": the hero's face, one of {json.dumps(EMOS)},
  optional "label": a short on-screen stamp like "DAY 1", "MONTH 3", "$1,000" (max 14 characters, use it every 4-8 lines),
  optional "shot": "wide" | "close" | "extreme" (only for key moments),
  optional "speaker": "sam" when the HERO says the line out loud (dialogue, or every line of THE LESSON),
                      "other" when ANOTHER person says it out loud (use scene "crowd", "friends" or "phone" for those).
  optional "chapter": put the chapter title on the FIRST line of each chapter.
Narration lines have NO speaker. Inner thoughts have NO speaker. Use "closing" scene only in THE LESSON.
TOTAL: 170 to 220 lines, 1300 to 1700 words.

Return ONLY this JSON:
{{"id": "long_<short_snake_case>", "title": "<YouTube title, max 70 chars, curiosity, e.g. What If You ... for 365 Days?>",
 "cta": "<question for comments + 👇>", "description": "<2 lines for YouTube, the second ends with 3 hashtags>",
 "tags": ["<10-15 tags>"],
 "thumb": {{"left": "<before, max 10 chars>", "right": "<after, max 10 chars>", "text": "<2-3 big words>",
   "left_emo": "<emo>", "right_emo": "<emo>", "left_set": "<setting>", "right_set": "<setting>", "left_scene": "sad|phone|desk|talk", "right_scene": "summit|lift|talk|friends"}},
 "lines": [ ... ]}}

Here is the beginning of a good script, for the format and tone only (do not copy it):
{example}"""


def check(d):
    errs = []
    L = d.get("lines") or []
    words = sum(len(str(l.get("text", "")).split()) for l in L)
    if not (150 <= len(L) <= 240): errs.append(f"lines={len(L)} (need 170-220)")
    if not (1150 <= words <= 1900): errs.append(f"words={words} (need 1300-1700)")
    ch = [l["chapter"] for l in L if l.get("chapter")]
    if len(ch) < 7: errs.append(f"chapters={len(ch)} (need 8-10)")
    if not ch or ch[-1] != "THE LESSON": errs.append("last chapter must be THE LESSON")
    if not d.get("title") or len(d["title"]) > 100: errs.append("bad title")
    return errs, words


def fix(d):
    """Coerce small mistakes instead of failing the whole story."""
    for l in d["lines"]:
        l["text"] = re.sub(r"\s+", " ", str(l.get("text", ""))).strip()
        if l.get("scene") not in SCENES: l["scene"] = "talk"
        if l.get("setting") not in SETTINGS: l["setting"] = "street"
        if l.get("emo") not in EMOS: l["emo"] = "calm"
        if l.get("speaker") not in ("sam", "other"): l.pop("speaker", None)
        if l.get("shot") not in ("wide", "close", "extreme", "medium"): l.pop("shot", None)
        if l.get("label"): l["label"] = str(l["label"]).upper()[:14]
        if l.get("chapter"): l["chapter"] = str(l["chapter"]).upper().replace(" - ", " · ").replace(": ", " · ")[:40]
        if l.get("speaker") == "other" and l["scene"] not in ("crowd", "friends", "phone"): l["scene"] = "friends"
    inl = False
    for l in d["lines"]:
        if l.get("chapter") == "THE LESSON": inl = True
        if inl: l["scene"] = "closing"; l["setting"] = "rooftop"; l["speaker"] = "sam"
        elif l["scene"] == "closing": l["scene"] = "talk"
    th = d.setdefault("thumb", {})
    for k, ok, dv in (("left_emo", EMOS, "sad"), ("right_emo", EMOS, "joy"), ("left_set", SETTINGS, "bedroom"), ("right_set", SETTINGS, "rooftop")):
        if th.get(k) not in ok: th[k] = dv
    if th.get("left_scene") not in ("sad", "phone", "desk", "talk"): th["left_scene"] = "sad"
    if th.get("right_scene") not in ("summit", "lift", "talk", "friends"): th["right_scene"] = "summit"
    for k, dv in (("left", "BEFORE"), ("right", "AFTER"), ("text", "ONE HABIT")):
        th[k] = str(th.get(k) or dv).upper()[:14 if k != "text" else 22]
    d["id"] = re.sub(r"[^a-z0-9_]", "", str(d.get("id", "")).lower()) or "long_story"
    if not d["id"].startswith("long_"): d["id"] = "long_" + d["id"]
    d["format"] = "16:9"
    return d


def main():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise SystemExit("Falta el secreto GEMINI_API_KEY.")
    used = json.load(open(USED)) if os.path.exists(USED) else []
    used_titles = [u.get("title", "") for u in used]
    os.makedirs(QUEUE, exist_ok=True)
    for f in os.listdir(QUEUE):
        if f.endswith(".json"):
            used_titles.append(json.load(open(os.path.join(QUEUE, f))).get("title", ""))
    ex_p = os.path.join(ROOT, "narration", "long", "long_one_promise.json")
    ex = json.load(open(ex_p)) if os.path.exists(ex_p) else {"lines": []}
    example = json.dumps({k: ex[k] for k in ("title", "cta") if k in ex} | {"lines": ex["lines"][:26]}, ensure_ascii=False)
    rnd = random.Random()
    done_topics = {u.get("topic") for u in used}
    topics = [t for t in TOPICS if t not in done_topics] or TOPICS
    topic = rnd.choice(topics)
    for attempt in range(4):
        txt, model = ask(prompt_for(topic, used_titles, example), key)
        try:
            d = json.loads(txt[txt.find("{"): txt.rfind("}") + 1])
        except Exception as e:
            print("JSON inválido:", e); continue
        d = fix(d)
        errs, words = check(d)
        print(f"intento {attempt + 1} ({model}): {len(d['lines'])} líneas, {words} palabras", errs or "OK", flush=True)
        if not errs:
            d["topic"] = topic
            p = os.path.join(QUEUE, d["id"] + ".json")
            if os.path.exists(p): d["id"] += f"_{rnd.randint(10, 99)}"; p = os.path.join(QUEUE, d["id"] + ".json")
            json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
            print(p)
            return p
    raise SystemExit("Gemini no escribió una historia válida en 4 intentos.")


if __name__ == "__main__":
    main()
