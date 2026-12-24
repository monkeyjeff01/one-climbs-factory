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


# ---------------------------------------------------------------- scene: Karma (the echo comes back)
KARMA_PAIRS = [  # (bad, bad words, good, good words)
    ("ANGER", "YOU'RE NOTHING", "KINDNESS", "THANK YOU"),
    ("HATE", "I HATE YOU", "LOVE", "I'M PROUD OF YOU"),
    ("DOUBT", "YOU CAN'T", "BELIEF", "YOU GOT THIS"),
    ("ENVY", "LOSER", "GRATITUDE", "CONGRATS!"),
    ("LIES", "IT WASN'T ME", "HONESTY", "I'M SORRY"),
    ("GOSSIP", "DID YOU HEAR?", "RESPECT", "WELL DONE"),
    ("COMPLAINING", "IT'S NOT FAIR", "GRATITUDE", "I'M GRATEFUL"),
    ("PRIDE", "I'M BETTER", "HUMILITY", "HOW CAN I HELP?"),
    ("JUDGMENT", "WHAT A FAILURE", "ENCOURAGEMENT", "TRY AGAIN"),
    ("SARCASM", "NICE TRY, IDIOT", "SUPPORT", "I BELIEVE IN YOU"),
]
KARMA_BAD_COLORS = ["#ee2b29", "#ff4b3e", "#a55eea", "#e17055"]
KARMA_GOOD_COLORS = ["#ffcc52", "#6fd3ff", "#55efc4"]
KARMA_SUBS = ["Same voice. Two different words.", "Same wall. Two different echoes.", "Same canyon. Different echoes."]
KARMA_ENDS = [["What you send out...", "comes back."], ["Every word", "has an echo."],
              ["Careful what you say.", "It comes back."], ["Your words travel.", "Then they return."]]


def make_karma(seed, history=()):
    r = random.Random(f"karma-{seed}")
    for _ in range(30):
        bad, bw, good, gw = r.choice(KARMA_PAIRS)
        key = f"karma|{bad}|{good}"
        if key not in history: break
    lanes = [{"name": bad, "word": bw, "color": r.choice(KARMA_BAD_COLORS), "good": False},
             {"name": good, "word": gw, "color": r.choice(KARMA_GOOD_COLORS), "good": True}]
    if r.random() < 0.3:  # sometimes the kind one goes first
        lanes.reverse()
    sub = r.choice(KARMA_SUBS)
    cfg = {"scene": "karma", "duration": 22.0, "characters": lanes, "subtitle": sub,
           "hook": [sub], "ending": r.choice(KARMA_ENDS) + ["Which one are you? 1 or 2"],
           "music": r.choice(["dark", "hope"]), "key": key}
    cfg["title"] = f"KARMA: {bad.title()} vs {good.title()} 🔁 #shorts"
    return cfg


# ---------------------------------------------------------------- scene: Stories (family stories)
STORY_CAPTIONS = [  # {p}=he/she  {o}=his/her  {ps}=his/hers
    ["When I couldn't walk...", "...{p} held my hands.", "Now {o} steps are slow...", "...so I hold {ps}."],
    ["I took my first steps...", "...because {p} waited for me.", "Now {p} needs my hands...", "...and I'm right here."],
    ["{P} never let me fall...", "...not even once.", "Now {p} is the one who falls...", "...and I never let go."],
]
STORY_TITLES = [["SAME HANDS.", "30 YEARS LATER."], ["FIRST STEPS.", "LAST STEPS."], ["SAME PARK.", "30 YEARS LATER."]]
STORY_ENDS = [["Hold their hands", "while you can."], ["They held you first.", "Hold them last."],
              ["Call your {rel} today.", "Seriously."]]
STORY_CTAS = ["Tag someone you love.", "Send this to your {rel}.", "Who did this for you?"]


def make_story(seed, history=()):
    r = random.Random(f"story-{seed}")
    for _ in range(30):
        mom = r.random() < 0.45
        ci, ti, ei = r.randrange(len(STORY_CAPTIONS)), r.randrange(len(STORY_TITLES)), r.randrange(len(STORY_ENDS))
        key = f"story|hands|{'mom' if mom else 'dad'}|{ci}|{ti}|{ei}"
        if key not in history: break
    rel = "mom" if mom else "dad"
    w = dict(p="she" if mom else "he", P="She" if mom else "He", o="her" if mom else "his", ps="hers" if mom else "his", rel=rel)
    y1 = r.randint(1990, 1996)
    story = {"title": STORY_TITLES[ti], "y1": str(y1), "y2": str(y1 + 30), "mom": mom,
             "c": [c.format(**w) for c in STORY_CAPTIONS[ci]],
             "end": [e.format(**w) for e in STORY_ENDS[ei]], "cta": r.choice(STORY_CTAS).format(**w)}
    t0, t1 = STORY_TITLES[ti]
    cfg = {"scene": "story", "duration": 31.0, "story": story,
           "characters": [{"name": rel.upper()}, {"name": "FAMILY"}],
           "hook": [story["c"][0], story["c"][1]], "ending": [story["end"][0], story["end"][1], story["cta"]],
           "music": "hope", "key": key}
    cfg["title"] = f"{t0.title()} {t1.title().rstrip('.')} ❤️ #shorts".replace(". ", ". ")
    return cfg


