#!/usr/bin/env python3
"""Renders lectures, cuts them into slides, and publishes them.

Usage:

    python3 lectures/build.py 11-sampling-distributions/undergrad
    python3 lectures/build.py 11-sampling-distributions --quality h --upload
    python3 lectures/build.py --all --jobs 4 --upload
    python3 lectures/build.py 11-sampling-distributions/school --frames
    python3 lectures/build.py 11-sampling-distributions/school --only sample-mean,standard-error

A target is `<slug>/<tier>`, or `<slug>` for every tier that has a scene.

For each target the build:

1. Computes a content-hash `version` from the scene, the kit, the image
   recipe, and the chapter front matter the lecture shows.
2. Skips the target if its manifest (with `--upload`) or its local build
   (without) already has that version, unless you pass `--force`.
3. Renders the scene in the lecture image with `--save_sections`.
4. Inside the image: re-encodes the video for the web (H.264 High, AAC,
   `+faststart`, a keyframe every two seconds), checks that every section
   ends on a still frame and that the kit's saved frame matches the video,
   converts each slide's final frame to WebP, and writes WebVTT captions.
5. With `--upload`: puts every file under
   `lectures/<slug>/<tier>/<version>/` in the R2 bucket, checks each public
   URL, and writes `content/lectures/<slug>/<tier>.json`.

The build exits with a non-zero status if any target fails.

Only the Python standard library is needed on the host, plus Docker and,
for uploads, the `cf` CLI and `curl`.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SCENES = HERE / "scenes"
KIT = HERE / "kit"
BUILD = HERE / ".build"
MANIFESTS = REPO / "content" / "lectures"
CHAPTERS = REPO / "content" / "chapters"

TIERS = ("school", "undergrad", "postgrad", "advanced")
# An extra lecture's tier and the tiers whose pages its `book_section` ids may
# name. An `advanced` lecture follows the undergraduate pages and reaches into
# the postgraduate ones.
EXTRA_TIERS = {"advanced": ("undergrad", "postgrad")}
BUCKET = "stats"
PUBLIC_BASE = "https://stats-media.ifkash.dev"
KEY_PREFIX = "lectures"

# Bump when the build's outputs change for the same scene and kit (encoder
# settings, slide format, caption format). It feeds the version hash.
PIPELINE = "2"

QUALITY = {
    # flag: (manim args, fps, width, height)
    "h": (["-qh", "--fps", "30"], 30, 1920, 1080),
    "l": (["-ql"], 15, 854, 480),
}

CONTENT_TYPES = {
    ".mp4": "video/mp4",
    ".webp": "image/webp",
    ".vtt": "text/vtt; charset=utf-8",
    ".json": "application/json",
}

# Inside the container the repository is mounted here. With LECTURE_NATIVE=1
# (a host that already has the image's toolchain, such as a Runpod pod set up
# by lectures/pod/setup.sh), commands run directly and paths stay as they are.
NATIVE = os.environ.get("LECTURE_NATIVE") == "1"
WORK = str(REPO) if NATIVE else "/work"


class BuildError(RuntimeError):
    pass


def log(target: str, message: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {target}: {message}", flush=True)


# Reader section ids ---------------------------------------------------------
# Ports of `slugify` and `sections` in frontend/src/lib/outline.ts (mirrored
# in backend/app/curriculum.py). They must agree character for character.

_SLUG_STRIP = re.compile(r"[`*_$\\]")
_SLUG_JOIN = re.compile(r"[^a-z0-9]+")
_SLUG_TRIM = re.compile(r"^-+|-+$")
_CODE_SPAN = re.compile(r"```[\s\S]*?```")
_H2 = re.compile(r"^## ([^\r\n  ]+?)\s*$")


def slugify(text: str) -> str:
    text = _SLUG_STRIP.sub("", text.lower())
    return _SLUG_TRIM.sub("", _SLUG_JOIN.sub("-", text))


def section_ids(markdown: str) -> list[str]:
    ids = []
    for line in _CODE_SPAN.sub("", markdown).split("\n"):
        match = _H2.match(line)
        if match:
            ids.append(f"s-{slugify(match.group(1))}")
    return ids


def reader_sections(slug: str, tier: str) -> set[str]:
    """Every `##` section id on the tier's core and deep pages."""
    ids: set[str] = set()
    tiers = EXTRA_TIERS.get(tier, (tier,))
    paths = [p for t in tiers for p in (CHAPTERS / slug / f"{t}.md", CHAPTERS / slug / "deep" / f"{t}.md")]
    for path in paths:
        if path.exists():
            ids.update(section_ids(path.read_text(encoding="utf-8")))
    return ids


