# syntax=docker/dockerfile:1.7
#
# The lecture render image: Manim Community, TeX Live, the site's fonts, and
# an offline Kokoro text-to-speech voice. Build it from the repository root:
#
#   docker build -t stats-lectures:1 lectures
#
# The base image publishes a native linux/arm64 variant, so renders on Apple
# silicon never run under emulation. Every download is pinned by checksum, so
# the image is reproducible.

FROM manimcommunity/manim:v0.21.0

USER root

RUN apt-get update \
 && apt-get install -y --no-install-recommends unzip fontconfig ffmpeg webp \
 && rm -rf /var/lib/apt/lists/*

# Fonts ---------------------------------------------------------------------
# The site sets prose in Source Serif 4, labels in Inter, and code in
# JetBrains Mono. Static TTF cuts, because Pango picks weights from named
# instances more reliably than from variable axes.

ADD --checksum=sha256:9883fdd4a49d4fb66bd8177ba6625ef9a64aa45899767dde3d36aa425756b11e \
    https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip /tmp/inter.zip
ADD --checksum=sha256:549fdb8f9a682bd06944298621404969f6de77c2e422ff3b8244a1dcd6a0c425 \
    https://github.com/adobe-fonts/source-serif/releases/download/4.005R/source-serif-4.005_Desktop.zip /tmp/serif.zip
ADD --checksum=sha256:6f6376c6ed2960ea8a963cd7387ec9d76e3f629125bc33d1fdcd7eb7012f7bbf \
    https://github.com/JetBrains/JetBrainsMono/releases/download/v2.304/JetBrainsMono-2.304.zip /tmp/mono.zip

RUN set -eux; \
    dest=/usr/share/fonts/truetype/stats; mkdir -p "$dest"; \
    cd /tmp; \
    unzip -j -o inter.zip 'extras/ttf/Inter-Regular.ttf' 'extras/ttf/Inter-Italic.ttf' \
      'extras/ttf/Inter-Medium.ttf' 'extras/ttf/Inter-SemiBold.ttf' 'extras/ttf/Inter-Bold.ttf' -d "$dest"; \
    unzip -j -o serif.zip 'source-serif-4.005_Desktop/TTF/SourceSerif4-Regular.ttf' \
      'source-serif-4.005_Desktop/TTF/SourceSerif4-It.ttf' \
      'source-serif-4.005_Desktop/TTF/SourceSerif4-Semibold.ttf' \
      'source-serif-4.005_Desktop/TTF/SourceSerif4-SemiboldIt.ttf' \
      'source-serif-4.005_Desktop/TTF/SourceSerif4-Bold.ttf' \
      'source-serif-4.005_Desktop/TTF/SourceSerif4Display-Regular.ttf' \
      'source-serif-4.005_Desktop/TTF/SourceSerif4Display-It.ttf' \
      'source-serif-4.005_Desktop/TTF/SourceSerif4Display-Semibold.ttf' -d "$dest"; \
    unzip -j -o mono.zip 'fonts/ttf/JetBrainsMono-Regular.ttf' 'fonts/ttf/JetBrainsMono-Medium.ttf' \
      'fonts/ttf/JetBrainsMono-Bold.ttf' -d "$dest"; \
    rm -f inter.zip serif.zip mono.zip; \
    fc-cache -f; \
    fc-list | grep -q 'Source Serif 4'; fc-list | grep -q 'Inter'; fc-list | grep -q 'JetBrains Mono'

# Text to speech ------------------------------------------------------------
# Kokoro-82M through ONNX Runtime: a natural voice that runs on the CPU with
# no network access. espeakng-loader ships its own espeak-ng for phonemes.

RUN /opt/venv/bin/pip install --no-cache-dir kokoro-onnx==0.4.7 onnxruntime==1.30.0

ADD --checksum=sha256:7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5 \
    https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx /opt/kokoro/kokoro-v1.0.onnx
ADD --checksum=sha256:bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d \
    https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin /opt/kokoro/voices-v1.0.bin

RUN chmod 0644 /opt/kokoro/* \
 && /opt/venv/bin/python -c "import kokoro_onnx, onnxruntime; print('kokoro-onnx ok', onnxruntime.__version__)"

ENV KOKORO_MODEL=/opt/kokoro/kokoro-v1.0.onnx \
    KOKORO_VOICES=/opt/kokoro/voices-v1.0.bin \
    PYTHONDONTWRITEBYTECODE=1 \
    OMP_NUM_THREADS=4

# The repository is mounted at /work; the kit is importable from there.
ENV PYTHONPATH=/work/lectures
WORKDIR /work

USER manimuser
