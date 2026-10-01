#!/usr/bin/env bash
# Installs the lecture toolchain (the same pieces as lectures/Dockerfile) on a
# Runpod pod that runs as root on Ubuntu, so build.py can run with
# LECTURE_NATIVE=1. Safe to re-run; finished steps are skipped.
set -euxo pipefail
export DEBIAN_FRONTEND=noninteractive
# The stamp lives on the container disk, which a pod reset wipes along with
# the apt packages; the venv and the model files on /workspace are reused.
STAMP=/root/.setup-done-2
[ -f "$STAMP" ] && exit 0

apt-get update
apt-get install -y --no-install-recommends git openssh-client curl unzip fontconfig ffmpeg webp \
  build-essential pkg-config libcairo2-dev libpango1.0-dev python3-dev python3-venv \
  rsync texlive texlive-xetex texlive-latex-extra texlive-fonts-extra texlive-science texlive-pictures dvisvgm

dest=/usr/share/fonts/truetype/stats; mkdir -p "$dest"; cd /tmp
curl -fsSL -o inter.zip https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip
curl -fsSL -o serif.zip https://github.com/adobe-fonts/source-serif/releases/download/4.005R/source-serif-4.005_Desktop.zip
curl -fsSL -o mono.zip https://github.com/JetBrains/JetBrainsMono/releases/download/v2.304/JetBrainsMono-2.304.zip
unzip -j -o inter.zip 'extras/ttf/Inter-Regular.ttf' 'extras/ttf/Inter-Italic.ttf' \
  'extras/ttf/Inter-Medium.ttf' 'extras/ttf/Inter-SemiBold.ttf' 'extras/ttf/Inter-Bold.ttf' -d "$dest"
unzip -j -o serif.zip 'source-serif-4.005_Desktop/TTF/SourceSerif4-Regular.ttf' \
  'source-serif-4.005_Desktop/TTF/SourceSerif4-It.ttf' \
  'source-serif-4.005_Desktop/TTF/SourceSerif4-Semibold.ttf' \
  'source-serif-4.005_Desktop/TTF/SourceSerif4-SemiboldIt.ttf' \
  'source-serif-4.005_Desktop/TTF/SourceSerif4-Bold.ttf' \
  'source-serif-4.005_Desktop/TTF/SourceSerif4Display-Regular.ttf' \
  'source-serif-4.005_Desktop/TTF/SourceSerif4Display-It.ttf' \
  'source-serif-4.005_Desktop/TTF/SourceSerif4Display-Semibold.ttf' -d "$dest"
unzip -j -o mono.zip 'fonts/ttf/JetBrainsMono-Regular.ttf' 'fonts/ttf/JetBrainsMono-Medium.ttf' \
  'fonts/ttf/JetBrainsMono-Bold.ttf' -d "$dest"
fc-cache -f

[ -x /workspace/venv/bin/python ] || python3 -m venv /workspace/venv || { python3 -m pip install virtualenv && python3 -m virtualenv /workspace/venv; }
/workspace/venv/bin/pip install --upgrade pip
/workspace/venv/bin/pip install manim==0.21.0 kokoro-onnx==0.4.7 onnxruntime==1.30.0 boto3

mkdir -p /workspace/kokoro
curl -fsSL -o /workspace/kokoro/kokoro-v1.0.onnx \
  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -fsSL -o /workspace/kokoro/voices-v1.0.bin \
  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
echo "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5  /workspace/kokoro/kokoro-v1.0.onnx" | sha256sum -c
echo "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d  /workspace/kokoro/voices-v1.0.bin" | sha256sum -c
/workspace/venv/bin/python -c "import manim, kokoro_onnx; print('toolchain ok')"
touch "$STAMP"