# ---------------------------------------------------------------- scene: Seeds (same paycheck, different seeds)
SEED_TITLES = [["SAME PAYCHECK.", "DIFFERENT SEEDS."], ["SAME MONEY.", "TWO FUTURES."], ["SAME SALARY.", "DIFFERENT HABITS."]]
SEED_TAGS = [["SPEND IT", "PLANT IT"], ["PARTY", "PATIENCE"], ["NOW", "LATER"]]
SEED_AGES = [(25, 45), (20, 40), (30, 50)]
SEED_TWISTS = [["It's never too late to plant."], ["Start today.", "Start small."], ["The best time was years ago.", "The next best is now."]]
SEED_ENDS = [["Same paycheck.", "Different seeds."], ["Spend it once.", "Or let it grow."], ["Money spent is gone.", "Money planted grows."]]


def make_seeds(seed, history=(), long=None):
    r = random.Random(f"seeds-{seed}")
    if long is None:
        long = r.random() < 0.35
    for _ in range(30):
        ti, gi, ai, wi, ei = (r.randrange(len(x)) for x in (SEED_TITLES, SEED_TAGS, SEED_AGES, SEED_TWISTS, SEED_ENDS))
        key = f"seeds|{ti}|{gi}|{ai}|{wi}|{ei}|{int(long)}"
        if key not in history: break
    a0, a1 = SEED_AGES[ai]
    sd = {"title": SEED_TITLES[ti], "tags": SEED_TAGS[gi], "age0": a0, "age1": a1, "age2": a1 + 7,
          "twist": SEED_TWISTS[wi], "end": SEED_ENDS[ei], "q": "Which one are you? 1 or 2", "long": long}
    t0, t1 = SEED_TITLES[ti]
    cfg = {"scene": "seeds", "duration": 62.0 if long else 31.0, "seeds": sd,
           "characters": [{"name": "MONEY"}, {"name": "MINDSET"}],
           "hook": [t0.title(), t1.title()], "ending": SEED_ENDS[ei] + ["Which one are you? 1 or 2"],
           "music": r.choice(["hope", "epic"]), "key": key}
    cfg["title"] = f"{t0.title()} {t1.title()} 🌱 #shorts"
    return cfg


# ---------------------------------------------------------------- 1% A DAY (compound habits, real math)
COMP_TITLES = [["SAME START.", "1% A DAY."], ["1% BETTER.", "1% WORSE."], ["SAME PERSON.", "365 DAYS LATER."],
               ["TINY HABITS.", "HUGE GAP."]]
COMP_HABITS = [("READS 10 PAGES", "SCROLLS 1 MORE HOUR", "READING", "SCROLLING"),
               ("WALKS 20 MINUTES", "SKIPS IT \"JUST TODAY\"", "WALKING", "EXCUSES"),
               ("PRACTICES 15 MINUTES", "SAYS \"TOMORROW\"", "PRACTICE", "TOMORROW"),
               ("SLEEPS ON TIME", "STAYS UP SCROLLING", "SLEEP", "LATE NIGHTS"),
               ("SAVES A LITTLE", "SPENDS A LITTLE MORE", "SAVING", "SPENDING"),
               ("LEARNS 1 NEW THING", "WATCHES 1 MORE SHOW", "LEARNING", "BINGING")]
COMP_ENDS = [["Small choices.", "Every day."], ["Your habits today", "are your life tomorrow."],
             ["1% is nothing.", "Until it's everything."]]
COMP_QS = ["Which 1% are you choosing today?", "Which line are you on right now?", "What's your 1% today?"]


def make_compound(seed, history=()):
    r = random.Random(f"compound-{seed}")
    for _ in range(30):
        ti, hi, ei, qi = (r.randrange(len(x)) for x in (COMP_TITLES, COMP_HABITS, COMP_ENDS, COMP_QS))
        key = f"compound|{ti}|{hi}|{ei}"
        if key not in history: break
    good, bad, n1, n2 = COMP_HABITS[hi]
    t0, t1 = COMP_TITLES[ti]
    cd = {"title": COMP_TITLES[ti], "good": good, "bad": bad, "end": COMP_ENDS[ei], "q": COMP_QS[qi]}
    cfg = {"scene": "compound", "duration": 31.0, "compound": cd,
           "characters": [{"name": n1}, {"name": n2}],
           "hook": [t0.title(), t1.title()], "ending": COMP_ENDS[ei] + [COMP_QS[qi]],
           "music": r.choice(["hope", "epic"]), "key": key}
    cfg["title"] = f"{t0.title()} {t1.title()} 📈 #shorts"
    return cfg


