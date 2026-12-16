"""YouTube Shorts for the Scripture Spark channel: one dated word video (w1) a day since 2026-12-16 (two a day
before that, three on 12-02 and 12-03).

  w1 (morning; until 12-03 also w2 in the early afternoon): "God is saying to you today" - big yellow date at the top and a wall of
      text (daily/messages.txt: opener, body, turn, BSB verse, close), 13 s, birdsong.
  lf (a random daytime slot): one short encouraging line in yellow (youtube/lifts.txt, chosen for the date or
      season), 7 s, birdsong.

Every video: 1080x1920, H.264/AAC, background drifting slowly behind a dark overlay, text visible from the first
frame. Week one (2026-12-02..08) rotates 4 backgrounds x 2 overlay strengths so the nightly review can pick the
winner; analytics/youtube_tuning.json then fixes the background, the overlay and the time windows.

    python3 youtube/shorts.py plan 2026-12-02 3          # print the plan
    python3 youtube/shorts.py build OUTDIR 2026-12-02 3 [PREV_DIR]   # render videos + manifest.json
"""
import datetime as dt, hashlib, json, os, random, shutil, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import bible  # noqa: E402
sys.path.insert(0, HERE)
import backgrounds  # noqa: E402

START = dt.date(2026, 12, 2)
TWO_FROM = dt.date(2026, 12, 4)          # owner 2026-12-03: 1 word video + 1 yellow-text video a day (was 2 + 1)
ONE_FROM = dt.date(2026, 12, 16)         # Buffer now allows 1 YouTube post a day; owner 2026-12-16: make it the dated word video
ONE_GAP = 3                              # minutes later each day, so posts are always more than 24 h apart
TEST_END = dt.date(2026, 12, 11)         # last day of the background/overlay test (1 word video a day from 12-04)
FONTS = os.path.join(HERE, "fonts")
BIRDS_SRC = os.path.join(ROOT, "audio", "yt_birds_source.wav")
BIRDS = os.path.join(ROOT, "web", "yt_birds.m4a")
TUNING = os.path.join(ROOT, "analytics", "youtube_tuning.json")
YELLOW = (247, 201, 40)
W, H = 1080, 1920
LEN = {"w": 13.0, "lf": 6.0}   # lf = length of the Bible clip (youtube/bg/bible.mp4)

# posting windows (America/Chicago); each day takes the next option in turn so every time gets tried
MORNING = ["07:00", "08:00", "06:30", "09:00", "07:30", "08:30"]
AFTERNOON = ["13:00", "14:00", "12:30", "15:00", "13:30", "12:00", "14:30"]
DAYTIME = ["10:30", "16:30", "11:00", "17:30", "10:00", "16:00", "18:30", "11:30", "17:00", "15:30", "19:00"]
COMBOS = [(b, o) for b in ("golden", "night", "dawn", "rays") for o in (0.30, 0.55)]
TAGS = "#shorts #god #jesus #bible #faith #christian #godmessage #bibleverse #scripturespark"
LIFT_TAGS = "#shorts #god #jesus #faith #christian #encouragement #hope #godsays #scripturespark"


def tuning():
    try:
        return json.load(open(TUNING))
    except (OSError, ValueError):
        return {}


