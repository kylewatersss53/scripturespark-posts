# Buffer channels: who owns what

One Buffer organization ("My organization", `6af36ee396c2cde5badc9174`) holds three channels. Two separate Claude chats post to it.
Each chat only touches its own channels.

| Channel | Buffer id | Owner | Content |
|---|---|---|---|
| TikTok @scripturesparkapp (main) | `6af36f7962b70b94b0e7bd92` | This repo + the nightly task (8:37pm Central) | Quiz and list photo carousels, 5 a day (07:00, 12:00, 16:00, 19:00, 21:00 Central) |
| Instagram sctipuresparkapp | `6b0e6a758541f09ecb04b5af` | Product-video chat | Its own product videos (nothing from this repo) |
| TikTok @searchscripturespark | `6b0e6a868541f09ecb04b60a` | Product-video chat | Its own product videos (nothing from this repo) |

## Rules for both chats
- Never create, edit or delete a post on a channel you don't own. Filter `list_posts` by `channelIds`.
- Analytics: each chat reads only its own channels (`list_posts` with `channelIds`).
- Queue budget: the free plan allows **10 scheduled posts for the whole organization** (shown as an org limit; if Buffer turns out to count it per channel, raise the budgets). The main TikTok keeps **at most 6** queued (tonight's 21:00 plus tomorrow's 5). The product-video chat may keep **at most 4** queued across Instagram and the second TikTok. Neither pushes the total above 10.
- Posting times can overlap across channels. A time taken on another channel doesn't block yours.
- Don't post the same video or carousel on two TikTok accounts. TikTok holds back duplicate content.
- Both chats end every caption with the App Store line so every view points to the app.