# Targets and versions --------------------------------------------------------


class Target:
    def __init__(self, slug: str, tier: str):
        self.slug = slug
        self.tier = tier
        self.scene = SCENES / slug / f"{tier}.py"
        self.name = f"{slug}/{tier}"

    @property
    def manifest(self) -> Path:
        return MANIFESTS / self.slug / f"{self.tier}.json"

    def key_prefix(self, version: str) -> str:
        return f"{KEY_PREFIX}/{self.slug}/{self.tier}/{version}"


def resolve_targets(names: list[str], everything: bool) -> list[Target]:
    targets: list[Target] = []
    if everything:
        for scene in sorted(SCENES.glob("*/*.py")):
            if scene.stem in TIERS:
                targets.append(Target(scene.parent.name, scene.stem))
        return targets
    for name in names:
        name = name.strip("/")
        if "/" in name:
            slug, tier = name.split("/", 1)
            if tier not in TIERS:
                raise BuildError(f"{name}: the tier must be one of {', '.join(TIERS)}.")
            target = Target(slug, tier)
            if not target.scene.exists():
                raise BuildError(f"{name}: no scene at {target.scene.relative_to(REPO)}.")
            targets.append(target)
        else:
            found = [Target(name, t) for t in TIERS if (SCENES / name / f"{t}.py").exists()]
            if not found:
                raise BuildError(f"{name}: no scenes under {(SCENES / name).relative_to(REPO)}.")
            targets.extend(found)
    return targets


def _front_matter(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return match.group(1) if match else ""


def _chapter_fields(slug: str) -> dict:
    """The chapter's title, question, part, and leads_to (no YAML needed)."""
    out = {}
    for line in _front_matter(CHAPTERS / slug / "chapter.md").splitlines():
        m = re.match(r"^(title|question|part|leads_to):\s*(.*)$", line)
        if m:
            value = m.group(2).strip()
            if len(value) >= 2 and value[0] == value[-1] == '"':
                value = value[1:-1]
            out[m.group(1)] = value
    return out


def _levels(slug: str) -> tuple[str, ...]:
    """The tiers a chapter is written at: its `levels`, or every tier without one."""
    text = _front_matter(CHAPTERS / slug / "chapter.md")
    inline = re.search(r"^levels:\s*\[(.*?)\]\s*$", text, re.M)
    if inline:
        return tuple(item.strip().strip("'\"") for item in inline.group(1).split(",") if item.strip())
    block = re.search(r"^levels:\s*\n((?:\s+-\s*.+\n?)+)", text, re.M)
    if block:
        return tuple(re.findall(r"-\s*['\"]?([a-z]+)", block.group(1)))
    return ("school", "undergrad", "postgrad", "research")


def version_of(target: Target, quality: str) -> str:
    """A 12-hex-digit hash of everything that decides what the video shows."""
    h = hashlib.sha256()
    h.update(f"pipeline={PIPELINE}\nquality={quality}\n".encode())
    for path in sorted(KIT.rglob("*.py")) + [HERE / "Dockerfile", target.scene]:
        h.update(f"--- {path.relative_to(HERE)}\n".encode())
        h.update(path.read_bytes())
    # The title card and closing card show chapter front matter, including
    # the next chapter's title.
    # That is the next chapter written at this tier, as `kit.next_chapter`
    # picks it. A directory name sorts in book order as it is.
    slugs = sorted(p.name for p in CHAPTERS.iterdir() if (p / "chapter.md").exists())
    shown = [target.slug]
    i = slugs.index(target.slug)
    tier = EXTRA_TIERS.get(target.tier, (target.tier,))[0]
    later = [slug for slug in slugs[i + 1 :] if tier in _levels(slug)]
    if later:
        shown.append(later[0])
    for slug in shown:
        h.update(json.dumps(_chapter_fields(slug), sort_keys=True).encode())
    return h.hexdigest()[:12]


# Docker ----------------------------------------------------------------------


def image_tag() -> str:
    digest = hashlib.sha256((HERE / "Dockerfile").read_bytes()).hexdigest()[:10]
    return f"stats-lectures:{digest}"


def ensure_image() -> str:
    if NATIVE:
        return "native"
    if shutil.which("docker") is None:
        raise BuildError("docker is not on PATH. Install Docker Desktop.")
    if subprocess.run(["docker", "info"], capture_output=True).returncode != 0:
        raise BuildError("The Docker daemon is not running. Start it with `open -a Docker` and retry.")
    tag = image_tag()
    if subprocess.run(["docker", "image", "inspect", tag], capture_output=True).returncode != 0:
        print(f"Building the lecture image {tag} (first run only) ...", flush=True)
        result = subprocess.run(["docker", "build", "--platform", "linux/arm64" if _arm() else "linux/amd64",
                                 "-t", tag, str(HERE)])
        if result.returncode != 0:
            raise BuildError("docker build failed.")
    return tag


def _arm() -> bool:
    import platform

    return platform.machine().lower() in ("arm64", "aarch64")


def docker_run(tag: str, args: list[str], env: dict[str, str], log_path: Path) -> None:
    if NATIVE:
        cmd = list(args)
        run_env = {**os.environ, "PYTHONPATH": str(HERE), **env}
    else:
        cmd = ["docker", "run", "--rm", "-v", f"{REPO}:{WORK}", "-w", WORK]
        for k, v in env.items():
            cmd += ["-e", f"{k}={v}"]
        cmd += [tag, *args]
        run_env = None
    with log_path.open("a") as fh:
        fh.write("$ " + " ".join(cmd) + "\n")
        fh.flush()
        result = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, cwd=REPO, env=run_env)
    if result.returncode != 0:
        tail = log_path.read_text(errors="replace").splitlines()[-40:]
        raise BuildError(f"{' '.join(args[:2])} failed (exit {result.returncode}). Last lines of {log_path}:\n" +
                         "\n".join(tail))


