# Buffer channels: who owns what

One Buffer organization ("My organization", `6af36ee396c2cde5badc9174`, free plan: 3 channels, **10 scheduled posts for the whole organization**) holds three channels. Two separate Claude chats post to it. Each chat only touches its own channels.

| Channel | Buffer id | Owner | Content | Queue budget |
|---|---|---|---|---|
| TikTok @scripturesparkapp (main) | `6af36f7962b70b94b0e7bd92` | This repo + nightly task (8:37pm Central) | Quiz and list photo carousels, 5 a day (07:00, 12:00, 16:00, 19:00, 21:00) | at most 6 queued |
| YouTube "Scripture Spark" (Shorts) | `6b105a688541f09ecb20188d` | This repo + nightly task (since 2026-12-02) | 2 Shorts a day (since 12-04): 1 "God is saying to you today" video (morning) and 1 yellow-text line over an open Bible (later in the day). See `youtube/`. Buffer's free plan sends at most 2 YouTube posts per 24 h. The owner also posts Shorts by hand. | at most 2 queued |
| Instagram sctipuresparkapp | `6b0e6a758541f09ecb04b5af` | Product-video chat | Its own product videos (nothing from this repo) | at most 2 queued |

(The second TikTok, @searchscripturespark, was disconnected on 2026-12-02 to make room for YouTube.)

## Rules for both chats
- Never create, edit or delete a post on a channel you don't own. Filter `list_posts` by `channelIds`.
- Analytics: each chat reads only its own channels. The nightly task also reads Instagram (read only) for the owner's report.
- Never push the organization total above 10 scheduled posts. Posting right away (`shareNow`) doesn't use the queue.
- Posting times can overlap across channels.
- Every caption or description points to the app (App Store line or #scripturespark).
