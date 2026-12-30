"""Build the post library + 3-year posting schedule -> build/library.json

Post types
  V  : 10 Bible verses for a topic (list cover + verse text slides + CTA)
  C  : 10 Bible chapters for a topic (list cover + chapter summary slides + CTA)
  P  : 7-day reading plan for a topic
  S  : single verse post (hook slide + verse slide + CTA)
  KC : stack of 5 chapter lists (like the screenshot carousel)
  KV : stack of 5 verse lists
  D  : daily word ("Today God is saying to you"), slot 0
  Q  : Bible quiz (4 multiple-choice questions, swipe to reveal), slot 5 / 4pm
"""
import datetime as dt, glob, hashlib, json, os, random, re
import bible, library, quiz

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "build")
START = dt.date(2026, 11, 10)
DAYS = 3 * 365 + 1

ABOUT = set("""godslove grace salvation gods-promises faithfulness presence holyspirit love money integrity gossip words justice unity
humility pride heaven eternallife forgiveness faith identity purpose obedience holiness fasting worship gratitude contentment trust
generosity hospitality stewardship timemanagement victory kindness friendship enemies neighbor poor church serving evangelism success
patience discipline selfcontrol purity temptation rest creation prayer wisdom peace joy hope surrender growth marriage""".split())

# Sensitive topics get a gentle support line in the caption.
CARE = set("depression givingup trauma lonely panic brokenheart grief childloss miscarriage lossofparent addiction".split())

# Topics pinned to dates (not used outside their window).
SEASONAL = set("christmas advent easter goodfriday thanksgiving newyear lent mothersday fathersday backtoschool harvest winter monday sunday".split())

def h(s):
    return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)

def pick(options, key):
    return options[h(key) % len(options)]

def prep(t):
    return "About" if t["id"] in ABOUT else "for"

# "When You..." phrasing, which is what the account's best-performing posts use.
WHEN = {
 "anxiety": "When You're Anxious", "fear": "When You're Afraid", "overthinking": "When You Can't Stop Overthinking",
 "depression": "When Everything Feels Heavy", "lonely": "When You Feel Alone", "sleep": "When You Can't Sleep",
 "stress": "When You're Stressed", "overwhelmed": "When You Feel Overwhelmed", "anger": "When You're Angry",
 "comparison": "When You Can't Stop Comparing", "selfworth": "When You Feel Like You're Not Enough",
 "givingup": "When You Feel Like Giving Up", "burnout": "When You're Burned Out", "courage": "When You Need Courage",
 "guilt": "When You Can't Let Go of Shame", "regret": "When You Regret Your Past", "panic": "When Panic Hits",
 "numb": "When God Feels Far Away", "strength": "When You Need Strength", "hope": "When You Need Hope",
 "peace": "When You Need Peace", "confidence": "When You Doubt Yourself", "patience": "When You're Running Out of Patience",
 "grief": "When You're Grieving", "brokenheart": "When Your Heart Is Broken", "breakup": "When You're Going Through a Breakup",
 "betrayal": "When Someone Betrays You", "forgiveothers": "When It's Hard to Forgive", "rejection": "When You Feel Rejected",
 "disappointment": "When Life Didn't Go as Planned", "unansweredprayer": "When God Seems Silent", "waiting": "When You're Waiting on God",
 "suffering": "When You're Suffering", "trials": "When Life Gets Hard", "healing": "When You Need Healing",
 "sickness": "When You're Sick", "temptation": "When You're Tempted", "protection": "When You Need Protection",
 "forgotten": "When You Feel Forgotten", "wilderness": "When You're in a Dry Season", "trauma": "When You're Healing From Trauma",
 "jobloss": "When You Lose Your Job", "marriagestruggles": "When Your Marriage Is Struggling", "doubt": "When You're Doubting",
 "decisions": "When You Have a Big Decision to Make", "guidance": "When You Don't Know What to Do Next",
 "unqualified": "When You Feel Unqualified", "future": "When You're Worried About the Future", "stuck": "When You Feel Stuck",
 "behind": "When You Feel Behind in Life", "unfair": "When Life Feels Unfair", "miraclesneed": "When You Need a Miracle",
 "financialstress": "When Money Is Tight", "tiredmoms": "When You're a Tired Mom", "familyconflict": "When Family Is Hard",
 "toxicpeople": "When People Are Difficult", "repentance": "When You've Drifted From God", "peoplepleasing": "When You Need Everyone to Like You",
 # 2026-11-14: more emotional topics get "When You..." titles (best title style on the account)
 "lossofparent": "When You Miss Your Mom or Dad", "childloss": "When You've Lost a Child", "miscarriage": "When You've Lost a Baby",
 "chronicillness": "When the Pain Won't Go Away", "surgery": "When You're Facing Surgery", "addiction": "When You're Fighting an Addiction",
 "divorce": "When You're Going Through a Divorce", "prodigal": "When Your Child Has Walked Away From God", "infertility": "When You're Waiting for a Baby",
 "singleparents": "When You're Parenting Alone", "caregivers": "When You're Caring for Someone You Love", "widows": "When You've Lost Your Spouse",
 "debt": "When You're Drowning in Debt", "negativethoughts": "When Negative Thoughts Take Over", "bodyimage": "When You Don't Like Your Reflection",
 "perfectionism": "When You Feel Like You Have to Be Perfect", "exams": "When You're Stressed About a Test", "persecution": "When You're Mocked for Your Faith",
 "newbeginnings": "When You're Starting Over",
}

def if_(w):
    """ "When You Feel Alone" -> "If You Feel Alone" (title variety for the When-You topics). """
    return "If " + w[5:] if w.startswith("When ") else w

def verse_title(t):
    if t["tv"]:
        return t["tv"]
    if t["id"] in WHEN:
        # 2026-11-21: "Read This If..." added so the covers don't all read "Bible Verses for When..."
        return pick([f"10 Best Bible Verses for {WHEN[t['id']]}", f"Bible Verses for {WHEN[t['id']]}", f"Bible Verses to Read {WHEN[t['id']]}",
                     f"Read This {if_(WHEN[t['id']])}", f"Read This {if_(WHEN[t['id']])}",
                     # 2026-11-23: the winning "without looking" dare on list covers (cover shows the 10 refs, the next slides are the answers)
                     f"Bible Verses for {WHEN[t['id']]}. Can You Quote Them Without Looking?",
                     f"Bible Verses for {WHEN[t['id']]}. Can You Quote Them Without Looking?",
                     f"Bible Verses for {WHEN[t['id']]}. Can You Quote Them Without Looking?"], "V" + t["id"])
    p, s = prep(t), t["subject"]
    if p == "About":
        return pick([f"Bible Verses About {s}", f"What the Bible Says About {s}", f"10 Bible Verses About {s}"], "V" + t["id"])
    return pick([f"Bible Verses {p} {s}", f"Save These Verses {p} {s}", f"10 Bible Verses {p} {s}", f"Scriptures {p} {s}"], "V" + t["id"])

def chapter_title(t):
    if t["tc"]:
        return t["tc"]
    if t["id"] in WHEN:
        return pick([f"Best Chapters to Read {WHEN[t['id']]}", f"Bible Chapters to Read {WHEN[t['id']]}",
                     f"Read These Chapters {if_(WHEN[t['id']])}", f"Read These Chapters {if_(WHEN[t['id']])}",
                     f"Bible Chapters for {WHEN[t['id']]}. How Many Have You Read?",
                     f"Bible Chapters for {WHEN[t['id']]}. How Many Have You Read?"], "C" + t["id"])
    p, s = prep(t), t["subject"]
    if p == "About":
        return pick([f"Bible Chapters About {s}", f"Best Chapters to Read About {s}"], "C" + t["id"])
    return pick([f"Best Bible Chapters {p} {s}", f"Best Chapters to Read {p} {s}", f"Bible Chapters {p} {s}"], "C" + t["id"])