def messages():
    out = []
    for line in open(os.path.join(ROOT, "daily", "messages.txt"), encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            o, b, t, ref, c = [x.strip() for x in line.split("|")]
            out.append({"o": o, "b": b, "t": t, "r": bible.label(ref), "v": bible.display_text(ref), "c": c})
    return out


def lifts():
    out = []
    for line in open(os.path.join(HERE, "lifts.txt"), encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            when, title, text = [x.strip() for x in line.split("|", 2)]
            out.append({"when": when, "title": title, "text": text})
    return out


def season(d):
    if d.month == 12 and d.day <= 23:
        return "advent"
    if d.month == 12:
        return "christmas"
    if d.month == 1 and d.day <= 14:
        return "newyear"
    if d.month in (1, 2):
        return "winter"
    return None


def ordinal(n):
    return f"{n}{'TH' if 11 <= n % 100 <= 13 else {1: 'ST', 2: 'ND', 3: 'RD'}.get(n % 10, 'TH')}"


def word_title(m):
    for s in (m["o"], m["c"]):
        if len(s) <= 60:
            return s.rstrip(".")
    return "God has a message for you today"


def plan(start, days):
    """Plan every day from START (so message and line cycles never repeat early) and return the requested days."""
    if start < START:
        days -= (START - start).days; start = START
    tn = tuning()
    msgs, L = messages(), lifts()
    rng = random.Random(41)
    order = []
    while len(order) < 2 * ((start - START).days + days + 1):
        cyc = list(range(len(msgs))); rng.shuffle(cyc); order += cyc
    pools, queues = {}, {}
    for i, x in enumerate(L):
        pools.setdefault(x["when"], []).append(i)
    lrng = random.Random(43)

    def take(tag):
        if not queues.get(tag):
            q = pools[tag][:]; lrng.shuffle(q); queues[tag] = q
        return queues[tag].pop(0)

    combo_order = COMBOS[:]; random.Random(47).shuffle(combo_order)
    out, n = [], 0
    prev = [None, None]   # last word / lift time in minutes (from TWO_FROM)
    wn = 0                # word videos since TWO_FROM (background x overlay rotation)
    d = START
    while d < start + dt.timedelta(days):
        k = (d - START).days
        h = int(hashlib.md5(d.isoformat().encode()).hexdigest()[:8], 16)
        # lift line: exact date > weekday tag (about half the time) > season (2 of 3 days) > any
        md = d.strftime("%m-%d")
        wd = {0: "mon", 4: "fri", 6: "sun"}.get(d.weekday())
        s = season(d)
        if md in pools:
            li = pools[md][0]
        elif wd in pools and h % 2 == 0:
            li = take(wd)
        elif s in pools and h % 3 != 0:
            li = take(s)
        else:
            li = take("any")
        mins = lambda t: int(t[:2]) * 60 + int(t[3:])
        hhmm = lambda m: f"{m // 60:02d}:{m % 60:02d}"
        if d < TWO_FROM:
            mo, af, dy = MORNING, AFTERNOON, DAYTIME
            t1, t2 = mo[k % len(mo)], af[k % len(af)]
            cands = [t for t in dy if all(abs(mins(t) - mins(x)) >= 75 for x in (t1, t2))]
            t3 = cands[k % len(cands)] if cands else dy[k % len(dy)]
            slots = (("w1", t1), ("w2", t2), ("lf", t3))
        else:
            # Buffer's free plan sends at most 2 YouTube posts per channel in any 24 hours, so with 2 posts a day
            # each slot must go out at least a little later than the same slot the day before (+2 min). Test
            # weeks sweep the slot later by 20 min a day; afterwards it holds at the tuned time (it can move
            # later at once, but only drifts back earlier never, so pick tuned times with that in mind).
            j = (d - TWO_FROM).days
            want_w = mins(tn["word_time"]) if tn.get("word_time") else min(mins("06:30") + 20 * j, mins("10:30"))
            want_l = mins(tn["lift_time"]) if tn.get("lift_time") else min(mins("16:35") + 20 * j, mins("19:35"))
            tw = max(want_w, prev[0] + 2) if prev[0] is not None else want_w
            tl = max(want_l, prev[1] + 2) if prev[1] is not None else want_l
            tw, tl = min(tw, 13 * 60), min(tl, 23 * 60)
            prev[:] = [tw, tl]
            slots = (("w1", hhmm(tw)), ("lf", hhmm(tl)))
            if d >= ONE_FROM:   # one post a day: continue from the last evening slot (12-15 19:39)
                one = mins("19:45") + ONE_GAP * (d - ONE_FROM).days
                slots = (("w1", hhmm(min(one, 23 * 60))),)
        day = []
        for slot, tm in slots:
            if tn.get("bg") and d > TEST_END and d.isoformat() >= tn.get("from", ""):
                bg, ov = tn["bg"], float(tn.get("overlay", 0.5))
            else:
                bg, ov = combo_order[n % len(combo_order)]
            if d >= TWO_FROM:   # separate rotations, so each type gets both overlays
                if slot == "lf":
                    ov = (0.30, 0.55)[k % 2] if not (tn.get("lift_overlay") and d > TEST_END) else float(tn["lift_overlay"])
                elif not (tn.get("bg") and d > TEST_END and d.isoformat() >= tn.get("from", "")):
                    bg, ov = combo_order[wn % len(combo_order)]; wn += 1
            n += 1
            e = {"key": f"{d.isoformat()}-{slot}", "date": d.isoformat(), "time": tm, "slot": slot, "bg": bg, "overlay": ov}
            if slot == "lf":
                bg = "bible"   # owner 2026-12-02: the yellow-text Shorts need a Bible behind them
                e["bg"] = bg
                x = L[li]
                e.update(kind="lift", title=x["title"], text=x["text"], description=LIFT_TAGS)
            else:
                m = msgs[order[2 * k + (slot == "w2")]]
                e.update(kind="word", msg=m, title=word_title(m), description=TAGS)
            day.append(e)
        if d >= start:
            out += sorted(day, key=lambda e: e["time"])
        d += dt.timedelta(1)
    return out


# ---------------- rendering ----------------

def font(name, size, weight=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
    return f


def wrap(draw, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= width or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def shadowed(layer, draw_fn):
    """Draw text twice: a soft dark shadow underneath, then the text."""
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(sh), (0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    layer.alpha_composite(sh)
    draw_fn(ImageDraw.Draw(layer), None)


def word_layer(e, d):
    m = e["msg"]
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    probe = ImageDraw.Draw(layer)
    top, bottom, width = 230, 1470, 860   # YouTube's title, channel name and buttons sit below ~1500 and at the right
    date = f"{d.strftime('%B').upper()} {ordinal(d.day)}"
    fd = font("BebasNeue-Regular.ttf", 168)
    for size in range(46, 30, -1):
        fb, fr, fs = font("DMSans.ttf", size, "Bold"), font("DMSans.ttf", size, "Regular"), font("DMSans.ttf", size, "SemiBold")
        fh = font("DMSans.ttf", size + 6, "SemiBold")
        blocks = [(["God is saying to you today:"], fh, 1.25)]
        blocks += [(wrap(probe, m["o"], fb, width), fb, 1.28), (wrap(probe, m["b"], fr, width), fr, 1.28),
                   (wrap(probe, m["t"], fr, width), fr, 1.28),
                   (wrap(probe, f"“{m['v']}”", fs, width), fs, 1.28),
                   ([f"— {m['r']}"], font("DMSans.ttf", size - 4, "Medium"), 1.3),
                   (wrap(probe, m["c"], fb, width), fb, 1.28)]
        gap = int(size * 0.85)
        hgt = 168 + 40 + sum(len(ls) * f.size * lh for ls, f, lh in blocks) + gap * (len(blocks) - 2)
        if hgt <= bottom - top:
            break
    y0 = top + max(0, (bottom - top - hgt) // 3)

    def draw(dr, shadow):
        y = y0
        col = shadow or YELLOW
        tw = dr.textlength(date, font=fd)
        dr.text(((W - tw) / 2, y), date, font=fd, fill=col)
        y += 168 + 40
        for i, (ls, f, lh) in enumerate(blocks):
            for ln in ls:
                tw = dr.textlength(ln, font=f)
                dr.text(((W - tw) / 2, y), ln, font=f, fill=shadow or (255, 255, 255))
                y += f.size * lh
            if i != 4:   # the reference sits right under its verse
                y += gap
    shadowed(layer, draw)
    return layer


def lift_layer(e):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    probe = ImageDraw.Draw(layer)
    for size in range(84, 50, -2):
        f = font("Lexend.ttf", size, "Medium")
        lines = wrap(probe, e["text"], f, 800)
        hgt = len(lines) * size * 1.3
        if hgt <= 700:
            break
    y0 = 860 - hgt / 2

    def draw(dr, shadow):
        y = y0
        for ln in lines:
            tw = dr.textlength(ln, font=f)
            dr.text(((W - tw) / 2, y), ln, font=f, fill=shadow or YELLOW)
            y += size * 1.3
    shadowed(layer, draw)
    return layer


def birds():
    if not os.path.exists(BIRDS):
        # owner-supplied birdsong (~8.9 s): two copies with a 1 s crossfade (~16.7 s), soft rumble cut, about -19 LUFS
        fc = ("[0:a][1:a]acrossfade=d=1:c1=tri:c2=tri,highpass=f=150,loudnorm=I=-19:TP=-3:LRA=7,"
              "aformat=channel_layouts=stereo[a]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", BIRDS_SRC, "-i", BIRDS_SRC, "-filter_complex", fc,
                        "-map", "[a]", "-ar", "44100", "-c:a", "aac", "-b:a", "160k", BIRDS], check=True)
    return BIRDS


def render(e, out_dir):
    d = dt.date.fromisoformat(e["date"])
    total = LEN["w"] if e["kind"] == "word" else LEN["lf"]
    video_bg = e["bg"] == "bible"
    bgp = os.path.join(HERE, "bg", "bible.mp4") if video_bg else backgrounds.path(e["bg"])
    if not os.path.exists(bgp):
        backgrounds.make(e["bg"])
    layer = word_layer(e, d) if e["kind"] == "word" else lift_layer(e)
    os.makedirs(out_dir, exist_ok=True)
    txt = os.path.join(out_dir, "text.png"); layer.save(txt)
    bw, bh = backgrounds.W, backgrounds.H
    move = (f"scale={W}:{H},setsar=1," if video_bg else
            f"crop={W}:{H}:x='{bw - W}*t/{total}':y='{bh - H}*(1-t/{total})',setsar=1,")
    fc = (f"[0:v]fps=30,{move}"
          f"drawbox=x=0:y=0:w={W}:h={H}:color=black@{e['overlay']:.2f}:t=fill[b];"
          f"[b][1:v]overlay=0:0,format=yuv420p,trim=duration={total}[v];"
          f"[2:a]atrim=0:{total},afade=t=in:st=0:d=0.4,afade=t=out:st={total - 1.4}:d=1.4,asetpts=PTS-STARTPTS[a]")
    out = os.path.join(out_dir, "video.mp4")
    bg_in = ["-i", bgp] if video_bg else ["-loop", "1", "-framerate", "30", "-t", str(total), "-i", bgp]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *bg_in,
                    "-loop", "1", "-framerate", "30", "-t", str(total), "-i", txt, "-i", birds(),
                    "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "20", "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                    "-ar", "44100", "-t", str(total), "-movflags", "+faststart", out], check=True)
    # first frame as a cover image (handy for checks)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-frames:v", "1", "-q:v", "3",
                    os.path.join(out_dir, "cover.jpg")], check=True)
    os.remove(txt)
    return out


def build(out_root, start, days, prev=None):
    """Render every planned video into out_root/<key>/ and write out_root/manifest.json.
    Keys already in prev/manifest.json (published, maybe queued in Buffer) are copied unchanged."""
    shutil.rmtree(out_root, ignore_errors=True); os.makedirs(out_root)
    old = {}
    if prev and os.path.exists(os.path.join(prev, "manifest.json")):
        for x in json.load(open(os.path.join(prev, "manifest.json"))):
            fresh = set(k for k in os.environ.get("FRESH_KEYS", "").split(",") if k)
            if x["key"] not in fresh and os.path.exists(os.path.join(prev, x["key"], "video.mp4")):
                old[x["key"]] = x
    man = []
    for e in plan(start, days):
        if e["key"] in old:
            shutil.copytree(os.path.join(prev, e["key"]), os.path.join(out_root, e["key"]))
            man.append(old[e["key"]]); continue
        render(e, os.path.join(out_root, e["key"]))
        x = {k: v for k, v in e.items() if k != "msg"}
        if e["kind"] == "word":
            x["ref"] = e["msg"]["r"]; x["opener"] = e["msg"]["o"]
        x["video"] = f"{e['key']}/video.mp4"
        man.append(x)
    man.sort(key=lambda x: (x["date"], x["time"]))
    json.dump(man, open(os.path.join(out_root, "manifest.json"), "w"), ensure_ascii=False, indent=1)
    return man


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "plan":
        for e in plan(dt.date.fromisoformat(sys.argv[2]), int(sys.argv[3])):
            print(e["date"], e["time"], e["slot"], e["bg"], e["overlay"], "|", e["title"])
    elif cmd == "build":
        m = build(sys.argv[2], dt.date.fromisoformat(sys.argv[3]), int(sys.argv[4]), sys.argv[5] if len(sys.argv) > 5 else None)
        print(len(m), "videos ->", sys.argv[2])