def in_container(path: Path) -> str:
    return f"{WORK}/{path.relative_to(REPO).as_posix()}"


# The build -------------------------------------------------------------------


def build_target(target: Target, opts: argparse.Namespace, tag: str) -> dict:
    version = version_of(target, opts.quality)
    preview = opts.frames or bool(opts.only)
    if opts.upload and not opts.force and target.manifest.exists():
        try:
            current = json.loads(target.manifest.read_text())
        except json.JSONDecodeError:
            current = {}
        if current.get("version") == version:
            log(target.name, f"up to date (version {version}); skipped")
            return {"target": target.name, "version": version, "skipped": True}
    work = BUILD / target.slug / target.tier / (version if not preview else f"{version}-preview")
    dist = work / "dist"
    done = work / "done.json"
    if done.exists() and not opts.force and not preview:
        log(target.name, f"local build {version} already complete")
        result = json.loads(done.read_text())
    else:
        if work.exists():
            shutil.rmtree(work)
        (work / "render").mkdir(parents=True)
        log_path = work / "build.log"
        manim_args, fps, width, height = QUALITY[opts.quality]
        env = {
            "LECTURE_OUT": in_container(work / "render"),
            "LECTURE_LAYOUT": "warn" if preview else "strict",
        }
        if opts.only:
            env["LECTURE_ONLY"] = opts.only
        # Forward remote-TTS opt-in into the container. The JSON config under
        # lectures/.cache/ is already visible via the repo mount; these env
        # vars cover the KOKORO_REMOTE_URL form of the same hook.
        for key, val in os.environ.items():
            if key.startswith("KOKORO_REMOTE") or key == "LECTURE_TTS_CACHE":
                env[key] = val
        args = ["manim", "render", *manim_args, "--disable_caching", "--media_dir", in_container(work / "media")]
        if opts.frames:
            args.append("--dry_run")
        else:
            args.append("--save_sections")
        args += [in_container(target.scene), "Lecture"]
        log(target.name, f"rendering version {version} at {height}p ({'frames only' if opts.frames else 'video'})")
        t0 = time.time()
        docker_run(tag, args, env, log_path)
        render_seconds = time.time() - t0
        log(target.name, f"rendered in {render_seconds:.0f} s; post-processing")
        t1 = time.time()
        docker_run(
            tag,
            ["python", in_container(Path(__file__)), "--_postprocess", in_container(work),
             "--_fps", str(fps), "--_mode", "frames" if opts.frames else "video"],
            {},
            log_path,
        )
        result = json.loads((work / "result.json").read_text())
        result["render_seconds"] = round(render_seconds, 1)
        result["post_seconds"] = round(time.time() - t1, 1)
        result["version"] = version
        # Every book_section must be a real `##` section of the tier.
        known = reader_sections(target.slug, target.tier)
        bad = [s["book_section"] for s in result["sections"] if s.get("book_section") and s["book_section"] not in known]
        if bad:
            raise BuildError(
                f"book_section ids not found in {target.tier}.md or deep/{target.tier}.md: {', '.join(bad)}. "
                f"Known ids: {', '.join(sorted(known))}"
            )
        for w in result.get("warnings", []):
            log(target.name, f"warning: {w}")
        if not preview:
            done.write_text(json.dumps(result, indent=2))
    if preview:
        log(target.name, f"preview frames in {(dist / 'slides').relative_to(REPO)}")
        if not opts.frames:
            log(target.name, f"preview video {(dist / 'lecture.mp4').relative_to(REPO)}")
        return {"target": target.name, "version": version, "preview": True, **result}
    duration = result["duration"]
    if result.get("render_seconds"):
        log(target.name, f"{duration / 60:.1f} min of video; {result['render_seconds'] / max(duration / 60, 1e-6):.0f} s "
                         "of render per minute")
    if opts.upload:
        if opts.quality != "h":
            raise BuildError("--upload needs --quality h; low quality is for previews only.")
        upload(target, version, dist)
        write_manifest(target, version, result)
        log(target.name, f"published {PUBLIC_BASE}/{target.key_prefix(version)}/ and wrote "
                         f"{target.manifest.relative_to(REPO)}")
    else:
        log(target.name, f"built {dist.relative_to(REPO)} (not uploaded; pass --upload to publish)")
    return {"target": target.name, "version": version, **result}