def plan_title(t):
    p = "on" if prep(t) == "About" else "for"
    return f"A 7-Day Bible Reading Plan {p} {t['subject']}"

PROPER = {"God", "God's", "Jesus", "Christ", "Christmas", "Easter", "Thanksgiving", "Advent", "Lent", "Good", "Friday",
          "Sunday", "Monday", "Mother's", "Father's", "Holy", "Spirit", "Scripture", "I", "Bible", "Day"}

def sentence_case(subject):
    return " ".join(w if w in PROPER or w.strip('"') in PROPER else w.lower() for w in subject.split())

SINGLE_OVERRIDE = {
    "memorize": "A verse every Christian should know by heart.",
    "prayers": "Pray this one over your day.",
    "shortverses": "Short enough to memorize today.",
    "jesuswords": "Words Jesus said that still hold today.",
    "advent": "Preparing your heart for Christmas starts here.",
}

CAT_TAGS = {"mind": ["mentalhealth", "christianmentalhealth"], "heart": ["hope", "comfort"], "love": ["christiancouples", "relationships"],
            "family": ["christianfamily", "christianparenting"], "faith": ["faith", "christianliving"], "life": ["christianlife", "dailydevotional"],
            "seasons": ["devotional", "christianholiday"], "study": ["biblestudy", "learnthebible"]}
TOPIC_TAGS = {
 "anxiety": ["anxiety", "anxietyrelief"], "fear": ["fear", "courage"], "overthinking": ["overthinking", "anxiety"], "depression": ["depression", "mentalhealthmatters"],
 "lonely": ["loneliness", "notalone"], "sleep": ["insomnia", "cantsleep"], "stress": ["stress", "overwhelmed"], "overwhelmed": ["overwhelmed", "stress"],
 "anger": ["anger", "selfcontrol"], "comparison": ["comparison", "jealousy"], "selfworth": ["selfworth", "youareenough"], "givingup": ["dontgiveup", "keepgoing"],
 "burnout": ["burnout", "rest"], "peace": ["peace", "calm"], "joy": ["joy", "happiness"], "hope": ["hope", "encouragement"], "strength": ["strength", "encouragement"],
 "courage": ["courage", "bebrave"], "guilt": ["shame", "forgiveness"], "regret": ["regret", "newbeginnings"], "panic": ["panicattack", "anxiety"],
 "grief": ["grief", "loss"], "lossofparent": ["grief", "missingmom"], "childloss": ["childloss", "grief"], "miscarriage": ["miscarriage", "infantloss"],
 "brokenheart": ["heartbreak", "healing"], "breakup": ["breakup", "heartbreak"], "betrayal": ["betrayal", "trustissues"], "forgiveothers": ["forgiveness", "letgo"],
 "rejection": ["rejection", "chosen"], "unansweredprayer": ["prayer", "waitingongod"], "waiting": ["waitingongod", "patience"], "healing": ["healing", "prayerforhealing"],
 "sickness": ["sick", "healing"], "chronicillness": ["chronicillness", "chronicpain"], "addiction": ["recovery", "sobriety"], "temptation": ["temptation", "purity"],
 "marriage": ["marriage", "christianmarriage"], "couples": ["couples", "christiancouples"], "dating": ["christiandating", "dating"], "singleness": ["single", "christiansingles"],
 "moms": ["momlife", "christianmom"], "tiredmoms": ["momlife", "tiredmom"], "dads": ["dadlife", "christiandad"], "teens": ["teens", "youthgroup"], "kids": ["kids", "sundayschool"],
 "students": ["studytok", "college"], "exams": ["finals", "studytok"], "work": ["work", "9to5"], "money": ["money", "finance"], "financialstress": ["money", "provision"],
 "christmas": ["christmas", "jesusisthereason"], "easter": ["easter", "heisrisen"], "thanksgiving": ["thanksgiving", "grateful"], "newyear": ["newyear", "newbeginnings"],
 "prayer": ["prayer", "howtopray"], "newbeliever": ["newbeliever", "newchristian"], "startbible": ["biblereading", "bibleforbeginners"],
}


SINGLE_HOOKS = [
    "{hook}", "{hook}", "{hook}", "{hook}", "{hook}",
    "Read this if you need it today.",
    "Save this for the day you need it.",
    "A verse to hold on to.",
]

# 2026-11-30 (owner: replicate winners): every stack title uses the "Save these for ..." form of the best
# stack so far ("Save these for your hardest days", 4,403 views, 81 shares; other stack titles 70).
STACK_CHAPTER_HOOKS = {
    "any": ["Save these for your hardest days", "Save these for whatever you're going through",
            "Save these Bible chapters for when life gets hard", "Save these for the day you need them",
            "Save these for your next Bible study", "Save these for when life happens"],
    "mind": ["Save these for when your mind won't rest", "Save these for your anxious days"],
    "heart": ["Save these for your hardest days", "Save these for when life gets hard"],
    "love": ["Save these for the people you love", "Save these for your relationships"],
    "family": ["Save these for your family", "Save these for every season of family life"],
    "faith": ["Save these for when your faith feels weak", "Save these to grow your faith"],
    "life": ["Save these for real life", "Save these for work, money, and everything in between"],
    "study": ["Save these for your Bible study", "Save these Bible chapters for your quiet time"],
}
STACK_VERSE_HOOKS = {
    "any": ["Save these verses for your hardest days", "Save these. You'll need one of these soon.",
            "Save these verses for whatever you're going through", "Save these for the day you need them",
            "Save these verses for every season of life", "Save the one you need today"],
    "mind": ["Save these verses for your anxious days", "Save these for when your mind won't slow down"],
    "heart": ["Save these verses for your hardest days", "Save these for when life breaks your heart"],
    "love": ["Save these verses for the people you love", "Save these for every relationship"],
    "family": ["Save these verses to pray over your family", "Save these for your family"],
    "faith": ["Save these verses for when your faith feels weak", "Save these verses every believer should know"],
    "life": ["Save these verses for real life", "Save these for work, school, and real life"],
}