# ---------------------------------------------------------------- THE 101st HIT (invisible progress)
STONE_TITLES = [["SAME ROCK.", "DIFFERENT ENDING."], ["HIT 99.", "OR HIT 101?"], ["NOTHING HAPPENED...", "UNTIL IT DID."]]
STONE_NAMES = [["QUITS AT 99", "KEEPS GOING"], ["GIVES UP", "KEEPS SWINGING"], ["\"NO RESULTS\"", "TRUSTS THE PROCESS"]]
STONE_XRAY = ["His rock was 1 hit away.", "He quit 1 hit before the breakthrough.", "It was already breaking inside."]
STONE_ENDS = [["It wasn't the last hit.", "It was all of them."], ["Results are invisible...", "until they're not."],
              ["Don't quit at 99.", "Your rock is cracking."]]
STONE_QS = ["Which hit are you on right now?", "What are you about to quit on?", "Hit 99 or hit 101? 👇"]


def make_stone(seed, history=()):
    r = random.Random(f"stone-{seed}")
    for _ in range(30):
        ti, ni, xi, ei, qi = (r.randrange(len(x)) for x in (STONE_TITLES, STONE_NAMES, STONE_XRAY, STONE_ENDS, STONE_QS))
        key = f"stone|{ti}|{ni}|{ei}"
        if key not in history: break
    t0, t1 = STONE_TITLES[ti]
    sd = {"title": STONE_TITLES[ti], "names": STONE_NAMES[ni], "xray": STONE_XRAY[xi], "end": STONE_ENDS[ei],
          "q": STONE_QS[qi], "palette": r.randrange(3)}
    cfg = {"scene": "stone", "duration": 31.0, "stone": sd,
           "characters": [{"name": "PERSISTENCE"}, {"name": "QUITTING"}],
           "hook": [t0.title(), t1.title()], "ending": STONE_ENDS[ei] + [STONE_QS[qi]],
           "music": r.choice(["epic", "hope", "dark"]), "key": key}
    cfg["title"] = f"{t0.title()} {t1.title()} 🪨 #shorts"
    return cfg


# ---------------------------------------------------------------- OBSESSION vs DISCIPLINE vs MOTIVATION (one staircase)
OB_THIRD = [("MOTIVATION", "#ffd34d"), ("TALENT", "#6fc3ff"), ("EXCUSES", "#9aa3ad"), ("HYPE", "#fd79a8")]
OB_STEADY = ["DISCIPLINE", "CONSISTENCY", "HABITS", "PATIENCE"]
OB_HOOKS = [["Obsession falls.", "And keeps climbing."], ["3 ways to climb.", "Only 2 make it."],
            ["Who reaches the top?", "Look at the cost."], ["Same stairs.", "Very different price."]]
OB_ENDS = [["{o} bleeds.", "{d} walks.", "{m} never arrives."],
           ["{o} got there first... broken.", "{d} got there whole.", "{m} is still sitting."],
           ["{o} falls 100 times.", "{d} never needs to.", "{m} stopped at step 4."]]
OB_QS = ["Which one are you? 1, 2 or 3 👇", "Be honest: 1, 2 or 3?", "Which one got you here? 👇"]


def _fw(t, falls):
    sm = lambda x: max(0.0, min(1.0, x)) ** 2 * (3 - 2 * max(0.0, min(1.0, x)))
    return max([sm((t - tf) / 0.45) * (1 - sm((t - tf - 1.3) / 0.6)) for tf in falls] or [0.0])


def make_obsession(seed, history=()):
    r = random.Random(f"obsession-{seed}")
    for _ in range(30):
        di, mi, hi, ei, qi = (r.randrange(len(x)) for x in (OB_STEADY, OB_THIRD, OB_HOOKS, OB_ENDS, OB_QS))
        key = f"obsession|{di}|{mi}|{ei}"
        if key not in history: break
    d, (m, mcol) = OB_STEADY[di], OB_THIRD[mi]
    T, steps = float(r.choice([24, 26, 28])), 18
    ride = T - 5.5
    nf = r.choice([4, 5])
    t_top = ride * r.uniform(0.80, 0.86)              # obsession arrives first, battered
    falls = [round(1.6 + (t_top - 2.6) * (i + 0.5) / nf + r.uniform(-0.3, 0.3), 2) for i in range(nf)]
    # speed so that, crawling through every fall, obsession reaches the top at t_top
    lost = sum(0.7 * _fw(i / 30, falls) for i in range(int(t_top * 30))) / 30
    v_o = round(steps / (t_top - 0.4 - lost), 3)
    chars = [{"name": "OBSESSION", "fate": "obsessed", "speed": v_o, "falls": falls, "t_wound": round(falls[0] - 0.2, 2),
              "lean": 0.32, "swing": 0.95, "label": "#ff4b3e"},
             {"name": d, "fate": "win", "speed": round(steps / ride, 3), "label": "#ffffff"},
             {"name": m, "fate": "quit", "speed": round(steps / ride * 1.9, 3), "t_event": round(ride * r.uniform(.2, .3), 1),
              "decel": 0.9, "label": mcol}]
    names = dict(o="Obsession", d=d.capitalize(), m=m.capitalize())
    ending = [x.format(**names) for x in OB_ENDS[ei]] + [OB_QS[qi]]
    cfg = {"scene": "obsession", "duration": T, "steps": steps, "characters": chars,
           "hook": OB_HOOKS[hi], "hook_colors": ["#ff4b3e", "#ffffff"],
           "ending": ending, "ending_colors": ["#ff4b3e", "#ffffff", mcol, "#ffd34d"],
           "midtexts": [{"t": round(falls[1] + 0.2, 1), "lines": ["It falls.", "It gets back up."], "colors": ["#ff4b3e", "#ffffff"]}],
           "min_zoom": round(r.uniform(.44, .5), 2), "max_zoom": round(r.uniform(.85, 1.0), 2), "cam_focus": "OBSESSION",
           "step_labels": {"0": "DAY 1", "3": "DAY 7", "6": "DAY 30", "9": "DAY 90", "12": "DAY 180", "15": "DAY 300", "17": "DAY 365"},
           "characters_names": ["OBSESSION", d, m], "music": r.choice(["epic", "dark"]), "key": key}
    cfg["title"] = f"Obsession vs {d.title()} vs {m.title()}: Who Reaches The Top? 🪜 #shorts"
    cfg["description"] = f"{OB_HOOKS[hi][0]} {OB_HOOKS[hi][1]} Which one are you? Comment 1, 2 or 3.\n#discipline #obsession #mindset #motivation #selfimprovement"
    return cfg


