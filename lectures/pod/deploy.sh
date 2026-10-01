#!/usr/bin/env bash
# Deploys origin/main to mochi when main has moved past the last deployed
# commit: backs up the data dir first, then pulls, rebuilds, and checks health.
# PDFs are not rebuilt here (no Chrome); the PDFs already on the VM stay.
set -euo pipefail
REPO=/workspace/stats; HOST=anany@vm.dotslasha.me; KEY=/root/.ssh/id_pod; RDIR=docs/deployments/stats
SHA=$(git -C $REPO rev-parse origin/main)
LAST=$(cat /workspace/deployed-sha 2>/dev/null || git -C $REPO rev-parse 1a90e02)
[ "$SHA" = "$LAST" ] && exit 0
# Only deploy once main contains course-v3 work (the merge).
git -C $REPO merge-base --is-ancestor 1a90e02 "$SHA" || exit 0
[ "$(git -C $REPO rev-list --count 1a90e02.."$SHA")" -gt 0 ] || exit 0
echo "=== deploying $SHA at $(date -u +%FT%TZ)"
SSH="ssh -i $KEY -o StrictHostKeyChecking=accept-new $HOST"
$SSH "set -e; cd ~/$RDIR; tar czf ~/stats-data-backup-\$(date +%Y%m%d-%H%M%S).tgz data; ls -la ~/stats-data-backup-*.tgz | tail -3"
$SSH "set -e; cd ~/$RDIR; git fetch --prune origin; git checkout main; git reset --hard $SHA; mkdir -p book data
  GIT_SHA=$SHA docker compose build
  docker compose run --rm --no-deps --user root --entrypoint chown stats -R 10001:10001 /app/data
  GIT_SHA=$SHA docker compose up -d
  docker builder prune -f --filter until=72h >/dev/null 2>&1 || true"
for _ in $(seq 1 60); do
  got=$($SSH "docker exec stats python -c \"import urllib.request,json;print(json.load(urllib.request.urlopen('http://127.0.0.1:8000/api/health'))['commit'])\"" 2>/dev/null || true)
  if [ "$got" = "$SHA" ]; then echo "live at $SHA"; echo "$SHA" > /workspace/deployed-sha; exit 0; fi
  sleep 5
done
echo "health check did not report $SHA"; exit 1
