#!/usr/bin/env bash
# Writes render status to /workspace/public, served read-only on port 8000
# (https://<pod id>-8000.proxy.runpod.net/STATUS.md). Logs only, no secrets.
set -euo pipefail
REPO=/workspace/stats; ST=/workspace/public
mkdir -p "$ST"; cd "$ST"
{
  echo "pass started $1, exit $2, course-v3 at $(git -C $REPO rev-parse --short HEAD), now $(date -u +%FT%TZ)"
  echo; echo "## done builds"
  find $REPO/lectures/.build -name done.json | sed "s|$REPO/lectures/.build/||" | sort
  echo; echo "## disk"; df -h /workspace | tail -1
} > STATUS.md
tail -200 /workspace/render.log > render-tail.log 2>/dev/null || true
grep -h -A30 "BuildError\|Traceback\|failed" /workspace/render.log | tail -300 > errors.log 2>/dev/null || true
tail -100 /workspace/setup.log > setup-tail.log 2>/dev/null || true
tail -100 /workspace/deploy.log > deploy-tail.log 2>/dev/null || true
tail -50 /workspace/sync.log > sync-tail.log 2>/dev/null || true
for f in $(find $REPO/lectures/.build -name build.log -newer /workspace/.setup-done 2>/dev/null); do
  n=$(echo "$f" | sed "s|$REPO/lectures/.build/||; s|/|_|g"); mkdir -p logs; tail -80 "$f" > "logs/$n"
done