# ---------------------------------------------------------------- STORY SCENES (tales.py): shot / crowd / alarm
TALE = {
    "shot": dict(names=[["OVERTHINKS", "ACTS"], ["WAITS", "SHOOTS"], ["PLANS FOREVER", "STARTS NOW"]],
                 hooks=[["Same court.", "Same ball."], ["One thinks.", "One shoots."], ["Who scores more?", "Watch till the end."]],
                 thoughts=[["What if I miss?", "Not ready yet...", "People are watching", "Maybe tomorrow"],
                           ["I need a better plan", "What will they say?", "Wait for the perfect shot", "Next week, for sure"]],
                 caps=[[["He misses.", "Again. And again."]], [["Every miss", "teaches him something."]]],
                 ends=[["0 misses.", "0 points."], ["He missed more than anyone.", "That's why he scored."],
                       ["Perfect plans score nothing.", "Imperfect shots do."]],
                 qs=["Which one are you? 👇", "What shot are you scared to take?", "Shoot or wait? 👇"], emoji="🏀"),
    "crowd": dict(names=[["THE CROWD", "YOU"], ["EVERYONE", "ONE MIND"], ["\"NORMAL\"", "COURAGE"]],
                  hooks=[["Everyone walks the same way.", "Nobody is looking."], ["They all follow.", "Nobody asks where."]],
                  caps=[[["One of them", "took the blindfold off."]], [["Walking the other way", "feels wrong..."]],
                        [["...until someone", "follows you."]]],
                  ends=[["Don't follow the crowd.", "Build your own path."], ["The crowd isn't always right.", "Open your eyes."],
                        ["Being different is lonely...", "for a while."]],
                  qs=["Have you taken yours off? 👇", "Are you still following? 👇", "Who opened your eyes? 👇"], emoji="🙈"),
    "alarm": dict(names=[["COMFORT", "DISCIPLINE", "YOU"], ["THE BED", "DISCIPLINE", "YOU"], ["\"5 MORE MIN\"", "YOUR GOALS", "YOU"]],
                  hooks=[["5:00 AM.", "Two voices."], ["The alarm rings.", "Who wins today?"]],
                  days=[["DAY 1", "DAY 7", "DAY 21", "DAY 90"], ["MONDAY", "TUESDAY", "WEDNESDAY", "3 MONTHS LATER"]],
                  win_c=["Comfort wins.", "Comfort wins again.", "Just 5 more minutes..."],
                  win_d=["Discipline wins.", "This time, you got up.", "One morning changed everything."],
                  ends=[["Comfort feels good today.", "Discipline feels good forever."], ["Every morning is a vote", "for who you become."],
                        ["Win the morning.", "Win the day."]],
                  qs=["Who won your morning today? 👇", "What time did you wake up? 👇", "Comfort or Discipline? 👇"], emoji="⏰"),
}