def build():
    topics = library.load_topics()
    probs = library.validate(topics)
    if probs:
        raise SystemExit("Fix library problems first:\n" + "\n".join(probs))
    summaries = {}
    for f in glob.glob(os.path.join(HERE, "chapters", "*.txt")):
        for line in open(f, encoding="utf-8"):
            if "|" in line:
                k, v = [x.strip() for x in line.split("|", 1)]
                summaries[bible.label(k)] = v.replace('"', "“", 1).replace('"', "”", 1).replace('"', "“", 1).replace('"', "”", 1)

    T, verses_text = {}, {}
    for t in topics:
        vl = [bible.label(r) for r, _, _ in t["verses"]]
        cl = [bible.label(c) for c, _ in t["chapters"]]
        for lab in vl:
            verses_text[lab] = bible.display_text(lab)
        tags = TOPIC_TAGS.get(t["id"]) or CAT_TAGS.get(t["cat"], [])
        T[t["id"]] = {"s": t["subject"], "cat": t["cat"], "hook": t["hook"], "v": vl, "c": cl,
                      "care": t["id"] in CARE, "tags": tags, "about": t["id"] in ABOUT,
                      "tv": t["tv"], "tc": t["tc"], "when": WHEN.get(t["id"])}

    posts = []
    for t in topics:
        tid = t["id"]
        if len(T[tid]["v"]) >= 8:
            posts.append({"id": f"V:{tid}", "t": "V", "k": tid, "ti": verse_title(t)})
            if posts[-1]["ti"].startswith("Read This If"):   # keep "Bible verses" in the caption's first line (search)
                posts[-1]["cap"] = posts[-1]["ti"] + ": 10 Bible verses"
        if len(T[tid]["c"]) >= 6:
            posts.append({"id": f"C:{tid}", "t": "C", "k": tid, "ti": chapter_title(t)})
            if posts[-1]["ti"].startswith("Read These Chapters If"):
                posts[-1]["cap"] = posts[-1]["ti"].replace("Read These Chapters", "Read These Bible Chapters", 1)
        if len(T[tid]["c"]) >= 7 and t["cat"] != "study":
            posts.append({"id": f"P:{tid}", "t": "P", "k": tid, "ti": plan_title(t)})
        plural = re.search(r"\b(these|verses|chapters|them|ones)\b", t["hook"], re.I)
        own = SINGLE_OVERRIDE.get(tid) or (t["hook"] if not plural else
              f"A Bible verse {'about' if prep(t) == 'About' else 'for'} {sentence_case(t['subject'])}.")
        for i, lab in enumerate(T[tid]["v"]):
            hook = pick(SINGLE_HOOKS, f"S{tid}{i}").format(hook=own)
            if tid in ("beatitudes", "commandments", "armor", "iam", "namesofgod", "prophecies", "fruit"):
                hook = own
            # vh: topic-specific hook used for the 9pm verse video (first second on screen + start of caption, for search)
            posts.append({"id": f"S:{tid}:{i}", "t": "S", "k": tid, "v": lab, "ti": hook, "vh": own})

    # Stacks: 5 topics each, from a category pool (or mixed), never repeating a combination.
    rng = random.Random(7)
    general = [x for x in T if x not in SEASONAL]
    by_cat = {}
    for x in general:
        by_cat.setdefault(T[x]["cat"], []).append(x)
    used = set()
    for kind, hooks_map, need in (("KC", STACK_CHAPTER_HOOKS, "c"), ("KV", STACK_VERSE_HOOKS, "v")):
        made = 0
        tries = 0
        while made < 180 and tries < 10000:
            tries += 1
            cat = rng.choice(list(hooks_map.keys()))
            pool = [x for x in (general if cat == "any" else by_cat.get(cat, [])) if len(T[x][need]) >= (6 if need == "c" else 8)]
            if need == "v":
                pool = [x for x in pool if T[x]["cat"] != "study"]
            if len(pool) < 5:
                continue
            ks = tuple(sorted(rng.sample(pool, 5)))
            if (kind, ks) in used:
                continue
            used.add((kind, ks))
            ks = list(ks)
            rng.shuffle(ks)
            posts.append({"id": f"{kind}:{made}", "t": kind, "ks": ks, "ti": rng.choice(hooks_map[cat]), "cat": cat})
            made += 1

    byid = {p["id"]: p for p in posts}
    hist = load_tuning()
    schedule = make_schedule(posts, T, hist)
    # daily "God is saying to you today" post, first slot every day; messages cycle without repeats
    daily = []
    for line in open(os.path.join(HERE, "daily", "messages.txt"), encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            o, b, tn, ref, c = [x.strip() for x in line.split("|")]
            daily.append({"o": o, "b": b, "t": tn, "r": bible.label(ref), "v": bible.display_text(ref), "c": c})
    drng = random.Random(11); order = []
    while len(order) < len(schedule):
        cyc = list(range(len(daily))); drng.shuffle(cyc)
        if order and cyc[0] == order[-1]: cyc.append(cyc.pop(0))
        order += cyc
    for i, day in enumerate(schedule):
        d = (START + dt.timedelta(i)).isoformat()
        pid = f"D:{d}"
        posts.append({"id": pid, "t": "D", "date": d, "m": order[i], "ti": f"Today God is saying to you: {daily[order[i]]['o']}"})
        day.insert(0, pid)
    # daily Bible quiz, appended as the last slot (index 5) of every day
    Qs, qprobs = quiz.load()
    if qprobs:
        raise SystemExit("Fix quiz problems first (python3 quiz.py):\n" + "\n".join(qprobs))
    q2 = add_quiz(posts, schedule, Qs, hist)
    add_redletter(posts, schedule)
    add_topic_quiz(posts, schedule, Qs, T)
    for day, p in zip(schedule, q2):   # schedule index 8 (only from QUIZ2_FROM)
        if p:
            posts.append(p); day.append(p["id"])
    add_app_stories(posts, schedule)
    chapter_stack_nights(schedule, {p["id"]: p for p in posts})
    fresh_stack_titles(schedule, {p["id"]: p for p in posts})
    # 2026-11-28: Finish the Verse quizzes lead with their shortest verse (slide 2 is the first thing
    # read after the cover; the breakouts opened with 12-17 word verses, most flops with 15-31).
    # Same 4 questions, only the order changes; days already published keep their order.
    for p in posts:
        if p["t"] == "Q" and p.get("f") == "F" and p["date"] >= SHORT_FIRST_FROM:
            qs = p["qs"]
            i = min(range(len(qs)), key=lambda j: (len(Qs[qs[j]]["q"].split()), j))
            p["qs"] = [qs[i]] + qs[:i] + qs[i + 1:]
    # 2026-12-06 (owner: retention loops): on alternate days from LOOP_FROM the 16:00 quiz is a "loop" test: a dare on the
    # cover ("Bet you can't get #4"), questions ordered shortest verse first to longest last, and "Next one's harder"
    # on the answer slides. The other days stay as they are, so the nightly review compares the two in the same slot.
    for p in posts:
        if p["id"].startswith("Q:") and p["date"] >= LOOP_FROM and (p["date"] >= LOOP_DAILY_FROM or dt.date.fromisoformat(p["date"]).toordinal() % 2 == 1):
            p["loop"] = True
            p["qs"] = sorted(p["qs"], key=lambda q: (len(Qs[q]["q"].split()), p["qs"].index(q)))
    lib = {
        "meta": {"translation": "Berean Standard Bible (BSB)", "start": START.isoformat(), "days": len(schedule),
                 "built": dt.datetime.now().isoformat(timespec="minutes")},
        "topics": T, "verses": verses_text, "daily": daily, "chapters": summaries, "posts": posts, "schedule": schedule,
        "quiz": Qs,
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "library.json"), "w", encoding="utf-8") as f:
        json.dump(lib, f, ensure_ascii=False, separators=(",", ":"))
    counts = {}
    for p in posts:
        counts[p["t"]] = counts.get(p["t"], 0) + 1
    print("posts:", len(posts), counts)
    print("schedule days:", len(schedule), "size KB:", os.path.getsize(os.path.join(OUT, "library.json")) // 1024)
    return lib


# ---------------- performance tuning (analytics/tuning.json, written by perf.py tune) ----------------

TUNING = os.path.join(HERE, "analytics", "tuning.json")

def load_tuning():
    try:
        hist = json.load(open(TUNING, encoding="utf-8")).get("history", [])
    except FileNotFoundError:
        return []
    return sorted(hist, key=lambda t: t["effective_from"])

def load_published():
    """post id -> first date it was published, from analytics/performance.csv (empty without it)."""
    out = {}
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "analytics", "performance.csv")
    if os.path.exists(path):
        import csv
        for r in csv.DictReader(open(path, encoding="utf-8")):
            p, d = r.get("post", ""), r.get("date", "")
            if p and d and (p not in out or d < out[p]):
                out[p] = d
    return out


