"""Generate a varied stair episode config. Usage: python3 generate.py out.json [seed] [history.json]
Mix: 70% short (20-30 s), 30% long (62 s). Avoids repeating a recent character combination."""
import json, random, sys, os

WINNERS = ["DISCIPLINE", "CONSISTENCY", "PATIENCE", "FOCUS", "HABITS", "HARD WORK", "COMMITMENT"]
ANTI = {  # name: (allowed fates, label colour)
    "OBSESSION": (["burnout", "relapse"], "#ff4b3e"),
    "TALENT": (["quit"], "#ffd34d"),
    "EXCUSES": (["quit"], "#9aa3ad"),
    "PROCRASTINATION": (["lag"], "#b48cff"),
    "DISTRACTION": (["phone"], "#6fc3ff"),
    "MOTIVATION": (["quit", "burnout"], "#ff9f43"),
    "LAZINESS": (["quit", "lag"], "#7f8c8d"),
    "DOUBT": (["lag", "quit"], "#a29bfe"),
    "EGO": (["relapse", "quit"], "#fd79a8"),
    "SHORTCUTS": (["burnout"], "#e17055"),
    "SOCIAL MEDIA": (["phone"], "#00cec9"),
}
END = {"burnout": "{n} burned out.", "relapse": "{n} kept falling.", "quit": "{n} quit.",
       "lag": "{n} is still waiting.", "phone": "{n} never looked up."}
HOOKS = [["{k} people. 1 staircase.", "Who makes it?"], ["Who reaches the top?", "Watch till the end"],
         ["{k} people. 365 days.", "Only one makes it."], ["Same stairs. Same start.", "Different endings."],
         ["Which one are you?", "Be honest."]]

def make(seed, history=()):
    r = random.Random(seed)
    for _ in range(50):
        long = r.random() < 0.3
        k = r.choice([3, 4]) if long else r.choice([2, 3, 3])
        win = r.choice(WINNERS)
        antis = r.sample(sorted(ANTI), k - 1)
        fates_ok = len({tuple(ANTI[a][0]) for a in antis}) == len(antis) and \
            len(set(f for a in antis for f in ANTI[a][0])) >= len(antis)
        if not fates_ok: continue
        key = "|".join(sorted([win] + antis))
        if key not in history: break
    T = 62.0 if long else float(r.choice([20, 22, 24, 26, 28]))
    steps = 40 if long else 18
    ride = T - 5.5                       # winner reaches the top ~5 s before the end
    chars = [{"name": win, "fate": "win", "speed": round(steps / ride, 3), "label": "#ffffff"}]
    used = set()
    antis = sorted(antis, key=lambda a: len(ANTI[a][0]))
    for a in antis:
        fates = [f for f in ANTI[a][0] if f not in used] or ANTI[a][0]
        fate = r.choice(fates); used.add(fate)
        c = {"name": a, "fate": fate, "label": ANTI[a][1]}
        if fate == "quit":
            fast = a in ("TALENT", "MOTIVATION", "EGO")
            c.update(speed=round(steps / ride * (2.0 if fast else 0.65), 3), t_event=round(ride * r.uniform(.15, .4), 1), decel=0.9)
        elif fate == "phone":
            c.update(speed=round(steps / ride * 1.3, 3), t_event=round(ride * r.uniform(.15, .3), 1), decel=0.6)
        elif fate == "lag":
            c.update(speed=round(steps / ride * 1.1, 3), t_event=round(T * .85, 1))
        elif fate == "burnout":
            c.update(speed=round(steps / ride * 2.2, 3), t_fast=round(ride * .15, 1), t_wound=round(ride * .12, 1),
                     t_event=round(ride * r.uniform(.35, .5), 1), lean=0.3, swing=0.9)
        elif fate == "relapse":
            nf = 5 if long else 2
            te = round(ride * .78, 1); falls = [round(te * (i + 1) / (nf + 1), 1) for i in range(nf)]
            c.update(speed=round(steps / ride * 1.8, 3), falls=falls, t_event=te, t_wound=round(falls[0] * .7, 1),
                     lean=0.3, swing=0.9)
        chars.append(c)
    hook = [h.format(k=k) for h in r.choice(HOOKS)]
    nums = ", ".join(str(i + 1) for i in range(k - 1)) + f" or {k}"
    ending = [END[c["fate"]].format(n=c["name"].capitalize()) for c in chars[1:]] + \
             [f"{win.capitalize()} arrived.", f"Which one are you? {nums}"]
    cfg = {"duration": T, "steps": steps, "characters": chars,
           "hook": hook, "hook_colors": ["#ffffff", chars[1]["label"]],
           "ending": ending, "ending_colors": [c["label"] for c in chars[1:]] + ["#ffffff", "#ffd34d"],
           "min_zoom": round(r.uniform(.5, .62), 2), "max_zoom": round(r.uniform(.85, 1.05), 2),
           "music": r.choice(["dark", "epic", "hope"]), "key": key}
    if long:
        days = ["DAY 1", "DAY 7", "DAY 30", "DAY 90", "DAY 150", "DAY 200", "DAY 300", "DAY 365"]
        cfg["step_labels"] = {str(s): d for s, d in zip([0, 5, 10, 16, 22, 28, 34, 39], days)}
        mids = []
        for c in chars[1:]:
            te = c.get("t_event", 30)
            if 6 < te < T - 8:
                mids.append({"t": round(te + 1.5, 1), "lines": [f"DAY {int(365 * te / T)}", END[c['fate']].format(n=c['name'].capitalize())],
                             "colors": ["#ffd34d", c["label"]]})
        mids.sort(key=lambda m: m["t"]); clean = []
        for m in mids:
            if not clean or m["t"] - clean[-1]["t"] > 4.5: clean.append(m)
        cfg["midtexts"] = clean
    else:
        cfg["step_labels"] = {"0": "DAY 1", "3": "DAY 7", "6": "DAY 30", "9": "DAY 90", "12": "DAY 180", "15": "DAY 300", "17": "DAY 365"}
    q = random.Random(seed).choice(["Who Reaches The Top?", "Who Makes It?", "Who Climbs First?", "Who Survives 365 Days?"])
    cfg["title"] = f"{win.title()} vs " + " vs ".join(a.title() for a in antis) + f": {q} 🪜 #shorts"
    cfg["description"] = f"{hook[0]} {hook[1]} Which one are you? Comment below.\n#discipline #selfimprovement #mindset #motivation #fyp"
    return cfg