def upload(target: Target, version: str, dist: Path) -> None:
    if shutil.which("cf") is None:
        raise BuildError("The `cf` CLI is not on PATH; it is needed for --upload.")
    files = sorted(p for p in dist.rglob("*") if p.is_file())
    # The video last, so a partial upload never leaves a video without slides.
    files.sort(key=lambda p: p.suffix == ".mp4")
    prefix = target.key_prefix(version)
    with tempfile.TemporaryDirectory() as scratch:
        for path in files:
            rel = path.relative_to(dist).as_posix()
            ctype = CONTENT_TYPES.get(path.suffix)
            if ctype is None:
                raise BuildError(f"No content type for {rel}.")
            size = path.stat().st_size
            if size > 300 * 1024 * 1024:
                raise BuildError(f"{rel} is {size / 1e6:.0f} MB; R2 puts through cf are limited to 300 MB.")
            key = f"{prefix}/{rel}"
            for attempt in range(3):
                # Run from a scratch directory so cf leaves no state in the repo.
                res = subprocess.run(
                    ["cf", "r2", "objects", "put", key, "--bucket-name", BUCKET, "--file", str(path),
                     "--content-type", ctype, "--quiet"],
                    capture_output=True, text=True, cwd=scratch,
                )
                if res.returncode == 0:
                    break
                time.sleep(2 * (attempt + 1))
            else:
                raise BuildError(f"Upload of {key} failed:\n{res.stdout}\n{res.stderr}")
        log(target.name, f"uploaded {len(files)} files; checking public URLs")
        checks = []
        for path in files:
            rel = path.relative_to(dist).as_posix()
            url = f"{PUBLIC_BASE}/{prefix}/{rel}"
            checks.append((url, CONTENT_TYPES[path.suffix].split(";")[0], path.stat().st_size))
        check_urls(checks)


def check_urls(checks: list[tuple[str, str, int]]) -> None:
    """Checks one lecture's public URLs at the same time.

    Failures are reported in list order, so the error is the one a one-by-one
    loop would have raised first.
    """
    if not checks:
        return
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(checks)) as pool:
        futures = [pool.submit(check_url, url, ctype, size) for url, ctype, size in checks]
        for fut in futures:
            fut.result()


def check_url(url: str, ctype: str, size: int) -> None:
    for attempt in range(4):
        res = subprocess.run(["curl", "-sSI", "--max-time", "30", url], capture_output=True, text=True)
        head = res.stdout.lower()
        status = re.search(r"^http/\S+ (\d+)", head, re.M)
        if status and status.group(1) == "200":
            got_type = re.search(r"^content-type:\s*([^\r\n;]+)", head, re.M)
            got_len = re.search(r"^content-length:\s*(\d+)", head, re.M)
            if not got_type or got_type.group(1).strip() != ctype:
                raise BuildError(f"{url} has content type {got_type.group(1) if got_type else 'none'}, expected {ctype}.")
            if got_len and int(got_len.group(1)) != size:
                raise BuildError(f"{url} is {got_len.group(1)} bytes, expected {size}.")
            return
        time.sleep(2 * (attempt + 1))
    raise BuildError(f"{url} did not return 200:\n{res.stdout}{res.stderr}")