def tuning_for(d, hist):
    """The tuning step in effect on date d (the latest one whose effective_from <= d), or None."""
    cur = None
    for t in hist:
        if t["effective_from"] <= d.isoformat():
            cur = t
    return cur

def weighted_pattern(base, weights, length):
    """Spread types over `length` slots in proportion to base count x weight (smooth weighted round-robin),
    so a favored type shows up more often but every type still appears."""
    keys = list(base)
    w = {k: base[k] * float(weights.get(k, 1.0)) for k in keys}
    total, cur, seq = sum(w.values()), {k: 0.0 for k in keys}, []
    for _ in range(length):
        for k in keys:
            cur[k] += w[k]
        best = max(keys, key=lambda k: (cur[k], -keys.index(k)))
        seq.append(best); cur[best] -= total
    return seq


# ---------------- daily quiz ----------------

# Rotation of quiz styles (trivia most often). 11-day cycle: T x4, F x3, W x2, B x2.
QUIZ_PATTERN = ["T", "F", "W", "T", "B", "T", "F", "W", "B", "F", "T"]
QUIZ_TITLES = {   # 2026-11-17: "Can you finish all 4 without looking?" = 14,505 views; every other headline 66-3,286. Use the winner.
    "T": [("Bible Trivia", "Can you get all 4 without looking?")],
    "F": [("Finish the Verse", "Can you finish all 4 without looking?")],
    "W": [("Who Said It?", "Can you get all 4 without looking?")],
    "B": [("Guess the Book", "Can you name all 4 without looking?")],
}

# 2026-12-02 review: stack titles must not feel stale. With stacks at ~1.3 a day the same "Save these ..."
# title came back within days ("whatever you're going through" 12-01 and 12-02; "your hardest days" 4 times
# in 12-06..12-11). From this day a stack whose title already ran in the last STACK_TITLE_GAP days gets
# another title from its category (or the general list). Titles only; the stacks themselves don't change.
# The extra titles live here (not in STACK_*_HOOKS) because changing those lists reshuffles every stack id.
FRESH_TITLES_FROM = "2026-12-05"
STACK_TITLE_GAP = 10
LIST_SLOTS = (2, 4)   # posted list slots (19:00, 21:00) once the daily post is inserted at index 0
EXTRA_STACK_HOOKS = {
    "KC": {"any": ["Save these for the season you're in", "Save these for when you don't know what to read",
                   "Save these Bible chapters for the hard weeks", "Save these for a heavy week"],
           "mind": ["Save these for when your thoughts get loud", "Save these chapters for your anxious nights"],
           "heart": ["Save these for when your heart is heavy", "Save these chapters for the hard seasons"],
           "family": ["Save these chapters for your home"], "faith": ["Save these for when God feels quiet"],
           "life": ["Save these chapters for the week ahead"], "love": ["Save these chapters for your people"],
           "study": ["Save these for your next quiet time"]},
    "KV": {"any": ["Save these verses for the season you're in", "Save these verses for a heavy week",
                   "Save these verses for when you need a word", "Save these for the hard weeks"],
           "mind": ["Save these verses for when your thoughts get loud", "Save these verses for your anxious nights"],
           "heart": ["Save these verses for when your heart is heavy", "Save these verses for the hard seasons"],
           "family": ["Save these verses for your home"], "faith": ["Save these verses for when God feels quiet"],
           "life": ["Save these verses for the week ahead"], "love": ["Save these verses for your people"]},
}

KC_NIGHT_FROM = "2026-12-18"   # 2026-12-16 review: the 21:00 stack is a chapter stack (KC median ~3,100 at 21:00) instead of a verse stack (KV ~390)

def chapter_stack_nights(schedule, byid):
    """From KC_NIGHT_FROM, if the posted 21:00 list is a verse stack, swap in a chapter stack from a list slot that is no longer posted
    (12:00 / 19:00, schedule index 1 / 2): the same day's if there is one, else the nearest of the next 7 days."""
    first = (dt.date.fromisoformat(KC_NIGHT_FROM) - START).days
    for i in range(first, len(schedule)):
        if byid.get(schedule[i][4], {}).get("t") != "KV":
            continue
        spot = next(((j, k) for j in range(i, min(i + 8, len(schedule))) for k in (2, 1)
                     if byid.get(schedule[j][k], {}).get("t") == "KC"), None)
        if spot:
            j, k = spot
            schedule[i][4], schedule[j][k] = schedule[j][k], schedule[i][4]

# 2026-12-29 review: at 21:00, stack titles that name a hard moment ("a heavy week", "whatever you're going through",
# "when your faith feels weak", "when life gets hard") drew a median 1,281 views over 7 chapter stacks (14,735 / 4,539 /
# 3,566 / 1,281 / 762 / 461 / 309) against 364 for neutral ones over 5 ("your next Bible study", "the day you need
# them", "when life happens", "every season of family life"). From STRUGGLE_FROM the 21:00 stack only takes a struggle
# title (category ones first), still never one that ran in the last STACK_TITLE_GAP days.
STRUGGLE_FROM = "2027-01-01"
STRUGGLE_TITLES = {
    "KC": ["Save these for a heavy week", "Save these for whatever you're going through",
           "Save these for when your faith feels weak", "Save these for when life gets hard",
           "Save these Bible chapters for when life gets hard", "Save these for your hardest days",
           "Save these Bible chapters for the hard weeks", "Save these chapters for the hard seasons",
           "Save these for when your heart is heavy", "Save these for when your thoughts get loud",
           "Save these chapters for your anxious nights", "Save these for when your mind won't rest",
           "Save these for your anxious days", "Save these for when God feels quiet"],
    "KV": ["Save these verses for a heavy week", "Save these verses for whatever you're going through",
           "Save these verses for when your faith feels weak", "Save these verses for your hardest days",
           "Save these for the hard weeks", "Save these verses for the hard seasons",
           "Save these verses for when your heart is heavy", "Save these verses for when your thoughts get loud",
           "Save these verses for your anxious nights", "Save these verses for your anxious days",
           "Save these for when life breaks your heart", "Save these verses for when God feels quiet"],
}

def fresh_stack_titles(schedule, byid):
    """Re-title stacks (KC/KV) from FRESH_TITLES_FROM so no stack title repeats within STACK_TITLE_GAP days.
    From STRUGGLE_FROM the 21:00 stack (schedule index 4) only takes a title from STRUGGLE_TITLES."""
    seen = {}   # title -> last day index it ran
    early = set()   # ids that ran before FRESH_TITLES_FROM keep their title
    fixed = set()   # ids already titled at 21:00 from STRUGGLE_FROM
    first = (dt.date.fromisoformat(FRESH_TITLES_FROM) - START).days
    struggle = (dt.date.fromisoformat(STRUGGLE_FROM) - START).days
    for i, day in enumerate(schedule):
        for idx in LIST_SLOTS:
            if idx >= len(day) or (idx != 4 and i >= struggle):   # 19:00 (index 2) is an app story, not a list
                continue
            p = byid.get(day[idx])
            if not p or p["t"] not in ("KC", "KV"):
                continue
            if i < first:
                early.add(p["id"])
            elif i >= struggle and p["id"] in fixed:
                pass   # a stack recurs over the 3-year schedule; its first 21:00 run from STRUGGLE_FROM decides its title
            elif p["id"] not in early and (seen.get(p["ti"], -99) > i - STACK_TITLE_GAP
                                           or (idx == 4 and i >= struggle and p["ti"] not in STRUGGLE_TITLES[p["t"]])):
                base = STACK_CHAPTER_HOOKS if p["t"] == "KC" else STACK_VERSE_HOOKS
                cat = p.get("cat", "any")
                opts = (base.get(cat, []) + EXTRA_STACK_HOOKS[p["t"]].get(cat, [])
                        + base["any"] + EXTRA_STACK_HOOKS[p["t"]]["any"])
                opts = list(dict.fromkeys(opts))
                k = h(p["id"]) % len(opts)
                opts = opts[k:] + opts[:k]
                if idx == 4 and i >= struggle:
                    sl = STRUGGLE_TITLES[p["t"]]
                    k2 = h(p["id"]) % len(sl)
                    opts = [o for o in opts if o in sl] + [o for o in sl[k2:] + sl[:k2] if o not in opts]
                free = [o for o in opts if seen.get(o, -99) <= i - STACK_TITLE_GAP]
                if free:
                    p["ti"] = free[0]
            seen[p["ti"]] = i
            if i >= struggle:
                fixed.add(p["id"])