def make_tale(kind, seed, history=()):
    if kind == "support":
        return make_support(seed, history)
    if kind == "ring":
        return make_ring(seed, history)
    r = random.Random(f"tale-{kind}-{seed}")
    D = TALE[kind]
    for _ in range(30):
        ni, hi, ei, qi = (r.randrange(len(D[x])) for x in ("names", "hooks", "ends", "qs"))
        key = f"tale_{kind}|{ni}|{hi}|{ei}"
        if key not in history: break
    T = {"kind": kind, "names": D["names"][ni], "hook": D["hooks"][hi], "end": D["ends"][ei], "q": D["qs"][qi],
         "seed": r.randrange(10 ** 6)}
    if kind == "shot":
        dur = 30.0
        T["setting"] = r.choice(["court", "court", "gym", "park", "park_night", "street", "beach"])
        T.update(thoughts=r.choice(D["thoughts"]), days=r.choice([30, 60, 100]), accent="#ffcf5a",
                 caps=[(6.0, 9.0, D["caps"][0][0]), (13.5, 16.8, D["caps"][1][0])])
    elif kind == "crowd":
        dur = 30.0
        T["setting"] = r.choice(["rooftop", "street", "park", "park_night", "club", "office", "beach", "school"])
        tf = round(r.uniform(6.0, 7.5), 1)
        T.update(t_free=tf, accent="#ff5a6e",
                 caps=[(tf + 0.5, tf + 3.6, D["caps"][0][0]), (tf + 3.9, tf + 6.8, D["caps"][1][0]), (tf + 7.2, tf + 10.6, D["caps"][2][0])])
    else:
        days = r.choice(D["days"])
        rounds = [[3.4, days[0], "comfort"], [9.4, days[1], "comfort"], [15.4, days[2], "discipline"]]
        dur = 31.0
        T.update(rounds=rounds, accent="#38d6e6", win_c=r.choice(D["win_c"]), win_d=r.choice(D["win_d"]))
    cfg = {"scene": f"tale_{kind}", "duration": dur, "tale": T,
           "characters": [{"name": n} for n in T["names"][:2]],
           "hook": [h.strip(".") for h in T["hook"]], "ending": T["end"] + [T["q"]],
           "music": r.choice(["epic", "hope", "dark"]), "key": key}
    cfg["title"] = f"{T['names'][0].title().replace(chr(34), '')} vs {T['names'][1].title().replace(chr(34), '')} {D['emoji']} #shorts"
    return cfg


# ---------------------------------------------------------------- JOURNEY stories (journey.py): marathon / mountain / bike
J_ACT = {
    "marathon": dict(marks=["KM 10", "KM 21", "KM 30", "KM 42"], unit="KM", emoji="🏃",
                     hooks=[["42 kilometers.", "Who finishes?"], ["Same race.", "Different mindset."], ["Everyone starts fast.", "Few finish."]]),
    "mountain": dict(marks=["1000 m", "2000 m", "3000 m", "SUMMIT"], unit="m", emoji="🏔️",
                     hooks=[["Same mountain.", "Who reaches the summit?"], ["The top is quiet.", "Few get there."], ["One mountain.", "Three climbers."]]),
    "swim": dict(marks=["400 m", "800 m", "1200 m", "1500 m"], unit="m", emoji="🏊",
                 hooks=[["1500 meters.", "Who touches the wall?"], ["Same pool.", "Different lungs."], ["The water doesn't care", "how you started."]]),
    "bike": dict(marks=["KM 20", "KM 50", "KM 80", "KM 100"], unit="KM", emoji="🚴",
                 hooks=[["100 km race.", "Who crosses the line?"], ["Same bike.", "Different legs."], ["Fast start.", "Or strong finish?"]]),
}
J_STEADY = ["DISCIPLINE", "CONSISTENCY", "PATIENCE", "HABITS"]
J_OTHERS = {"sprint": ["MOTIVATION", "HYPE", "EGO", "TALENT"], "quit": ["EXCUSES", "DOUBT", "FEAR", "LAZINESS"],
            "phone": ["DISTRACTION", "SOCIAL MEDIA"], "fall": ["COMEBACK", "RESILIENCE"]}
J_COL = {"sprint": "#ffd34d", "quit": "#9aa3ad", "phone": "#6fc3ff", "fall": "#ff9f43"}
J_MID = {"sprint": "{m}: {n} burned out.", "quit": "{m}: {n} gave up.", "phone": "{m}: {n} stopped to scroll.",
         "fall": "{m}: {n} fell... and got back up."}
J_ENDS = [["Fast starts are easy.", "Finishing is rare."], ["It's not about speed.", "It's about not stopping."],
          ["Slow is fine.", "Stopping is not."], ["The finish line doesn't care", "how fast you started."]]
J_QS = ["Which one are you? 👇", "Where did you stop last time? 👇", "Be honest: 1, 2 or 3? 👇"]