if __name__ == "__main__":
    out = sys.argv[1]; seed = sys.argv[2] if len(sys.argv) > 2 else None
    hist_path = sys.argv[3] if len(sys.argv) > 3 else None
    hist = json.load(open(hist_path)) if hist_path and os.path.exists(hist_path) else []
    cfg = make(seed, set(hist[-60:]))
    json.dump(cfg, open(out, "w"), indent=1)
    if hist_path:
        hist.append(cfg["key"]); json.dump(hist, open(hist_path, "w"))
    print(cfg["title"], cfg["duration"])


# ---------------------------------------------------------------- scene: The Bridge
BRIDGE_PAIRS = [("PATIENCE", "SHORTCUTS", "#ff9f43"), ("DISCIPLINE", "SHORTCUTS", "#ff9f43"),
                ("CONSISTENCY", "QUICK FIXES", "#fd79a8"), ("HARD WORK", "LUCK", "#00cec9"),
                ("PATIENCE", "GREED", "#ffd34d"), ("DISCIPLINE", "IMPATIENCE", "#ff4b3e")]
BRIDGE_HOOKS = [["Two paths.", "Same goal."], ["The long way", "or the fast way?"], ["Same destination.", "Different paths."]]
BRIDGE_QUOTES = [["\"Why take", "the long way?\""], ["\"There's a", "faster way.\""], ["\"Watch this.", "I'll be first.\""]]
BRIDGE_TURNS = [["Some shortcuts", "don't hold."], ["Fast isn't", "the same as far."], ["What's built fast", "breaks fast."]]
BRIDGE_ENDS = [["There is no shortcut", "to anything worth having."], ["Slow progress", "is still progress."],
               ["The long way", "is the only way."]]


def make_bridge(seed, history=()):
    r = random.Random(f"bridge-{seed}")
    for _ in range(30):
        win, lose, col = r.choice(BRIDGE_PAIRS)
        key = f"bridge|{win}|{lose}"
        if key not in history: break
    end = r.choice(BRIDGE_ENDS)
    cfg = {"scene": "bridge", "duration": 26.0, "winner": win, "loser": lose, "loser_label": col,
           "characters": [{"name": win}, {"name": lose}],
           "hook": r.choice(BRIDGE_HOOKS), "hook_colors": ["#ffffff", "#ffd34d"],
           "mid": [{"t": 2.4, "lines": [], "colors": [col, col]},
                   {"t": 6.6, "lines": r.choice(BRIDGE_TURNS), "colors": ["#ffffff", col]},
                   {"t": 11.5, "lines": [f"{win.title()}:", "one step at a time."], "colors": ["#ffffff", "#ffffff"]}],
           "ending": end + ["Which one are you? 1 or 2"], "ending_colors": ["#ffffff", "#ffd34d", col],
           "music": r.choice(["dark", "epic", "hope"]), "key": key}
    q = r.choice(BRIDGE_QUOTES)
    cfg["mid"][0]["lines"] = [f"{lose.title()}: {q[0]}", q[1]]
    cfg["title"] = f"{lose.title()} vs {win.title()}: Who Crosses The Bridge? 🌉 #shorts"
    return cfg


# ---------------------------------------------------------------- scene: The Ladder
LADDER_PAIRS = [("CONSISTENCY", "MOTIVATION", "#ff9f43"), ("DISCIPLINE", "MOTIVATION", "#ff9f43"),
                ("HABITS", "HYPE", "#fd79a8"), ("CONSISTENCY", "EXCITEMENT", "#ffd34d"),
                ("DISCIPLINE", "INSPIRATION", "#00cec9")]
