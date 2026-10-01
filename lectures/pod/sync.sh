#!/usr/bin/env bash
# Brings /workspace/stats up to date with GitHub through mochi's clone: the
# pod has no GitHub credentials, but mochi does. Read-only on mochi's side
# except for a `git fetch`.
set -euo pipefail
HOST=anany@vm.dotslasha.me; KEY=/root/.ssh/id_pod; RDIR=docs/deployments/stats; REPO=/workspace/stats
export GIT_SSH_COMMAND="ssh -i $KEY -o StrictHostKeyChecking=accept-new"
$GIT_SSH_COMMAND $HOST "cd ~/$RDIR && git fetch -q --prune origin"
[ -d $REPO/.git ] || git init -q $REPO
cd $REPO
git remote get-url mochi >/dev/null 2>&1 || git remote add mochi "$HOST:$RDIR"
git fetch -q --prune mochi '+refs/remotes/origin/*:refs/remotes/origin/*'
git checkout -q -B course-v3 origin/course-v3
git reset -q --hard origin/course-v3