def make_journey(seed, history=()):
    r = random.Random(f"journey-{seed}")
    for _ in range(30):
        act = r.choice(sorted(J_ACT))
        fates = r.sample(["sprint", "quit", "fall"] if act == "swim" else ["sprint", "quit", "phone", "fall"], r.choice([1, 2]))
        st = r.choice(J_STEADY)
        key = f"journey|{act}|{st}|{'-'.join(sorted(fates))}"
        if key not in history: break
    A = J_ACT[act]
    dur = 30.0
    L = 6000.0
    v = round(L / (dur - 6.8), 1)
    chars = [{"name": st, "fate": "steady", "speed": v, "label": "#ffffff", "depth": 0, "bike": "#38d6e6"}]
    mids = []
    for k, f in enumerate(fates):
        nm = r.choice(J_OTHERS[f])
        c = {"name": nm, "fate": f, "label": J_COL[f], "depth": -40 * (k + 1), "bike": J_COL[f], "x0": 0.0}
        if f == "sprint":
            te = round(r.uniform(11, 14), 1)
            c.update(speed=round(v * 1.9, 1), t_tired=round(te - 4.5, 1), t_event=te)
        elif f == "quit":
            te = round(r.uniform(7, 10), 1); c.update(speed=round(v * 1.15, 1), t_event=te)
        elif f == "phone":
            te = round(r.uniform(8.5, 12), 1); c.update(speed=round(v * 1.25, 1), t_event=te)
        else:
            te = round(r.uniform(9, 12), 1); c.update(speed=round(v * 1.05, 1), t_event=te)
        chars.append(c)
        frac = min(0.95, (te - 0.6) * c["speed"] / L if f != "sprint" else ((c["t_tired"] - 0.6) * c["speed"] + 2.0 * c["speed"]) / L)
        mark = A["marks"][max(0, min(len(A["marks"]) - 2, int(frac * len(A["marks"])) - 1))]
        line = J_MID[f].format(m=mark, n=nm.capitalize())
        head, rest = line.split(": ", 1)
        mids.append([round(te + 0.3, 1), round(te + 3.6, 1), [head, rest], ["#ffffff", J_COL[f]]])
    mids.sort(key=lambda m: m[0])
    for j in range(1, len(mids)):   # never overlap two captions
        if mids[j][0] < mids[j - 1][1] + 0.3:
            mids[j][0] = round(mids[j - 1][1] + 0.3, 1); mids[j][1] = round(mids[j][0] + 3.2, 1)
    ei, qi, hi = r.randrange(len(J_ENDS)), r.randrange(len(J_QS)), r.randrange(len(A["hooks"]))
    J = {"activity": act, "chars": chars, "marks": A["marks"], "hook": A["hooks"][hi], "mids": mids,
         "end": J_ENDS[ei], "q": J_QS[qi], "accent": "#ffcf5a", "length": L}
    names = [c["name"].title() for c in chars]
    cfg = {"scene": "journey", "duration": dur, "journey": J, "characters": [{"name": c["name"]} for c in chars],
           "hook": [h.strip(".") for h in J["hook"]], "ending": J_ENDS[ei] + [J_QS[qi]],
           "music": r.choice(["epic", "hope"]), "key": key}
    cfg["title"] = " vs ".join(names) + f" {A['emoji']} #shorts"
    return cfg

SUPPORT = {
    "job": dict(setting=["office", "street", "kitchen"], problem="FIRED", solved="HIRED", periods=["MONTH 1", "MONTH 3", "MONTH 6"],
                hooks=[["He lost his job.", "She didn't leave."], ["The day he got fired...", "she stayed."]]),
    "business": dict(setting=["street", "kitchen"], problem="CLOSED", solved="OPEN", periods=["YEAR 1", "YEAR 2", "YEAR 3"],
                     hooks=[["His business failed.", "She stayed."], ["Everyone said 'give up'.", "She said 'try again'."]]),
    "sick": dict(setting=["hospital"], problem="ICU", solved="HOME", periods=["WEEK 1", "WEEK 6", "WEEK 12"],
                 hooks=[["He got sick.", "She never left his side."], ["Hospital. 3 months.", "She came every day."]]),
    "debt": dict(setting=["kitchen", "bedroom"], problem="PAST DUE", solved="PAID", periods=["MONTH 1", "MONTH 6", "MONTH 12"],
                 hooks=[["The bills piled up.", "She held his hand."], ["No money. No plan.", "But she stayed."]]),
    "grief": dict(setting=["church", "park_night"], problem="R.I.P.", solved="HOPE", periods=["DAY 1", "DAY 40", "DAY 365"],
                  hooks=[["He lost his father.", "She carried him."], ["The worst day of his life.", "She was there."]]),
    "dream": dict(setting=["bedroom", "kitchen", "school"], problem="REJECTED", solved="ACCEPTED", periods=["TRY 1", "TRY 7", "TRY 20"],
                  hooks=[["Everyone laughed at his dream.", "She believed."], ["20 rejections.", "She never doubted him."]]),
}
SUP_NAMES = [["HIM", "HER"], ["HUSBAND", "WIFE"], ["HE", "SHE"]]
SUP_CAP1 = [["She didn't say", "'I told you so.'"], ["She didn't judge.", "She just stayed."], ["No speeches.", "Just her hand."]]
SUP_CAP2 = [["She said:", "'We'll get through this. Together.'"], ["She said:", "'I'm not going anywhere.'"], ["She said:", "'I still believe in you.'"]]
SUP_ENDS = [["Behind every strong man...", "is a woman who never let go."], ["Love isn't the good days.", "It's who stays on the bad ones."],
            ["Marry someone who stays", "when everything falls apart."]]