def write_manifest(target: Target, version: str, result: dict) -> None:
    sections = []
    for s in result["sections"]:
        entry = {
            "id": s["id"],
            "title": s["title"],
            "start": s["start"],
            "end": s["end"],
            "slide": s["slide"],
            "notes": s["notes"],
        }
        if s.get("book_section"):
            entry["book_section"] = s["book_section"]
        sections.append(entry)
    manifest = {
        "slug": target.slug,
        "tier": target.tier,
        "title": result["title"],
        "version": version,
        "base_url": f"{PUBLIC_BASE}/{target.key_prefix(version)}/",
        "video": {
            "src": "lecture.mp4",
            "duration": result["duration"],
            "width": result["width"],
            "height": result["height"],
            "poster": "poster.webp",
        },
        "captions": "captions.vtt",
        "sections": sections,
    }
    target.manifest.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.manifest.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(target.manifest)


# Post-processing (runs inside the image) -------------------------------------


def _vtt_time(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def _frame_at(video: Path, t: float, width: int, height: int):
    import numpy as np

    out = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", f"{max(t, 0):.4f}", "-i", str(video), "-frames:v", "1",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True,
    ).stdout
    if len(out) != width * height * 3:
        raise BuildError(f"Could not read a frame of {video.name} at {t:.3f} s.")
    return np.frombuffer(out, dtype=np.uint8).reshape(height, width, 3).astype(np.int16)


