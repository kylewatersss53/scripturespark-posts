"""Render the next N days of scheduled posts into site/ (published to the `images` branch), plus manifest.json.

Published slots are frozen: if PREV_SITE points at the currently published site (publish_images.sh clones the
`images` branch there), any slot key already in its manifest is copied as-is (same images, video, title,
caption) instead of re-rendered. Posts already queued in Buffer therefore never change underneath their
captions, even when topics, titles, quiz questions or the schedule are edited. Set FRESH=1 to re-render
everything, or FRESH_KEYS=key,key to re-render specific slots (only for slots not yet queued in Buffer).
"""
import json, os, shutil, sys, datetime as dt
import render_batch
from make_video import make_daily_video, make_slideshow, make_verse_video
HERE = os.path.dirname(os.path.abspath(__file__))
start_day = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date.today()
days = int(sys.argv[2]) if len(sys.argv) > 2 else 5
VERSE_LAUNCH = dt.date(2026, 11, 10)
REDLETTER_FROM = dt.date(2026, 11, 16)
TOPIC_QUIZ_FROM = dt.date(2026, 11, 18)   # Red Letter killed after 131 views / 1.1 s watch; 07:00 = topic "without looking" quiz   # 07:00 switched from the daily word video to Red Letter
APP_STORY_FROM = dt.date(2026, 12, 5)   # 19:00 single lists -> "my wife and I" app story (index 9)
QUIZ2_FROM = dt.date(2026, 12, 1)   # 12:00 lists (median ~110 views, 0 of 14 over 1k) -> second Finish the Verse quiz (index 8)
SLOTS = [(0, "07:00"), (1, "12:00"), (5, "16:00"), (2, "19:00"), (4, "21:00")]   # (schedule index, Central time); 5 = quiz, 4 = third list (9pm verse video retired 2026-11-13: lowest views and ~2 s watch time)
L = json.load(open(os.path.join(HERE, "build", "library.json")))
s0 = dt.date.fromisoformat(L["meta"]["start"])
site = os.path.join(HERE, "site"); shutil.rmtree(site, ignore_errors=True); os.makedirs(site)

prev_dir = os.environ.get("PREV_SITE", "")
prev = {}
fresh_keys = set(k.strip() for k in os.environ.get("FRESH_KEYS", "").split(",") if k.strip())
if prev_dir and not os.environ.get("FRESH") and os.path.exists(os.path.join(prev_dir, "manifest.json")):
    for e in json.load(open(os.path.join(prev_dir, "manifest.json"), encoding="utf-8")):
        if e["key"] in fresh_keys:
            continue
        files = e["images"] + ([e["video"]] if e.get("video") else [])
        if all(os.path.exists(os.path.join(prev_dir, f)) for f in files):
            prev[e["key"]] = e

jobs = []
for k in range(days):
    d = start_day + dt.timedelta(k); i = (d - s0).days
    for slot, hhmm in SLOTS:
        idx = 7 if (hhmm == "07:00" and d >= TOPIC_QUIZ_FROM) else 6 if (hhmm == "07:00" and d >= REDLETTER_FROM) else 8 if (hhmm == "12:00" and d >= QUIZ2_FROM) else 9 if (hhmm == "19:00" and d >= APP_STORY_FROM) else slot
        jobs.append((d, hhmm, L["schedule"][i][idx], f"{d.isoformat()}-{hhmm.replace(':', '')}"))
