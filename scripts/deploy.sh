#!/usr/bin/env bash
# Deploys the current branch to the VM.
#
#   ./scripts/deploy.sh
#
# The VM holds its own clone at ~/docs/deployments/stats and authenticates to
# GitHub with its own key, so a deploy is a push here, a fast-forward pull
# there, and a rebuild. Nothing is copied over the SSH connection.
#
# Every chapter is baked into the image. The one piece of state is ./data on
# the VM, the SQLite database of accounts and lesson plans, which is ignored by
# git, so the reset below leaves it alone. The container runs as uid 10001, so
# the script hands the directory to that uid before the new container starts.
# Sign-in settings live in ./.env on the VM; see compose.yaml.
#
# The PDF editions are the one thing built here rather than on the VM, because
# printing them needs Chrome and the VM has neither the disk nor the memory to
# spare. The build skips itself when no chapter or layout file has changed.
# Set STATS_SKIP_BOOK=1 to deploy without touching the PDFs already there.

set -euo pipefail

HOST="${STATS_HOST:-anany@vm.dotslasha.me}"
KEY="${STATS_SSH_KEY:-$HOME/.ssh/id_ed25519_kh}"
REMOTE_DIR="${STATS_REMOTE_DIR:-docs/deployments/stats}"
BRANCH="$(git rev-parse --abbrev-ref HEAD)"
SHA="$(git rev-parse HEAD)"

if ! git diff --quiet || ! git diff --cached --quiet; then
  echo "Warning: the working directory has changes that will not be deployed." >&2
fi

ROOT="$(git rev-parse --show-toplevel)"
if [ "${STATS_SKIP_BOOK:-0}" != "1" ]; then
  echo "Building the PDF editions"
  node "$ROOT/frontend/scripts/build-book.mjs"
fi

echo "Pushing ${SHA:0:12} on $BRANCH"
git push origin "$BRANCH"

echo "Pulling and rebuilding on $HOST"
ssh -i "$KEY" "$HOST" "
  set -e
  cd ~/$REMOTE_DIR
  git fetch --prune origin
  git checkout $BRANCH
  git reset --hard $SHA
  mkdir -p book
" 2>&1 | tail -20

if [ "${STATS_SKIP_BOOK:-0}" != "1" ]; then
  echo "Copying the PDF editions"
  rsync -az --delete --exclude .build -e "ssh -i $KEY" "$ROOT/book/" "$HOST:$REMOTE_DIR/book/"
fi

ssh -i "$KEY" "$HOST" "
  set -e
  cd ~/$REMOTE_DIR
  GIT_SHA=$SHA docker compose build
  mkdir -p data
  docker compose run --rm --no-deps --user root --entrypoint chown stats -R 10001:10001 /app/data
  GIT_SHA=$SHA docker compose up -d
" 2>&1 | tail -20

# The VM's disk runs close to full, and each rebuild leaves a couple of
# gigabytes of build cache behind. Keep the recent layers and drop the rest.
ssh -i "$KEY" "$HOST" "docker builder prune -f --filter until=72h >/dev/null 2>&1 || true"

echo "Waiting for the health check to report $SHA"
for _ in $(seq 1 60); do
  reported="$(ssh -i "$KEY" "$HOST" \
    "docker exec stats python -c \"import urllib.request,json;print(json.load(urllib.request.urlopen('http://127.0.0.1:8000/api/health'))['commit'])\" 2>/dev/null" \
    || true)"
  if [ "$reported" = "$SHA" ]; then
    editions="$(ssh -i "$KEY" "$HOST" \
      "docker exec stats python -c \"import urllib.request,json;print(json.load(urllib.request.urlopen('http://127.0.0.1:8000/api/health'))['book'])\"" \
      || echo 0)"
    echo "Live at ${SHA:0:12} on https://stats.dotslasha.me, with $editions PDF editions"
    exit 0
  fi
  sleep 5
done

echo "The site did not report $SHA within five minutes. Check the container logs:" >&2
echo "  ssh -i $KEY $HOST 'cd ~/$REMOTE_DIR && docker compose logs --tail 60'" >&2
exit 1