def contact_sheet(frames: list[Path], out: Path, cols: int = 3, width: int = 640) -> None:
    """Tiles the slide frames into one image, for a quick visual review."""
    from PIL import Image, ImageDraw

    thumbs = []
    for f in frames:
        im = Image.open(f).convert("RGB")
        thumbs.append(im.resize((width, round(im.height * width / im.width)), Image.LANCZOS))
    h = thumbs[0].height
    rows = -(-len(thumbs) // cols)
    gap = 12
    sheet = Image.new("RGB", (cols * width + (cols + 1) * gap, rows * (h + 28) + (rows + 1) * gap), (220, 216, 206))
    draw = ImageDraw.Draw(sheet)
    for i, (f, im) in enumerate(zip(frames, thumbs)):
        x = gap + (i % cols) * (width + gap)
        y = gap + (i // cols) * (h + 28 + gap)
        draw.text((x, y), f.stem, fill=(28, 27, 24))
        sheet.paste(im, (x, y + 22))
    sheet.save(out)


def _moving_blocks(a, b, block: int = 8, threshold: float = 12.0) -> int:
    """Counts 8x8 blocks whose mean brightness differs by more than 12 levels.

    Averaging over blocks cancels the codec's keyframe noise (a few levels)
    but keeps real motion, which moves whole glyphs and shapes.
    """
    import numpy as np

    h, w = a.shape[0] // block * block, a.shape[1] // block * block

    def pool(x):
        return x[:h, :w].mean(axis=2).reshape(h // block, block, w // block, block).mean(axis=(1, 3))

    return int((np.abs(pool(a) - pool(b)) > threshold).sum())


def postprocess(work: Path, fps: int, mode: str) -> None:
    """Turns a render into web assets. Runs inside the lecture image."""
    import numpy as np
    from PIL import Image

    meta = json.loads((work / "render" / "meta.json").read_text())
    dist = work / "dist"
    (dist / "slides").mkdir(parents=True, exist_ok=True)
    width, height = meta["width"], meta["height"]
    warnings: list[str] = []
    for s in meta["sections"]:
        warnings.extend(s.get("warnings", []))
    if not meta["sections"]:
        raise BuildError("The scene made no slides; call self.slide(...) at least once.")

    # Slides: the kit's lossless final frame of each section, as WebP.
    slides = []
    for s in meta["sections"]:
        png = work / "render" / s["frame"]
        name = f"slides/{s['index']:02d}-{s['id']}.webp"
        img = Image.open(png).convert("RGB")
        if img.size != (width, height):
            raise BuildError(f"{png.name} is {img.size}, expected {width}x{height}.")
        img.save(dist / name, "WEBP", quality=90, method=6)
        slides.append(name)
    Image.open(work / "render" / meta["sections"][0]["frame"]).convert("RGB").save(
        dist / "poster.webp", "WEBP", quality=90, method=6
    )
    contact_sheet([work / "render" / s["frame"] for s in meta["sections"]], work / "contact.png")

    sections = []
    if mode == "frames":
        for s, slide in zip(meta["sections"], slides):
            sections.append({**_section_fields(s), "start": round(s["start"], 3), "end": round(s["end"], 3),
                             "slide": slide})
        _write_result(work, meta, sections, meta["duration"], warnings)
        return

    videos = list((work / "media" / "videos").rglob("Lecture.mp4"))
    if len(videos) != 1:
        raise BuildError(f"Expected one Lecture.mp4 in the render, found {len(videos)}.")
    source = videos[0]
    index_files = list(source.parent.glob("sections/Lecture.json"))
    if not index_files:
        raise BuildError("No sections index; the render needs --save_sections.")
    index = json.loads(index_files[0].read_text())

    # Section boundaries in the full video, from manim's own section files.
    # With --only, skipped sections have no video file and no frames.
    partial = bool(meta.get("only"))
    names = [e["name"] for e in index]
    ids = [s["id"] for s in meta["sections"]]
    expected = [i for i in ids if not partial or i in meta["only"]]
    if names != expected:
        raise BuildError(
            "Manim's sections do not match the kit's slides. Play nothing before the first "
            f"self.slide() and never call next_section() yourself.\nmanim: {names}\nkit:   {expected}"
        )
    by_name = {e["name"]: int(e["nb_frames"]) for e in index}
    frames = [by_name.get(i, 0) for i in ids]
    total = sum(frames)
    duration = total / fps
    cursor = 0
    for s, n, slide in zip(meta["sections"], frames, slides):
        start, end = cursor / fps, (cursor + n) / fps
        cursor += n
        if not partial and (abs(start - s["start"]) > 1.5 / fps or abs(end - s["end"]) > 1.5 / fps):
            raise BuildError(
                f"Section {s['id']!r}: video says {start:.3f}-{end:.3f} s, the kit recorded "
                f"{s['start']:.3f}-{s['end']:.3f} s."
            )
        sections.append({**_section_fields(s), "start": round(start, 3), "end": round(end, 3), "slide": slide})

    # The settled-frame rule, checked on the video itself: the last second of
    # every section is still, and the kit's saved slide is that frame.
    for s, sec, n in zip(meta["sections"], sections, frames):
        if n == 0:
            continue
        end = sec["end"]
        last = _frame_at(source, end - 1.5 / fps, width, height)
        earlier = _frame_at(source, end - 1.0 + 0.5 / fps, width, height)
        moving = _moving_blocks(last, earlier)
        if moving > 2:
            raise BuildError(
                f"Section {s['id']!r} is still moving in its last second ({moving} changed 8x8 blocks). "
                "End every section on a still frame."
            )
        png = np.asarray(Image.open(work / "render" / s["frame"]).convert("RGB")).astype(np.int16)
        # Chroma subsampling blurs text edges a little, hence the higher bar.
        drift = _moving_blocks(last, png, threshold=24)
        if drift > 2:
            raise BuildError(
                f"Section {s['id']!r}: the saved slide differs from the video's final frame "
                f"({drift} changed 8x8 blocks)."
            )
        sec["_check"] = {"moving": moving, "drift": drift}

    # Web encode: H.264 High, yuv420p, AAC at -16 LUFS, a keyframe every 2 s so seeking
    # to a section start is quick, moov atom first.
    out = dist / "lecture.mp4"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(source),
         "-map", "0:v:0", "-map", "0:a:0",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-tune", "animation",
         "-profile:v", "high", "-level", "4.1", "-pix_fmt", "yuv420p",
         "-g", str(2 * fps), "-keyint_min", str(fps), "-sc_threshold", "0",
         "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
         # Speech loudness for the web (EBU R128 style), then pad the audio to
         # the video's length.
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,apad",
         "-t", f"{duration:.3f}",
         "-movflags", "+faststart", str(out)],
        check=True,
    )
    probe = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height",
         "-show_entries", "format=duration", "-of", "json", str(out)],
        capture_output=True, check=True, text=True).stdout)
    kinds = {st["codec_type"]: st for st in probe["streams"]}
    if "video" not in kinds or "audio" not in kinds:
        raise BuildError("The encoded video lacks a video or an audio stream.")
    if abs(float(probe["format"]["duration"]) - duration) > 0.25:
        raise BuildError(f"Encoded duration {probe['format']['duration']} s, expected {duration:.3f} s.")

    # Captions. In a partial preview, skipped sections have no video, so each
    # kept section's cues shift back to where that section starts in the video.
    lines = ["WEBVTT", ""]
    n = 0
    for s, sec, frames_in in zip(meta["sections"], sections, frames):
        if frames_in == 0:
            continue
        shift = s["start"] - sec["start"]
        for cue in s["cues"]:
            n += 1
            start, end = cue["start"] - shift, min(cue["end"] - shift, duration)
            lines += [str(n), f"{_vtt_time(start)} --> {_vtt_time(end)}", cue["text"], ""]
    (dist / "captions.vtt").write_text("\n".join(lines), encoding="utf-8")
    _write_result(work, meta, sections, duration, warnings)


