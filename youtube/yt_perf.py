"""YouTube Shorts analytics: which background, overlay strength, video type and posting time get the most views.

    python3 youtube/yt_perf.py ingest posts.json   # Buffer YouTube posts with metrics -> analytics/youtube.csv
    python3 youtube/yt_perf.py report              # -> analytics/YOUTUBE.md

posts.json: list of {"id", "dueAt" (UTC), "title", "metricsUpdatedAt", "metrics": {type: value}}, as the nightly
task writes it from list_posts (channel 6b105a688541f09ecb20188d, includeMetrics). Each post is matched to its
planned video by Central date + title, which gives its slot, background and overlay.
"""
import csv, datetime as dt, json, os, statistics as st, sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import shorts  # noqa: E402

CSV = os.path.join(ROOT, "analytics", "youtube.csv")
MD = os.path.join(ROOT, "analytics", "YOUTUBE.md")
CT = ZoneInfo("America/Chicago")
FIELDS = ["buffer_id", "key", "date", "time", "weekday", "slot", "kind", "bg", "overlay", "title", "views", "likes",
          "comments", "shares", "avg_watch_sec", "metrics_updated"]


def load():
    if not os.path.exists(CSV):
        return {}
    return {r["buffer_id"]: r for r in csv.DictReader(open(CSV, encoding="utf-8"))}


def ingest(path):
    rows = load()
    posts = json.load(open(path, encoding="utf-8"))
    dates = sorted({dt.datetime.fromisoformat(p["dueAt"].replace("Z", "+00:00")).astimezone(CT).date() for p in posts})
    plan = {}
    if dates:
        for e in shorts.plan(dates[0], (dates[-1] - dates[0]).days + 1):
            plan[(e["date"], e["title"].strip().lower())] = e
    n = 0
    for p in posts:
        t = dt.datetime.fromisoformat(p["dueAt"].replace("Z", "+00:00")).astimezone(CT)
        e = plan.get((t.date().isoformat(), (p.get("title") or "").strip().lower()), {})
        m = p.get("metrics", {})
        rows[p["id"]] = {"buffer_id": p["id"], "key": e.get("key", ""), "date": t.date().isoformat(),
                         "time": t.strftime("%H:%M"), "weekday": t.strftime("%a"), "slot": e.get("slot", ""),
                         "kind": e.get("kind", ""), "bg": e.get("bg", ""), "overlay": e.get("overlay", ""),
                         "title": p.get("title", ""), "views": int(m.get("views", 0) or 0),
                         "likes": int(m.get("reactions", 0) or 0), "comments": int(m.get("comments", 0) or 0),
                         "shares": int(m.get("shares", 0) or 0), "avg_watch_sec": m.get("averageTimeWatched", ""),
                         "metrics_updated": p.get("metricsUpdatedAt", "")}
        n += 1
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); w.writeheader()
        for r in sorted(rows.values(), key=lambda r: (r["date"], r["time"])):
            w.writerow(r)
    print(n, "YouTube posts ingested ->", CSV)


def report():
    rows = [r for r in load().values()]
    out = ["# YouTube Shorts report", "", f"{len(rows)} posts. Views keep growing for days; compare medians of 3+ posts.", ""]

    def group(name, key, filt=lambda r: True):
        g = {}
        for r in rows:
            if filt(r) and key(r):
                g.setdefault(key(r), []).append(int(r["views"]))
        out.append(f"## By {name}")
        out.append("| group | posts | median views | best |")
        out.append("|---|---|---|---|")
        for k, v in sorted(g.items(), key=lambda kv: -st.median(kv[1])):
            out.append(f"| {k} | {len(v)} | {st.median(v):.0f} | {max(v)} |")
        out.append("")
    group("video type", lambda r: r["kind"])
    group("background (word videos)", lambda r: r["bg"], lambda r: r["kind"] == "word")
    group("overlay (all)", lambda r: r["overlay"])
    group("background + overlay (word videos)", lambda r: f"{r['bg']} {r['overlay']}" if r["bg"] else "", lambda r: r["kind"] == "word")
    group("slot", lambda r: r["slot"])
    group("posting hour", lambda r: r["time"][:2] + ":00")
    group("weekday", lambda r: r["weekday"])
    out.append("## All posts (newest first)")
    out.append("| date | time | slot | bg | overlay | title | views | likes | avg watch |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for r in sorted(rows, key=lambda r: (r["date"], r["time"]), reverse=True):
        out.append(f"| {r['date']} | {r['time']} | {r['slot']} | {r['bg']} | {r['overlay']} | {r['title'][:50]} | {r['views']} | {r['likes']} | {r['avg_watch_sec']} |")
    open(MD, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("wrote", MD)


if __name__ == "__main__":
    {"ingest": lambda: ingest(sys.argv[2]), "report": report}[sys.argv[1]]()
