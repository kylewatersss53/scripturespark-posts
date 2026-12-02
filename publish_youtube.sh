#!/usr/bin/env bash
# Render the YouTube Shorts from START for DAYS days and force-push them to the `youtube` branch.
# Video URLs: https://raw.githubusercontent.com/kylewatersss53/scripturespark-posts/youtube/<key>/video.mp4
# Videos already published are kept exactly as they are (they may be queued in Buffer).
set -euo pipefail
cd "$(dirname "$0")"
START="${1:-$(TZ=America/Chicago date +%F)}"; DAYS="${2:-2}"
REPO="https://github.com/kylewatersss53/scripturespark-posts"
prev=$(mktemp -d)
git clone -q --depth 1 -b youtube "$REPO" "$prev" 2>/dev/null || echo "no published YouTube site yet; rendering everything"
# keep yesterday too, so a post queued yesterday can still fetch its video
FROM=$(python3 -c "import datetime as d,sys; print(d.date.fromisoformat('$START') - d.timedelta(1))")
python3 youtube/shorts.py build yt_site "$FROM" "$((DAYS + 1))" "$prev"
rm -rf "$prev"
tmp=$(mktemp -d); cp -r yt_site/. "$tmp"/
cd "$tmp"; git init -q -b youtube; git add -A
git -c user.name="Scripture Spark Bot" -c user.email="bot@scripturespark.app" commit -qm "YouTube Shorts from $START for $DAYS days"
git push -qf "$REPO" youtube:youtube
echo "pushed youtube $START +$DAYS days"