LOOP_FROM = "2026-12-09"   # first day of the 16:00 "loop" quiz test (alternate days)
LOOP_DAILY_FROM = "2026-12-22"   # every 16:00 quiz is a loop quiz (loop days 3 of 5 over 7,000 views, plain days 0 of 4)
SHORT_FIRST_FROM = "2026-12-01"   # first day Finish the Verse quizzes open with their shortest question
QUIZ2_FROM = "2026-12-01"   # 2026-11-30 (owner: replicate winners): 12:00 = a second Finish the Verse quiz (Q2:<date>, schedule index 8)
Q2_VARIANT_FROM = "2026-12-07"   # 2026-12-04 review: noon F quiz leads with the hook + its own kicker (12:00 and 16:00 had identical titles/captions)
XMAS_FROM = "2026-12-19"   # 2026-12-06 review: Christmas noon quizzes (quiz/christmas.txt) on these month-days each year
XMAS_Q2_DAYS = {"12-19", "12-21", "12-23", "12-24", "12-25"}
XMAS_KICKER = "Christmas Bible verses"
Q2_KICKERS = ["Famous Bible verses", "Bible verses you've heard all your life", "Verses you should know by heart",
              "The Bible verses everyone quotes"]
Q2_KICKERS2_FROM = "2026-12-16"   # 2026-12-13 review: keep the two noon kickers that broke out, drop the two at ~150, test one in the same "familiar" family
Q2_KICKERS2 = ["Bible verses you've heard all your life", "Famous Bible verses", "Bible verses you grew up hearing"]
Q2_KICKERS3_FROM = "2026-12-25"   # 2026-12-22 review: "grew up hearing" (153) out, "Verses you should know by heart" (152, then 1,776) back; same rotation slot
Q2_KICKERS3 = ["Bible verses you've heard all your life", "Famous Bible verses", "Verses you should know by heart"]
NY_Q2_FROM = "2026-12-30"   # 2026-12-26 review: seasonal noon kicker (Christmas noon quizzes median 317 vs ~160 for the plain kickers); 01-01 skipped (07:00 is the New Year quiz)
NY_Q2_DAYS = {"12-31", "01-02"}
NY_KICKER = "Bible verses to carry into the new year"
DISTINCT_ANSWERS_FROM = "2026-12-06"   # 2026-12-03 review: a topic quiz never repeats an answer word (same first 4 letters)
NO_REPEAT_FROM = "2026-12-03"   # 2026-11-30 review: from this day a list post already published (analytics/performance.csv) is never picked again
LATE2_FROM = "2026-12-17"  # first day a new cycle may include "late2" questions; asked-recently questions also go last in it
LATE_FROM = "2026-11-26"   # first day a new question cycle may include "late" questions

APP_STORY_FROM = "2026-12-05"   # 2026-11-30 (owner: "the wife and I" story): 19:00 = an app story (A:<date>, schedule index 9)