def _section_fields(s: dict) -> dict:
    return {
        "id": s["id"],
        "title": s["title"],
        "notes": " ".join(s["notes"]),
        "book_section": s.get("book_section"),
    }


def _write_result(work: Path, meta: dict, sections: list[dict], duration: float, warnings: list[str]) -> None:
    result = {
        "title": meta["title"],
        "duration": round(duration, 3),
        "width": meta["width"],
        "height": meta["height"],
        "tts": meta.get("tts"),
        "sections": sections,
        "warnings": warnings,
    }
    (work / "result.json").write_text(json.dumps(result, indent=2, ensure_ascii=False))


# CLI -------------------------------------------------------------------------


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("targets", nargs="*", help="`<slug>/<tier>` or `<slug>`")
    parser.add_argument("--all", action="store_true", help="every scene under lectures/scenes")
    parser.add_argument("--quality", choices=sorted(QUALITY), default="h", help="h: 1080p30 (default); l: 480p15")
    parser.add_argument("--jobs", type=int, default=1, help="targets to render at once (default 1)")
    parser.add_argument("--upload", action="store_true", help="publish to R2 and write the manifest")
    parser.add_argument("--force", action="store_true", help="rebuild even if the version is current")
    parser.add_argument("--frames", action="store_true",
                        help="render only each slide's final frame (fast layout check; no video)")
    parser.add_argument("--only", default="", help="comma-separated slide ids to render; the rest are skipped")
    parser.add_argument("--_postprocess", help=argparse.SUPPRESS)
    parser.add_argument("--_fps", type=int, help=argparse.SUPPRESS)
    parser.add_argument("--_mode", default="video", help=argparse.SUPPRESS)
    opts = parser.parse_args(argv)

    if opts._postprocess:
        try:
            postprocess(Path(opts._postprocess), opts._fps, opts._mode)
        except BuildError as err:
            print(f"error: {err}", file=sys.stderr)
            return 1
        return 0

    if (opts.frames or opts.only) and opts.upload:
        parser.error("--frames and --only make previews; they cannot be combined with --upload.")
    try:
        targets = resolve_targets(opts.targets, opts.all)
        if not targets:
            parser.error("name at least one target, or pass --all.")
        tag = ensure_image()
    except BuildError as err:
        print(f"error: {err}", file=sys.stderr)
        return 1

    failures: list[tuple[str, str]] = []
    results: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, opts.jobs)) as pool:
        futures = {pool.submit(build_target, t, opts, tag): t for t in targets}
        for fut in concurrent.futures.as_completed(futures):
            t = futures[fut]
            try:
                results.append(fut.result())
            except Exception as err:  # report every target, then fail
                failures.append((t.name, str(err)))
                log(t.name, f"FAILED: {err}")
    print()
    for r in sorted(results, key=lambda r: r["target"]):
        state = "skipped" if r.get("skipped") else ("preview" if r.get("preview") else "ok")
        extra = ""
        if "duration" in r:
            extra = f"  {r['duration'] / 60:.1f} min"
            if r.get("render_seconds"):
                extra += f"  render {r['render_seconds']:.0f} s"
        print(f"  {state:8} {r['target']}  {r['version']}{extra}")
    for name, err in failures:
        print(f"  FAILED   {name}: {err.splitlines()[0]}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