jobs.sort(key=lambda j: (j[0], j[1]))
todo = sorted({pid for d, hhmm, pid, key in jobs if key not in prev})
tmp = os.path.join(HERE, "_render"); shutil.rmtree(tmp, ignore_errors=True)
# verse videos are a nightly series: episode number = days since launch + 1
extra = {pid: {"ep": (d - VERSE_LAUNCH).days + 1} for d, hhmm, pid, key in jobs if pid.startswith("S:") and key not in prev}
res = {r["id"]: r for r in render_batch.render(todo, tmp, handle="@scripturesparkapp", extra=extra)} if todo else {}
want_video = set(os.environ.get("VIDEO_KEYS", "").split(","))
# analytics/video_mode.json {"from": "YYYY-MM-DD", "until": "YYYY-MM-DD" or null}: while TikTok photo posts are failing,
# every carousel slot dated from..until (until exclusive) is also published as a slideshow video, with no VIDEO_KEYS needed.
_vm_path = os.path.join(HERE, "analytics", "video_mode.json")
if os.path.exists(_vm_path):
    _vm = json.load(open(_vm_path))
    _vf = dt.date.fromisoformat(_vm["from"]); _vu = dt.date.fromisoformat(_vm["until"]) if _vm.get("until") else None
    want_video |= {key for d, hhmm, pid, key in jobs if d >= _vf and (_vu is None or d < _vu)}
vkeys = {key: pid for d, hhmm, pid, key in jobs if key in want_video and not prev.get(key, {}).get("video")}
for key in list(vkeys):   # a slot already published keeps its recorded post
    if key in prev:
        vkeys[key] = prev[key]["post"]
vres = {}
if vkeys:
    vtmp = os.path.join(HERE, "_render_v"); shutil.rmtree(vtmp, ignore_errors=True)
    vres = {r["id"]: r for r in render_batch.render(sorted(set(vkeys.values())), vtmp, handle="@scripturesparkapp", video=True)}
def add_video(entry):
    """VIDEO_KEYS=key,key: also publish the slot as a slideshow video (for when TikTok photo posts are failing)."""
    if entry["key"] in vkeys:
        pid = vkeys[entry["key"]]
        if vres[pid]["title"] != entry["title"] and not pid.startswith(("KC:", "KV:")):   # stack titles are caption-only (re-dealt)
            print("VIDEO_KEYS: title changed since publishing, skipped", entry["key"]); return entry
        make_slideshow(vres[pid]["files"][:10], os.path.join(site, entry["key"], "video.mp4"), pid.split(":")[0], key=pid)
        entry = dict(entry, video=f"{entry['key']}/video.mp4", caption=entry["caption"].replace("Swipe through and save", "Pause and save"))
    return entry
manifest, kept = [], 0
for d, hhmm, pid, key in jobs:
    if key in prev:   # already published: keep it exactly as it is
        shutil.copytree(os.path.join(prev_dir, key), os.path.join(site, key))
        manifest.append(add_video(prev[key])); kept += 1
        continue
    r = res[pid]
    os.makedirs(os.path.join(site, key))
    imgs = []
    for f in r["files"][:10]:
        shutil.copy(f, os.path.join(site, key, os.path.basename(f))); imgs.append(f"{key}/{os.path.basename(f)}")
    entry = {"key": key, "date": d.isoformat(), "time": hhmm, "post": pid, "title": r["title"], "caption": r["caption"], "images": imgs}
    if r.get("tall"):   # daily word -> 12 s full-screen video with birdsong (post this instead of the images)
        make_daily_video(r["tall"], os.path.join(site, key, "video.mp4"))
        entry["video"] = f"{key}/video.mp4"
    if r.get("verse_video"):   # 9pm single verse -> short verse video (hook, then the verse phrase by phrase, worship music)
        make_verse_video(r["verse_video"], os.path.join(site, key, "video.mp4"), key=pid)
        entry["video"] = f"{key}/video.mp4"
    manifest.append(add_video(entry))
json.dump(manifest, open(os.path.join(site, "manifest.json"), "w"), ensure_ascii=False, indent=1)
open(os.path.join(site, "index.html"), "w").write("<!doctype html><title>Scripture Spark posts</title><p>Image host for scheduled posts.</p>")
shutil.rmtree(tmp, ignore_errors=True)
shutil.rmtree(os.path.join(HERE, "_render_v"), ignore_errors=True)
print(len(manifest), "posts ->", site, f"({kept} already published and kept, {len(manifest) - kept} rendered)")