def load_app_stories():
    out, cur = [], None
    for line in open(os.path.join(HERE, "story", "app_stories.txt"), encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("@"):
            parts = [x.strip() for x in line[1:].split("|")]
            sid, hook = parts[0], parts[1]
            frm = next((p[5:].strip() for p in parts[2:] if p.startswith("from ")), "")
            until = next((p[6:].strip() for p in parts[2:] if p.startswith("until ")), "")
            # 2026-12-17: "| on DATE, DATE" = seasonal: posts only on those days (instead of that day's story), never in the cycle
            on = next((p[3:].replace(",", " ").split() for p in parts[2:] if p.startswith("on ")), [])
            cur = {"s": sid, "ti": hook, "sl": [], "ask": "", "from": frm, "until": until, "alts": [], "on": on}; out.append(cur)
        elif cur and line.startswith("= "):
            cur["alts"].append(line[2:].strip())
        elif cur and line.startswith("- "):
            cur["sl"].append(line[2:].strip())
        elif cur and line.startswith("> "):
            cur["ask"] = line[2:].strip()
    for x in out:
        if not 3 <= len(x["sl"]) <= 7:
            raise SystemExit(f"story/app_stories.txt: {x['s']} needs 3-7 slides")
    return out


ALT_HOOK_FROM = "2026-12-15"


def add_app_stories(posts, schedule):
    """One app story a day from APP_STORY_FROM, appended as schedule index 9 (days from QUIZ2_FROM have 9 entries).
    Stories cycle in a shuffled order without repeats. A story marked "| from YYYY-MM-DD" joins only cycles that
    start on or after that day, so adding one never reshuffles a cycle that is already published."""
    stories = load_app_stories()
    pinned = {d: (x, n) for x in stories for n, d in enumerate(x["on"])}   # seasonal stories: nth date uses the nth hook
    stories = [x for x in stories if not x["on"]]
    rng = random.Random(53); order = []; runs = {}
    for i, day in enumerate(schedule):
        d = (START + dt.timedelta(i)).isoformat()
        if d < APP_STORY_FROM:
            continue
        # 2026-12-11: a story marked "| until YYYY-MM-DD" is retired after that day (skipped in the running cycle,
        # left out of new ones); days up to that date keep exactly the order they had.
        live = lambda x: not x["until"] or d <= x["until"]
        while order and not live(stories[order[0]]):
            order.pop(0)
        if not order:
            order = [j for j, x in enumerate(stories) if not x["from"]]; rng.shuffle(order)
            order = [j for j in order if live(stories[j])]
            n_undated = len(order)
            order += [j for j, x in enumerate(stories) if x["from"] and x["from"] <= d and live(x)]
            late = order[n_undated:]
            if late:   # 2026-12-09: dated stories take random places in the cycle (the undated order stays as before)
                base = order[:len(order) - len(late)]
                r2 = random.Random(f"{d}-late")
                for j in late:
                    base.insert(r2.randint(0, len(base)), j)
                order = base
        j = order.pop(0); x = stories[j]
        n = runs.get(j, 0); runs[j] = n + 1
        # 2026-12-12: a rerun of the same carousel with the same hook drew 37 views vs 413 the first time (TikTok
        # holds back near-duplicate posts), so from ALT_HOOK_FROM a rerun takes the story's next "= " hook.
        hooks = [x["ti"]] + x["alts"]
        ti = hooks[n % len(hooks)] if d >= ALT_HOOK_FROM else x["ti"]
        if d in pinned:
            x, n = pinned[d]; runs[j] -= 1   # the story it replaces keeps its hook for its next turn
            hooks = [x["ti"]] + x["alts"]; ti = hooks[n % len(hooks)]
        pid = f"A:{d}"
        posts.append({"id": pid, "t": "A", "date": d, "s": x["s"], "ti": ti, "sl": x["sl"], "ask": x["ask"]})
        while len(day) < 9:   # keep the index fixed even if an earlier index is missing
            day.append(day[-1])
        day.append(pid)


def add_quiz(posts, schedule, Qs, hist=()):
    """One quiz post per day. Each style's questions cycle in shuffled order, so a question
    only repeats after its whole pool has been used; no two questions in a post share a verse."""
    rng = random.Random(23)
    pools = {f: sorted(k for k, q in Qs.items() if q["f"] == f and not q.get("late") and not q.get("late2") and not q.get("xmas")) for f in "TFWB"}
    # 2026-11-25: questions added later ("late", see quiz.py) join only cycles built from LATE_FROM on,
    # so the cycles already in progress (and every quiz before) keep exactly the same questions.
    late = {f: sorted(k for k, q in Qs.items() if q["f"] == f and q.get("late")) for f in "TFWB"}
    late2 = {f: sorted(k for k, q in Qs.items() if q["f"] == f and q.get("late2")) for f in "TFWB"}
    asked = {}
    queues = {f: [] for f in pools}
    today = [None]
    q2 = []
    xmas = sorted(k for k, q in Qs.items() if q.get("xmas"))
    xq = []

    def take_xmas():
        out = []
        while len(out) < 4:
            if not xq:
                cyc = xmas[:]; rng.shuffle(cyc); xq.extend(cyc)
            qid = xq.pop(0)
            if qid not in out and all(Qs[qid]["r"] != Qs[o]["r"] for o in out):
                out.append(qid)
        return out

    def take(f):
        out, skipped = [], []
        while len(out) < 4:
            if not queues[f]:
                cyc = pools[f][:] + (late[f] if today[0] >= LATE_FROM else [])
                if today[0] >= LATE2_FROM:
                    cyc += late2[f]
                rng.shuffle(cyc)
                if today[0] >= LATE2_FROM:   # 2026-12-14: at a cycle boundary a question could come back after 2 days
                    recent = lambda q: (dt.date.fromisoformat(today[0]) - dt.date.fromisoformat(asked.get(q, "2000-01-01"))).days < 14
                    cyc.sort(key=recent)
                queues[f] = cyc
            qid = queues[f].pop(0)
            if qid in out or any(Qs[qid]["r"] == Qs[o]["r"] for o in out):
                skipped.append(qid); continue
            out.append(qid); asked[qid] = today[0]
        queues[f] = skipped + queues[f]
        return out

    for i, day in enumerate(schedule):
        d = (START + dt.timedelta(i)).isoformat()
        today[0] = d
        tn = tuning_for(START + dt.timedelta(i), hist)
        if tn and tn.get("quiz_styles"):
            base = {k: QUIZ_PATTERN.count(k) for k in dict.fromkeys(QUIZ_PATTERN)}
            # 2026-11-15: a style at the kill floor (<= 0.15) is dropped, not just made rarer
            # (at 0.15 Trivia still came up about once every 11 days).
            if d >= "2026-11-16":   # earlier days stay as they were posted
                alive = {k: c for k, c in base.items() if float(tn["quiz_styles"].get(k, 1.0)) > 0.15}
                base = alive or base
            f = weighted_pattern(base, tn["quiz_styles"], len(QUIZ_PATTERN))[i % len(QUIZ_PATTERN)]
        else:
            f = QUIZ_PATTERN[i % len(QUIZ_PATTERN)]
        kicker, head = pick(QUIZ_TITLES[f], "Q" + d)
        ti = f"{kicker} {head}" if kicker.endswith("?") else f"{kicker}: {head}"
        pid = f"Q:{d}"
        posts.append({"id": pid, "t": "Q", "date": d, "f": f, "qs": take(f), "ti": ti, "kick": kicker, "head": head})
        day.append(pid)
        if d >= XMAS_FROM and d[5:] in XMAS_Q2_DAYS and xmas:
            # 2026-12-06 review: every Christmas pin (lists, plans, verses) sits in the unposted index-1 slot since the
            # noon quiz took over, so the account had no Christmas post at all. These days the noon quiz is a
            # Christmas Finish the Verse (quiz/christmas.txt) with the winning hook. The F cycle is not consumed.
            h2 = QUIZ_TITLES["F"][0][1]
            q2.append({"id": f"Q2:{d}", "t": "Q", "date": d, "f": "F", "qs": take_xmas(), "ti": f"{h2} {XMAS_KICKER}",
                       "kick": XMAS_KICKER, "head": h2, "xmas": True})
        elif d >= QUIZ2_FROM:   # noon quiz: always Finish the Verse (every breakout over 3,000 views was F), same F cycle so no repeats
            k2, h2 = pick(QUIZ_TITLES["F"], "Q2" + d)
            ti2 = f"{k2}: {h2}"
            if d >= Q2_VARIANT_FROM:   # 2026-12-04 review: noon no longer repeats the 16:00 caption word for word
                k2 = Q2_KICKERS[(dt.date.fromisoformat(d) - dt.date.fromisoformat(Q2_VARIANT_FROM)).days % len(Q2_KICKERS)]
                if d >= Q2_KICKERS2_FROM:
                    k2 = (Q2_KICKERS3 if d >= Q2_KICKERS3_FROM else Q2_KICKERS2)[(dt.date.fromisoformat(d) - dt.date.fromisoformat(Q2_KICKERS2_FROM)).days % len(Q2_KICKERS2)]
                if d >= NY_Q2_FROM and d[5:] in NY_Q2_DAYS:
                    k2 = NY_KICKER
                ti2 = f"{h2} {k2}"
            q2.append({"id": f"Q2:{d}", "t": "Q", "date": d, "f": "F", "qs": take("F"), "ti": ti2, "kick": k2, "head": h2})
        else:
            q2.append(None)
    return q2


# ---------------- Red Letter (07:00 video since 2026-11-16): short sayings of Jesus ----------------

def add_redletter(posts, schedule):
    """One saying per day, appended as schedule index 6; sayings cycle in shuffled order without repeats."""
    items = []
    for line in open(os.path.join(HERE, "redletter", "sayings.txt"), encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            ref, words = [x.strip() for x in line.split("|", 1)]
            if words not in bible.display_text(ref):
                raise SystemExit(f"redletter/sayings.txt: {words!r} not in {ref}")
            items.append((bible.label(ref), words))
    rng = random.Random(31); order = []
    while len(order) < len(schedule):
        cyc = list(range(len(items))); rng.shuffle(cyc); order += cyc
    for i, day in enumerate(schedule):
        ref, words = items[order[i]]
        pid = f"R:{(START + dt.timedelta(i)).isoformat()}"
        posts.append({"id": pid, "t": "R", "w": words, "r": ref, "ti": f"\u201c{words[0].upper() + words[1:]}\u201d Jesus, {ref}"})
        day.append(pid)


# ---------------- topic "without looking" quiz (07:00 since 2026-11-18) ----------------

# 2026-12-17: seasonal 07:00 topic quizzes {date: (topic id, label)}
TOPIC_QUIZ_PINS = {"2026-12-25": ("lonely", "a lonely Christmas"), "2027-01-01": ("newyear", "the New Year")}   # 12-21 review: Christmas morning, for people alone on the day


def add_topic_quiz(posts, schedule, Qs, T):
    """Finish the Verse built from the emotional "When You..." topics (the two things that win: the
    "Can you finish all 4 without looking?" challenge and need-based topics). Blank = the verse's checked
    keyword; wrong answers = other keywords from the same topic. Appended as schedule index 7."""
    import re as _re
    word = lambda w, t: _re.search(r"(?<![\w’'])" + _re.escape(w) + r"(?![\w’'])", t, _re.I)
    by_topic = {}
    pins = {tid for tid, _ in TOPIC_QUIZ_PINS.values()}
    for t in library.load_topics():
        if t["id"] not in T or not (T[t["id"]].get("when") or t["id"] in pins):
            continue
        kws = [kw for _, kw, _ in t["verses"] if kw]
        qs = []
        for ref, kw, _ in t["verses"]:
            if not kw:
                continue
            lab = bible.label(ref); disp = bible.display_text(ref)
            hits = list(_re.finditer(r"(?<![\w’'])" + _re.escape(kw) + r"(?![\w’'])", disp))
            if len(hits) != 1 or len(disp.split()) > 40:
                continue
            wrong = []
            for w in kws:
                if " " not in w and w.lower() != kw.lower() and w.lower() not in [x.lower() for x in wrong] and not word(w, disp):
                    wrong.append(w)
            if len(wrong) < 3:
                continue
            wrong = sorted(wrong, key=lambda w: h(lab + w))[:3]
            m = hits[0]
            qid = "FT" + format(h(t["id"] + lab), "x")
            opts, a = quiz._order(qid, kw, wrong)
            Qs[qid] = {"f": "F", "q": disp[:m.start()] + quiz.BLANK + disp[m.end():], "o": opts, "a": a, "r": lab,
                       "p": disp, "hl": kw, "hlpos": m.start()}
            qs.append(qid)
        if len(qs) >= 4:
            by_topic[t["id"]] = qs
    order = sorted((k for k in by_topic if T[k].get("when")), key=lambda k: h("tq" + k))
    rng = random.Random(41)
    pos = {k: 0 for k in by_topic}
    for i, day in enumerate(schedule):
        tid = order[i % len(order)]
        if i and i % len(order) == 0:
            rng.shuffle(order)
        qs = by_topic[tid]
        d = (START + dt.timedelta(i)).isoformat()
        if d in TOPIC_QUIZ_PINS:
            tid = TOPIC_QUIZ_PINS[d][0]; qs = by_topic[tid]
        if d >= DISTINCT_ANSWERS_FROM:
            # 2026-12-03: 1 in 4 topic quizzes had the same answer twice (forgotten / forgotten / forget), which
            # gives the later question away. Take the next questions in the cycle whose answers differ.
            stem = lambda q: Qs[q]["o"][Qs[q]["a"]].lower()[:4]
            ring = [qs[(pos[tid] + j) % len(qs)] for j in range(len(qs))]
            pick, seen = [], set()
            for q in ring:
                if len(pick) < 4 and stem(q) not in seen:
                    pick.append(q); seen.add(stem(q))
            pick += [q for q in ring if q not in pick][:4 - len(pick)]
        else:
            pick = [qs[(pos[tid] + j) % len(qs)] for j in range(4)]
        pos[tid] = (pos[tid] + 4) % len(qs)
        label = TOPIC_QUIZ_PINS[d][1] if d in TOPIC_QUIZ_PINS else " ".join(
            w if w in ("I", "God", "God's", "Jesus", "Christ") else w.lower() for w in T[tid]["when"].split())
        posts.append({"id": f"QT:{d}", "t": "Q", "f": "F", "k": tid, "date": d, "qs": pick,
                      "kick": "Verses for " + label, "head": "Can you finish all 4 without looking?",
                      "ti": f"Can you finish all 4 without looking? Bible verses for {label}"})  # 2026-11-17: lead with the exact winning words
        day.append(f"QT:{d}")


# ---------------- schedule ----------------

def easter(y):
    a = y % 19; b = y // 100; c = y % 100; d = b // 4; e = b % 4; f = (b + 8) // 25; g = (b - f + 1) // 3
    hh = (19 * a + b - d - g + 15) % 30; i = c // 4; k = c % 4; l = (32 + 2 * e + 2 * i - hh - k) % 7
    m = (a + 11 * hh + 22 * l) // 451; month = (hh + l - 7 * m + 114) // 31; day = ((hh + l - 7 * m + 114) % 31) + 1
    return dt.date(y, month, day)

def nth_weekday(y, m, weekday, n):
    d = dt.date(y, m, 1)
    while d.weekday() != weekday:
        d += dt.timedelta(1)
    return d + dt.timedelta(weeks=n - 1)

def pinned_for_year(y):
    """date -> list of (slot, post-id-prefix) for list slot 'A' / single-verse slot 'B'."""
    pins = {}
    def add(d, slot, what):
        pins.setdefault(d, []).append((slot, what))
    e = easter(y)
    add(dt.date(y, 1, 1), "A", "V:newyear"); add(dt.date(y, 1, 1), "B", "S:newyear")
    add(dt.date(y, 1, 2), "A", "C:newyear"); add(dt.date(y, 1, 3), "A", "P:newyear"); add(dt.date(y, 1, 2), "B", "S:newyear")
    add(dt.date(y, 1, 16), "A", "V:winter"); add(dt.date(y, 1, 16), "B", "S:winter"); add(dt.date(y, 2, 6), "A", "C:winter")
    add(dt.date(y, 2, 13), "A", "C:couples"); add(dt.date(y, 2, 14), "A", "V:love"); add(dt.date(y, 2, 14), "B", "S:love")
    ash = e - dt.timedelta(46)
    add(ash, "A", "V:lent"); add(ash, "B", "S:lent"); add(ash + dt.timedelta(4), "A", "C:lent"); add(ash + dt.timedelta(11), "A", "P:lent")
    add(e - dt.timedelta(2), "A", "V:goodfriday"); add(e - dt.timedelta(2), "B", "S:goodfriday"); add(e - dt.timedelta(3), "A", "C:goodfriday")
    add(e - dt.timedelta(1), "B", "S:goodfriday")
    add(e, "A", "V:easter"); add(e, "B", "S:easter"); add(e + dt.timedelta(1), "A", "C:easter"); add(e + dt.timedelta(1), "B", "S:easter")
    add(e - dt.timedelta(7), "A", "P:easter")
    md = nth_weekday(y, 5, 6, 2)
    add(md, "A", "V:mothersday"); add(md, "B", "S:mothersday"); add(md - dt.timedelta(1), "A", "C:mothersday")
    fd = nth_weekday(y, 6, 6, 3)
    add(fd, "A", "V:fathersday"); add(fd, "B", "S:fathersday"); add(fd - dt.timedelta(1), "A", "C:fathersday")
    add(dt.date(y, 8, 9), "A", "V:backtoschool"); add(dt.date(y, 8, 9), "B", "S:backtoschool"); add(dt.date(y, 8, 12), "A", "C:backtoschool")
    add(dt.date(y, 10, 3), "A", "V:harvest"); add(dt.date(y, 10, 3), "B", "S:harvest"); add(dt.date(y, 10, 10), "A", "C:harvest")
    tg = nth_weekday(y, 11, 3, 4)
    add(tg, "A", "V:thanksgiving"); add(tg, "B", "S:thanksgiving"); add(tg - dt.timedelta(3), "A", "C:thanksgiving")
    add(tg - dt.timedelta(1), "B", "S:thanksgiving"); add(tg - dt.timedelta(6), "A", "P:thanksgiving")
    adv = dt.date(y, 11, 27)
    while adv.weekday() != 6:
        adv += dt.timedelta(1)
    add(adv, "A", "V:advent"); add(adv, "B", "S:advent"); add(adv + dt.timedelta(7), "A", "C:advent")
    add(adv + dt.timedelta(14), "B", "S:advent"); add(adv + dt.timedelta(21), "B", "S:advent")
    add(dt.date(y, 12, 19), "A", "P:christmas"); add(dt.date(y, 12, 22), "A", "C:christmas"); add(dt.date(y, 12, 24), "A", "V:christmas")
    for d in (20, 23, 24, 25):
        add(dt.date(y, 12, d), "B", "S:christmas")
    add(dt.date(y, 12, 25), "A", "V:prophecies")
    add(dt.date(y, 12, 30), "A", "V:newbeginnings")
    return pins


def make_schedule(posts, T, hist=()):
    """Each day: [list, list, single verse, list]. The app shows as many slots as the user posts per day.
    Lists (what people bookmark) are 3 of 4 slots. Topics don't repeat within ~5 days."""
    rng = random.Random(42)
    byid = {p["id"]: p for p in posts}
    tops = lambda pid: byid[pid].get("ks") or [byid[pid]["k"]]
    singles = {}
    for p in posts:
        if p["t"] == "S":
            singles.setdefault(p["k"], []).append(p["id"])
    for k in singles:
        rng.shuffle(singles[k])
    seasonal_list = {p["id"] for p in posts if p["t"] in "VCP" and p["k"] in SEASONAL}
    pools = {t: [p["id"] for p in posts if p["t"] == t and p["id"] not in seasonal_list] for t in ("V", "C", "P", "KC", "KV")}
    for t in pools:
        rng.shuffle(pools[t])
    # verse and chapter lists lead (they get the most saves); stacks and plans mixed in
    pattern = ["C", "V", "KC", "V", "C", "P", "V", "C", "KV", "C", "V", "P"]
    cur = {t: 0 for t in pools}
    pat_i = [0]
    general = [k for k in singles if k not in SEASONAL]
    single_order = []
    idx = {k: 0 for k in general}
    for _ in range(40):
        ks = general[:]; rng.shuffle(ks)
        for k in ks:
            if idx[k] < len(singles[k]):
                single_order.append(singles[k][idx[k]]); idx[k] += 1
    s_cur = [0]
    recent = []
    published = load_published()
    block = set()   # list posts already published before the day being scheduled (from NO_REPEAT_FROM)

    def take_list(avoid, pattern=pattern, tw=None, win=12):
        # win: how many eligible posts to compare when tuning prefers better topics (tuning step "topic_window")
        for step in range(len(pattern)):
            typ = pattern[(pat_i[0] + step) % len(pattern)]
            pool = pools[typ]
            found = []
            for look in range(min(max(40, 2 * win) if tw else 25, len(pool))):
                j = (cur[typ] + look) % len(pool)
                if not set(tops(pool[j])) & avoid and pool[j] not in block:
                    found.append(j)
                    if not tw or len(found) >= win:
                        break
            if found:
                # with tuning, take the best-performing topic among the next few eligible posts
                score = lambda jj: sum(tw(k) for k in tops(pool[jj])) / len(tops(pool[jj]))
                j = max(found, key=lambda jj: (score(jj), -found.index(jj))) if tw else found[0]
                pid = pool[j]
                a = cur[typ] % len(pool)
                pool[a], pool[j] = pool[j], pool[a]
                cur[typ] += 1; pat_i[0] += 1
                return pid
        typ = pattern[pat_i[0] % len(pattern)]; pat_i[0] += 1
        pid = pools[typ][cur[typ] % len(pools[typ])]; cur[typ] += 1
        return pid

    promoted = set()

    def take_promoted(avoid, ids):
        """Tuning key "promote": list post ids (proven topics in another format) scheduled first, one a day
        in the 19:00 list slot, skipping any whose topic is too recent. Each runs once; the pool cursor skips it."""
        for pid in ids:
            if pid in byid and pid not in promoted and not set(tops(pid)) & avoid:
                promoted.add(pid)
                typ = byid[pid]["t"]
                if typ in pools and pid in pools[typ]:
                    pool = pools[typ]; j = pool.index(pid)
                    if j >= cur[typ] % len(pool):
                        a = cur[typ] % len(pool)
                        pool[a], pool[j] = pool[j], pool[a]
                        cur[typ] += 1
                return pid
        return None

    def take_single(avoid):
        for look in range(40):
            j = (s_cur[0] + look) % len(single_order)
            pid = single_order[j]
            if byid[pid]["k"] not in avoid:
                a = s_cur[0] % len(single_order)
                single_order[a], single_order[j] = single_order[j], single_order[a]
                s_cur[0] += 1
                return pid
        pid = single_order[s_cur[0] % len(single_order)]; s_cur[0] += 1
        return pid

    pins = {}
    for y in range(START.year, START.year + 5):
        for d, lst in pinned_for_year(y).items():
            pins.setdefault(d, []).extend(lst)
    seasonal_cur = {}
    schedule = []
    for i in range(DAYS):
        d = START + dt.timedelta(i)
        pinned_a = pinned_b = None
        for slot, what in pins.get(d, []):
            if slot == "A" and pinned_a is None and what in byid:
                pinned_a = what
            if slot == "B" and pinned_b is None and what.startswith("S:") and singles.get(what[2:]):
                k = what[2:]; c = seasonal_cur.get(k, 0)
                pinned_b = singles[k][c % len(singles[k])]; seasonal_cur[k] = c + 1
        tn0 = tuning_for(d, hist)
        no_pins = bool(tn0 and tn0.get("no_weekday_pins"))
        if pinned_a is None and not no_pins and d.weekday() == 0 and i % 28 < 7:
            pinned_a = "V:monday" if (i // 28) % 2 == 0 else "C:monday"
        if pinned_a is None and not no_pins and d.weekday() == 6 and i % 42 < 7:
            pinned_a = "V:sunday" if (i // 42) % 2 == 0 else "C:sunday"
        avoid = set(recent)
        ds = d.isoformat()
        block = {p for p, pd in published.items() if pd < ds} if ds >= NO_REPEAT_FROM else set()
        tn = tuning_for(d, hist)
        pat, tw = pattern, None
        win = int(tn.get("topic_window", 12)) if tn else 12
        if tn:
            if tn.get("list_types"):
                base = {k: pattern.count(k) for k in dict.fromkeys(pattern)}
                # 2026-11-21: a list format at the kill floor (<= 0.15) is dropped, like quiz styles
                if d >= dt.date(2026, 11, 22):
                    base = {k: c for k, c in base.items() if float(tn["list_types"].get(k, 1.0)) > 0.15} or base
                pat = weighted_pattern(base, tn["list_types"], len(pattern))
            if tn.get("topics") or tn.get("categories"):
                tws, cws = tn.get("topics", {}), tn.get("categories", {})
                tw = lambda k: float(tws.get(k, 1.0)) * float(cws.get(T[k]["cat"], 1.0))
        day = []
        a = pinned_a or take_list(avoid, pat, tw, win); avoid |= set(tops(a)); day.append(a)
        b = (take_promoted(avoid, tn.get("promote", [])) if tn else None) or take_list(avoid, pat, tw, win)
        avoid |= set(tops(b)); day.append(b)
        c = pinned_b or take_single(avoid); avoid |= {byid[c]["k"]}; day.append(c)
        e = take_list(avoid, pat, tw, win); day.append(e)
        recent = (recent + [t for pid in day for t in tops(pid)])[-24:]
        schedule.append(day)
    return schedule


if __name__ == "__main__":
    build()
