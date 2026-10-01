#!/usr/bin/env bash
# The pod's work loop. Every 10 minutes it syncs course-v3 (through mochi; see
# sync.sh), renders every lecture whose version is not built yet (into
# /workspace/stats/lectures/.build, the pod volume), and writes a status report
# to /workspace/public, which the pod serves on port 8000.
# It also deploys `main` to mochi once each time `main` advances.
#
# Control files, read from course-v3 each pass:
#   lectures/pod/UPLOAD  present: also pass --upload (needs R2 keys in env)
#   lectures/pod/STOP    present: exit the loop
set -uo pipefail
REPO=/workspace/stats
export LECTURE_NATIVE=1 PATH=/workspace/venv/bin:$PATH OMP_NUM_THREADS=4 \
  KOKORO_MODEL=/workspace/kokoro/kokoro-v1.0.onnx KOKORO_VOICES=/workspace/kokoro/voices-v1.0.bin
JOBS="${LECTURE_JOBS:-4}"
cd "$REPO"
# Refresh the status page every two minutes, also while a render runs.
( while true; do bash /workspace/stats/lectures/pod/report.sh "-" "-" >/dev/null 2>&1; sleep 120; done ) &
while true; do
  bash /workspace/sync.sh > /workspace/sync.log 2>&1 || echo "sync failed"
  cp lectures/pod/sync.sh /workspace/sync.sh 2>/dev/null || true
  [ -f lectures/pod/STOP ] && { echo "STOP found"; exit 0; }
  bash lectures/pod/setup.sh >> /workspace/setup.log 2>&1 || { echo "setup failed"; }
  extra=""; [ -f lectures/pod/UPLOAD ] && extra="--upload"
  start=$(date -u +%FT%TZ)
  python lectures/build.py --all --quality h --jobs "$JOBS" $extra > /workspace/render.log 2>&1
  rc=$?
  bash lectures/pod/report.sh "$start" "$rc" || true
  bash lectures/pod/deploy.sh >> /workspace/deploy.log 2>&1 || true
  sleep 600
done