SUP_QS = ["Tag the person who stayed. ❤️", "Who stayed with you? 👇", "Would you have stayed? 👇"]


def make_support(seed, history=()):
    r = random.Random(f"support-{seed}")
    for _ in range(30):
        th = r.choice(sorted(SUPPORT)); ni, ci, di, ei = (r.randrange(len(x)) for x in (SUP_NAMES, SUP_CAP1, SUP_CAP2, SUP_ENDS))
        key = f"tale_support|{th}|{ei}|{ci}"
        if key not in history: break
    D = SUPPORT[th]
    T = {"kind": "support", "theme": th, "setting": r.choice(D["setting"]), "problem": D["problem"], "solved": D["solved"],
         "periods": D["periods"], "names": SUP_NAMES[ni], "hook": r.choice(D["hooks"]), "end": SUP_ENDS[ei],
         "q": r.choice(SUP_QS), "accent": "#ff8fb1", "caps": [(8.4, 11.8, SUP_CAP1[ci]), (12.2, 15.8, SUP_CAP2[di])]}
    cfg = {"scene": "tale_support", "duration": 30.0, "tale": T, "characters": [{"name": n} for n in T["names"]],
           "hook": [h.strip(".") for h in T["hook"]], "ending": T["end"] + [T["q"]], "music": "hope", "key": key}
    cfg["title"] = f"{T['hook'][0]} {T['hook'][1]} ❤️ #shorts"
    return cfg


RING_NAMES = [["YOU", "LIFE"], ["YOU", "PROBLEMS"], ["YOU", "FAILURE"], ["YOU", "DEPRESSION"], ["YOU", "BAD LUCK"]]
RING_HOOKS = [["Life hits hard.", "Count how many times he gets up."], ["Knocked down.", "Again. And again."], ["It's not about how hard you hit...", "it's how many times you get up."]]
RING_CAPS = [["Life knocked him down.", ""], ["He got up.", ""], ["Again.", ""], ["One more time.", ""]]
RING_ENDS = [["Fall down 3 times.", "Get up 4."], ["You lose when you stay down.", "Not when you fall."], ["The count only matters", "if you don't get up."]]
RING_QS = ["How many times have you got up? 👇", "Are you still standing? 👇", "Comment 'STILL STANDING' 💪"]


def make_ring(seed, history=()):
    r = random.Random(f"ring-{seed}")
    for _ in range(30):
        ni, hi, ei, qi = (r.randrange(len(x)) for x in (RING_NAMES, RING_HOOKS, RING_ENDS, RING_QS))
        key = f"tale_ring|{ni}|{hi}|{ei}"
        if key not in history: break
    downs = [4.0, 9.5, 15.0]
    t_win = 21.0
    caps = [(downs[0] + 0.6, downs[0] + 3.2, ["Life knocked him down."]), (downs[0] + 3.4, downs[0] + 5.2, ["He got up."]),
            (downs[1] + 0.6, downs[1] + 3.2, ["Again."]), (downs[2] + 0.6, downs[2] + 3.2, ["And again."]),
            (downs[2] + 3.4, downs[2] + 5.4, ["...but he kept getting up."])]
    T = {"kind": "ring", "names": RING_NAMES[ni], "hook": RING_HOOKS[hi], "end": RING_ENDS[ei], "q": RING_QS[qi],
         "downs": downs, "t_win": t_win, "caps": caps, "accent": "#ffcf5a"}
    cfg = {"scene": "tale_ring", "duration": 30.0, "tale": T, "characters": [{"name": n} for n in T["names"]],
           "hook": [h.strip(".") for h in T["hook"]], "ending": T["end"] + [T["q"]], "music": r.choice(["epic", "dark"]), "key": key}
    cfg["title"] = f"{T['names'][0].title()} vs {T['names'][1].title()} 🥊 #shorts"
    return cfg


# ---------------------------------------------------------------- scene: The Race (4 lanes to the finish line)
RACE_ROLES = {"winner": ["DISCIPLINE", "CONSISTENCY", "PATIENCE", "FOCUS", "HABITS"],
              "sprinter": [("MOTIVATION", "#ff9f43"), ("HYPE", "#fd79a8"), ("EXCITEMENT", "#ffd166")],
              "distracted": [("DISTRACTION", "#74b9ff"), ("SOCIAL MEDIA", "#81ecec"), ("SCROLLING", "#74b9ff")],
              "comfort": [("COMFORT", "#a29bfe"), ("LAZINESS", "#b2bec3"), ("EXCUSES", "#dfe6e9")]}
RACE_HOOKS = [["Everyone starts the race.", "Not everyone finishes."], ["4 runners.", "1 finish line."],
              ["Same race.", "Different habits."], ["Who finishes", "the race of life?"]]
RACE_ENDS = [["Slow and steady", "still crosses the line."], ["Speed fades.", "Discipline finishes."],
             ["It's not about starting fast.", "It's about not stopping."], ["The race isn't won at the start.", "It's won by who keeps going."]]