LADDER_QUOTES = ["\"I feel unstoppable!\"", "\"This is my year!\"", "\"Nothing can stop me!\""]
LADDER_TURNS = [["Then the music", "stopped."], ["Then the feeling", "faded."], ["Then the hype", "wore off."]]
LADDER_ENDS = [["{l} gets you started.", "{w} gets you there."], ["Feelings fade.", "Habits stay."],
               ["You won't always feel like it.", "Climb anyway."]]


def make_ladder(seed, history=()):
    r = random.Random(f"ladder-{seed}")
    for _ in range(30):
        win, lose, col = r.choice(LADDER_PAIRS)
        key = f"ladder|{win}|{lose}"
        if key not in history: break
    W, L = win.title(), lose.title()
    end = [x.format(w=W, l=L) for x in r.choice(LADDER_ENDS)]
    cfg = {"scene": "ladder", "duration": 28.0, "winner": win, "loser": lose, "loser_label": col,
           "characters": [{"name": win}, {"name": lose}],
           "music_cut": [6.5, 8.2], "let_go": 10.6,
           "hook": [f"{L} vs {W}.", "Who reaches the top?"], "hook_colors": ["#ffffff", "#ffd34d"],
           "mid": [{"t": 2.5, "lines": [f"{L}:", r.choice(LADDER_QUOTES)], "colors": [col, col], "dur": 3.6},
                   {"t": 6.5, "lines": r.choice(LADDER_TURNS), "colors": ["#ffffff", col], "dur": 3.4},
                   {"t": 12.5, "lines": [W, "doesn't need music."], "colors": ["#ffffff", "#ffd34d"], "dur": 4}],
           "ending": end + ["Which one are you? 1 or 2"], "ending_colors": [col, "#ffffff", "#ffd34d"],
           "music": r.choice(["epic", "dark"]), "key": key}
    cfg["title"] = f"{L} vs {W}: Who Reaches The Top? 🪜 #shorts"
    return cfg


# ---------------------------------------------------------------- scene: The Boats (4 lanes)
BOAT_ROLES = {"winner": ["DISCIPLINE", "CONSISTENCY", "PATIENCE", "HARD WORK"],
              "fader": [("MOTIVATION", "#ff9f43"), ("HYPE", "#fd79a8"), ("INSPIRATION", "#00cec9")],
              "complainer": [("EXCUSES", "#9aa3ad"), ("LAZINESS", "#7f8c8d"), ("DOUBT", "#a29bfe")],
              "breaker": [("OBSESSION", "#ff4b3e"), ("EGO", "#fd79a8"), ("ANGER", "#e17055")]}
BOAT_BUBBLES = [["The waves are too big!", "It's not fair!", "I'll try tomorrow..."],
                ["Why is it always me?", "Nobody told me this!", "Maybe next year..."],
                ["This is impossible!", "I'm not lucky.", "I'll start Monday..."]]
BOAT_HOOKS = [["4 boats. 1 island.", "Who makes it?"], ["Same storm.", "Different choices."], ["Who reaches", "the island?"]]
BOAT_ENDS = [["The storm hits everyone.", "Only some keep rowing."], ["You can't control the storm.", "You control the oars."],
             ["Calm seas never made", "a strong rower."]]


def make_boats(seed, history=()):
    r = random.Random(f"boats-{seed}")
    for _ in range(30):
        win = r.choice(BOAT_ROLES["winner"])
        fa, co, br = r.choice(BOAT_ROLES["fader"]), r.choice(BOAT_ROLES["complainer"]), r.choice(BOAT_ROLES["breaker"])
        key = f"boats|{win}|{fa[0]}|{co[0]}|{br[0]}"
        if key not in history: break
    bub = r.choice(BOAT_BUBBLES)
    chars = [{"name": win, "role": "winner", "label": "#ffffff"},
             {"name": fa[0], "role": "fader", "label": fa[1]},
             {"name": co[0], "role": "complainer", "label": co[1],
              "bubbles": [[8.2, 10.6, bub[0]], [11.0, 13.4, bub[1]], [14.0, 16.4, bub[2]]]},
             {"name": br[0], "role": "breaker", "label": br[1]}]
    order = [0, 1, 2, 3]; r.shuffle(order)           # the winner is not always in lane 1
    chars = [chars[k] for k in order]
    num = {c["name"]: i + 1 for i, c in enumerate(chars)}
    cfg = {"scene": "boats", "duration": 26.0, "storm": 7.6, "characters": chars,
           "hook": r.choice(BOAT_HOOKS), "hook_colors": ["#ffffff", "#ffd34d"],
           "mid": [{"t": 7.6, "lines": ["Then the storm", "came."], "colors": ["#ffffff", "#6fc3ff"], "dur": 2.8},
                   {"t": 16.6, "lines": [win.title(), "kept rowing."], "colors": ["#ffffff", "#ffd34d"], "dur": 3.2}],
           "ending": r.choice(BOAT_ENDS) + ["Which one are you? 1, 2, 3 or 4"],
           "ending_colors": ["#6fc3ff", "#ffffff", "#ffd34d"],
           "music": r.choice(["dark", "epic"]), "key": key}
    names = " vs ".join(c["name"].title() for c in chars)
    cfg["title"] = f"{names}: Who Survives The Storm? 🌊 #shorts"
    return cfg
