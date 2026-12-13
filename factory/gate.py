"""Decides if a scheduled run should publish (GitHub sometimes skips or delays scheduled runs).
Runs every 30 minutes; publishes the latest slot that is not done yet, as long as the next slot is
more than 1 hour away. Prints run=true|false and slot=<id> for $GITHUB_OUTPUT. Standard library only."""
import datetime, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, "config.json")))
SLOTS = CFG.get("slots_utc", ["11:43", "16:43", "23:43"])
DONE = os.path.join(ROOT, "state", "slots.json")


def slot_times(now):
    out = []
    for day in (now.date() - datetime.timedelta(days=1), now.date(), now.date() + datetime.timedelta(days=1)):
        for s in SLOTS:
            h, m = map(int, s.split(":"))
            out.append(datetime.datetime(day.year, day.month, day.day, h, m, tzinfo=datetime.timezone.utc))
    return sorted(out)


def main():
    now = datetime.datetime.now(datetime.timezone.utc)
    times = slot_times(now)
    past = [t for t in times if t <= now]
    nxt = [t for t in times if t > now][0]
    last = past[-1]
    sid = f"{last:%Y-%m-%d-%H}"
    done = json.load(open(DONE)) if os.path.exists(DONE) else []
    run = sid not in done and (nxt - now) > datetime.timedelta(hours=1) and (now - last) < datetime.timedelta(hours=6)
    print(f"run={'true' if run else 'false'}")
    print(f"slot={sid}")


if __name__ == "__main__":
    main()
