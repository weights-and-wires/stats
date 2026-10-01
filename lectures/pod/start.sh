#!/usr/bin/env bash
# The pod's entry point, passed as its start command after the bootstrap
# below writes it (the repo is not on the pod yet at first boot):
#   POD_SSH_KEY_B64  base64 of the private key mochi accepts (env var)
set -uo pipefail
mkdir -p /root/.ssh /workspace/public
echo "$POD_SSH_KEY_B64" | base64 -d > /root/.ssh/id_pod; chmod 600 /root/.ssh/id_pod
(cd /workspace/public && nohup python3 -m http.server 8000 >/dev/null 2>&1 &)
echo "booting $(date -u)" > /workspace/public/STATUS.md
command -v git >/dev/null || { apt-get update && apt-get install -y --no-install-recommends git openssh-client; }
cd /workspace
bash /workspace/stats/lectures/pod/loop.sh >> /workspace/loop.log 2>&1
sleep infinity
