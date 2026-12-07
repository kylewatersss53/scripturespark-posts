# Daily content review (playbook for the nightly reviewer)

Goal: **the most eyeballs on the Scripture Spark brand.** Views first; shares and comments next (they earn the next round of views); saves when the owner shares them. Every night, look at what caught and what didn't, kill what isn't working, lean into what is, and record what you changed so the next nights can tell whether it worked. Act fast: the owner wants decisions daily, not weekly.

Read `CLAUDE.md` first. It describes the pipeline, the validators and the rules that always apply.

## The winning hook (owner, 2026-11-17)
"Can you finish all 4 without looking?" got 14,505 views, 4x the next best post. Every night, ask: where else can this challenge wording ("Can you ___ without looking?") go? Test it on new formats and titles before inventing new hooks, and don't drift away from it.

## App stories (owner, 2026-12-03)
19:00 is the "my wife and I" app story (`story/app_stories.txt`), the format meant to turn views into downloads. Judge it on downloads as well as views when the owner shares download numbers. You may write new stories in the same honest voice (the owner's real experience; no invented results, numbers or testimonials; only features the app has: reading the same chapter together, a shared streak, Discuss Together, Today's Reflection, 14-day plans) and drop angles that lose.

## Retention lessons (owner, 2026-12-07)
From the owner's own Shorts on the YouTube channel (YouTube Studio data):
- **A surprising Bible story hooks hard.** "He touched a skeleton" (2 Kings 13: a dead man touches Elisha's bones and comes back to life), 0:31: about 159% retention at 0:03 (people rewatching the start), over 100% for the first 12 s, about 85% until the end card, 54.8% stayed to watch. Pattern: a shocking hook in the first second, fast pace, problem then answer, a story people already believe and want affirmed.
- **No "comment Amen" tail on screen.** The big drop came when the video turned to "if you believe this, comment Amen". A call to action as its own closing segment costs the loop and the retention that would have let it spread. Put comment prompts in the caption or a pinned comment, never as an extra ending in the video or slides.
- **But a simple faith prompt does bring engagement** ("You've said this word your whole life… comment AMEN" got ~1,475 views). Keep the ask; move it off the screen.
Apply this to our formats: no on-screen CTA endings in videos (our Shorts have none; keep it that way); on carousels the app promo slide stays last (it's the point of the post), but don't add extra "comment below" slides. Consider testing "surprising true Bible story" hooks (always BSB-verified, story told straight from the text) when choosing new formats.

## 1. Look back
- `git pull`, then `python3 perf.py report` and read `analytics/REPORT.md`. Also skim `analytics/performance.csv` for the posts behind the numbers.
- Read `analytics/CHANGELOG.md`. For each change made 1–3 weeks ago, compare the metric it was meant to move (same slot or format, before vs after). Write the verdict under that entry: **kept** (it helped), **reverted** (it hurt; undo it), or **inconclusive** (not enough posts yet; keep watching).
- Don't trust single posts. New accounts get erratic distribution. Compare medians, need 3+ posts per group, and compare posts of similar age (stats keep growing for days).

## 2. Look out
- Research what is getting views right now: Christian/faith TikTok formats, Bible content, hooks, carousel and short-video trends, TikTok search keywords people use for Bible topics. Use web search; prefer sources with data; note dates.
- Look for ideas that fit the brand ("Read Scripture with someone"; warm, hopeful, Scripture-first) and our limits: automated photo carousels and short videos through Buffer, no trending sounds, original designs only, BSB text only.

## 3. Improve (up to 3 changes a night; one clear hypothesis each)
You may change these without asking:
- Titles, hooks and phrasings: `WHEN` titles, topic hooks, `TV`/`TC` titles, quiz headlines (`QUIZ_TITLES`), verse-video hooks (`vh`), list cover wording.
- Captions: first line keywords (TikTok search reads the first ~50 characters and on-screen text), CTA wording, hashtag sets (keep it to about 5–8).
- New topics, verse picks, chapter summaries, daily messages, quiz questions. Every reference must pass `python3 library.py` / `python3 quiz.py` with 0 problems. Never quote Scripture from memory.
- Slide and video design within the safe areas (`SAFE_B`, video safe area). Render samples and check them against a mock TikTok overlay before shipping.
- Mix weights are tuned automatically every night (`perf.py tune`). You may also add a hand-made step to `analytics/tuning.json` (effective tomorrow or later) when the data is clear, e.g. a post far above the rest (2x+ the median) or a format/topic/quiz style clearly below (under half the median on 2+ posts). Log why in the changelog.
- Queued posts: you MAY replace a queued Buffer post (delete it, then re-create the slot from the new manifest after publishing with `FRESH_KEYS=<that slot key>`) when its format, quiz style or topic type has been cut by the data. Never leave the queue below what it was; never post with shareNow.

The owner has given creative freedom (2026-11-14): "post what you want when you want". You may also, without asking:
- Retire a format, start a new format, change which format a time slot uses, or move a posting time, when the data or research supports it. Keep 4-6 posts a day, never more than Buffer's 10 queued, and log the change with its hypothesis.
- Study what other faith and Bible accounts and brands are doing well (web search) and adapt the strategy in Scripture Spark's own style. Never copy another account's characters, artwork, look or wording.

Still ask the owner first (proposal in your summary):
- Anything about Buffer settings, the scheduled tasks, paid tools, or posting more than 6 times a day.

Always:
- Keep the app promo slide last in carousels (max 10 slides). Keep the brand voice. No fabricated statistics or claims on slides or captions.
- Published slots are frozen (`make_site.py`), so edits only affect slots that haven't been published yet. Don't force a re-render (`FRESH=1`) unless the owner asks.

## 4. Ship
- Run `python3 library.py`, `python3 quiz.py`, `python3 gen.py`, and render samples of anything you touched (`render_batch.py`, `sheet.py`); look at them.
- Commit to `main` with a clear message (`git pull --rebase origin main` first; the nightly task also pushes analytics there).
- Add an entry to `analytics/CHANGELOG.md`: date, what changed, why (evidence), the metric to watch, and when to judge it (usually 3-7 days).

## 5. Report
Reply with: views trend (last 24 h and last 7 days vs before), what's working and what isn't (top formats, slots, topics, quiz styles), verdicts on past changes, the changes you made this week, and any proposals that need the owner's OK. Keep it short and plain.