def make_race(seed, history=()):
    r = random.Random(f"race-{seed}")
    for _ in range(30):
        win = r.choice(RACE_ROLES["winner"])
        sp, di, co = r.choice(RACE_ROLES["sprinter"]), r.choice(RACE_ROLES["distracted"]), r.choice(RACE_ROLES["comfort"])
        key = f"race|{win}|{sp[0]}|{di[0]}|{co[0]}"
        if key not in history: break
    chars = [{"name": win, "role": "winner", "label": "#ffffff"},
             {"name": sp[0], "role": "sprinter", "label": sp[1], "stop": round(r.uniform(5.5, 7.0), 1)},
             {"name": di[0], "role": "distracted", "label": di[1], "stop": round(r.uniform(7.0, 9.0), 1)},
             {"name": co[0], "role": "comfort", "label": co[1], "stop": round(r.uniform(9.0, 11.0), 1)}]
    order = [0, 1, 2, 3]; r.shuffle(order)
    chars = [chars[k] for k in order]
    sp_t = next(c["stop"] for c in chars if c["role"] == "sprinter")
    cfg = {"scene": "race", "duration": 26.0, "characters": chars,
           "view": "persp" if r.random() < 0.45 else "lanes",       # sometimes a 3/4 camera that follows the runners
           "hook": r.choice(RACE_HOOKS), "hook_colors": ["#ffffff", "#ffd34d"],
           "mid": [{"t": sp_t + 0.8, "lines": [sp[0].title(), r.choice(["ran out of breath.", "burned out.", "couldn't keep up."])],
                    "colors": ["#ffffff", sp[1]], "dur": 3.0},
                   {"t": 15.5, "lines": [win.title(), "never stopped."], "colors": ["#ffffff", "#ffd34d"], "dur": 3.2}],
           "ending": r.choice(RACE_ENDS) + ["Which one are you? 1, 2, 3 or 4"],
           "ending_colors": ["#ffffff", "#ffd34d", "#ffd34d"],
           "music": r.choice(["epic", "dark"]), "key": key}
    names = " vs ".join(c["name"].title() for c in chars)
    cfg["title"] = f"{names}: Who Finishes The Race? 🏁 #shorts"
    return cfg


# ---------------------------------------------------------------- scene: The Mountain (3 climbers, 1 summit)
MTN_WIN = ["DISCIPLINE", "CONSISTENCY", "PATIENCE", "PERSISTENCE", "GRIT"]
MTN_QUIT = [("MOTIVATION", "#ff9f43", "TOO HARD!"), ("HYPE", "#fd79a8", "I'M DONE!"), ("EXCUSES", "#dfe6e9", "MAYBE NEXT YEAR"),
            ("FEAR", "#9ad1ff", "IT'S TOO RISKY!"), ("DOUBT", "#a29bfe", "I CAN'T DO THIS")]
MTN_WAIT = [("SOMEDAY", "#a29bfe"), ("OVERTHINKING", "#81ecec"), ("PROCRASTINATION", "#b2bec3"), ("COMFORT", "#dfe6e9")]
MTN_HOOKS = [["3 climbers.", "1 summit."], ["Everyone wants the view.", "Few want the climb."], ["Same mountain.", "Different endings."]]
MTN_ENDS = [["The summit isn't for the fastest.", "It's for who keeps climbing."], ["Storms don't stop climbers.", "Quitting does."],
            ["You can't reach the top", "from base camp."]]


def make_mountain(seed, history=()):
    r = random.Random(f"mountain-{seed}")
    for _ in range(30):
        win, q, w = r.choice(MTN_WIN), r.choice(MTN_QUIT), r.choice(MTN_WAIT)
        key = f"mountain|{win}|{q[0]}|{w[0]}"
        if key not in history: break
    chars = [{"name": win, "role": "winner", "label": "#ffffff"},
             {"name": q[0], "role": "quitter", "label": q[1], "bubble": q[2]},
             {"name": w[0], "role": "waiter", "label": w[1]}]
    storm = round(r.uniform(8.0, 9.5), 1)
    cfg = {"scene": "mountain", "duration": 26.0, "storm": storm, "characters": chars,
           "hook": r.choice(MTN_HOOKS), "hook_colors": ["#ffffff", "#ffd34d"],
           "mid": [{"t": storm + 0.1, "lines": ["Then the storm", "came."], "colors": ["#ffffff", "#9ad1ff"], "dur": 3.0},
                   {"t": 15.0, "lines": [win.title(), "kept climbing."], "colors": ["#ffffff", "#ffd34d"], "dur": 3.2}],
           "ending": r.choice(MTN_ENDS) + ["Which one are you? 1, 2 or 3"],
           "ending_colors": ["#ffffff", "#ffd34d", "#ffd34d"],
           "music": r.choice(["epic", "dark"]), "key": key}
    cfg["title"] = f"{win.title()} vs {q[0].title()} vs {w[0].title()}: Who Reaches The Summit? 🏔️ #shorts"
    return cfg
