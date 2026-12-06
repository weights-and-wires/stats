# Lectures

Each chapter has one narrated manim video lecture per teaching tier (school,
undergrad, postgrad). The site plays the video on the chapter page and shows
captions. Each section's final frame is a student slide, with the section's
narration as its notes: the set of slides everyone sees. The teacher slides
are authored decks in `content/slides/`, described in `docs/SLIDES.md`, and
only teachers see them. A deck slide can name a section of the video, and
the presenter plays that section on request.

This directory holds the pipeline:

| Path | Contents |
|---|---|
| `Dockerfile` | The render image: Manim Community 0.21, TeX Live, the site's fonts, and the Kokoro text-to-speech model. |
| `kit/` | The shared Python package every scene imports: theme, slides, narration, building blocks, and plots. |
| `scenes/<slug>/<tier>.py` | One `Lecture` scene per chapter and tier. |
| `build.py` | Renders, cuts slides, writes captions, uploads, and writes the manifest. |
| `AUTHORING.md` | How to write a scene. Read it before you write one. |

Each published lecture has a manifest at
`content/lectures/<slug>/<tier>.json`, which is committed.

## Requirements

- Docker Desktop, running. Start it with `open -a Docker`.
- Python 3.10 or later on the host. `build.py` uses only the standard library.
- To publish: the `cf` CLI, signed in to the Cloudflare account, and `curl`.

Renders run inside the image, so you don't need LaTeX, manim, or ffmpeg on
the host. The image is built for the host's architecture (native `arm64` on
Apple silicon).

## Build the image

`build.py` builds the image the first time it needs it and tags it with a hash
of the `Dockerfile`, so editing the `Dockerfile` triggers a rebuild. To build
it by hand, run the following command:

```bash
docker build -t stats-lectures:dev lectures
```

## Render a lecture

To render one lecture at 1080p without publishing it, run the following
command from the repository root:

```bash
python3 lectures/build.py 11-sampling-distributions/undergrad
```

The output lands in `lectures/.build/<slug>/<tier>/<version>/dist/`:
`lecture.mp4`, `poster.webp`, `captions.vtt`, and `slides/NN-<id>.webp`.

A target is `<slug>/<tier>`, or `<slug>` for every tier that has a scene. The
build takes the following options:

| Option | Effect |
|---|---|
| `--all` | Every scene under `lectures/scenes/`. |
| `--quality {h,l}` | `h` renders 1920x1080 at 30 fps (the default); `l` renders 854x480 at 15 fps for previews. |
| `--jobs N` | Renders `N` targets at once. Each render uses about one core for drawing plus encoder threads; 4 suits a 12-core machine. |
| `--upload` | Publishes to R2 and writes the manifest. Needs `--quality h`. |
| `--force` | Rebuilds even if the version is already built or published. |
| `--frames` | Renders only each slide's final frame, for a fast layout check. |
| `--only ID,ID` | Renders only the named slides; the rest are skipped. |

`--frames` and `--only` make previews; you can't combine them with `--upload`.

## Publish

To render and publish, run the following command:

```bash
python3 lectures/build.py 11-sampling-distributions --upload --jobs 3
```

For each target, the build does the following:

1. Computes the `version`: 12 hex digits of a SHA-256 over the scene, every
   file in `kit/`, the `Dockerfile`, the render quality, the build's
   `PIPELINE` constant, and the chapter front matter the cards show.
2. Skips the target if its manifest already has that version. Pass `--force`
   to override.
3. Renders the scene in the image with `--save_sections`, and checks that the
   last second of every section is still and matches the saved slide.
4. Encodes the web video (H.264 High, yuv420p, AAC 128 kb/s, a keyframe every
   2 seconds, `+faststart`), converts the slides to WebP at quality 90, and
   writes WebVTT captions from the narration timings.
5. Uploads every file under `lectures/<slug>/<tier>/<version>/` in the `stats`
   bucket with its content type, then checks that each public URL returns 200
   with the right content type and size.
6. Writes `content/lectures/<slug>/<tier>.json`.

Keys are content-hashed and never overwritten with different content, so a new
version never breaks a page that still points at the old one. The build never
deletes objects. The public base URL is `https://stats-media.ifkash.dev`.

The bucket's CORS rule allows only `http://localhost:5173`,
`http://127.0.0.1:5173`, `http://localhost:8000`, and
`https://stats.dotslasha.me`. On any other origin, such as a dev server on
another port, the lectures don't load and the page reports that the video
didn't load. stats.ifkash.dev doesn't rely on that rule: it sets `STATS_MEDIA_URL=/media/`, the backend rewrites each manifest's `https://stats-media.ifkash.dev/` to `/media/`, and Caddy proxies `/media/*` to the bucket behind the same sign-in.

Uploads don't set a `Cache-Control` header, because `cf r2 objects put` has
no flag for it. The zone's default edge cache gives videos and images
`max-age=14400`, and captions (`.vtt`) get no `Cache-Control` header. Because
every key contains the version, a long `public, max-age=31536000, immutable`
lifetime is safe for all lecture files; to set one, add a response-header
rule for `stats-media.ifkash.dev` in Cloudflare.

Only local builds write to the bucket. The Runpod scripts in `pod/` render but
never pass `--upload`.

The build exits with a non-zero status if any target fails, and it reports
every failure before it exits.

## The manifest

The manifest has the following shape:

```json
{
  "slug": "11-sampling-distributions",
  "tier": "undergrad",
  "title": "Sampling distributions",
  "version": "3f9c2a1b7d0e",
  "base_url": "https://stats-media.ifkash.dev/lectures/11-sampling-distributions/undergrad/3f9c2a1b7d0e/",
  "video": { "src": "lecture.mp4", "duration": 412.3, "width": 1920, "height": 1080, "poster": "poster.webp" },
  "captions": "captions.vtt",
  "sections": [
    { "id": "sample-mean", "title": "The exact law of the sample mean",
      "start": 31.2, "end": 88.0, "slide": "slides/02-sample-mean.webp",
      "notes": "Narration for this section.", "book_section": "s-the-exact-distribution-of-the-sample-mean" }
  ]
}
```

Paths inside the manifest are relative to `base_url`. Sections are contiguous:
the first starts at 0 and the last ends at `video.duration`. `book_section` is
present only when the slide names one.

## Add a lecture

1. Write `lectures/scenes/<slug>/<tier>.py`, following `AUTHORING.md`.
2. Check the layout with `--frames`, and fix every warning.
3. Watch the densest slides with `--quality l --only ...`.
4. Publish with `--upload`, and commit the scene and the manifest.

## Caches

`lectures/.cache/tts/` holds synthesised narration, keyed by a hash of the
voice settings and the spoken text, so a re-render only synthesises sentences
that changed. `lectures/.build/` holds renders. Both are ignored by git, and
you can delete either at any time.

## Troubleshooting

- **`The Docker daemon is not running`**: start Docker Desktop and wait until
  `docker info` succeeds.
- **`Slide 'ID' leaves the safe area`**: a mobject sits outside the frame's
  safe margins. The message names it and its extent. Use `self.place()`, or
  make the content smaller.
- **`matches 2 sentences of this narration`**: a `t.wait_until()` fragment is
  ambiguous. Use a longer fragment.
- **`book_section ids not found`**: the id doesn't match a `##` heading of the
  tier's core or deep file. The message lists the valid ids.
- **`is still moving in its last second`**: something animates at the end of
  a section, usually an updater added outside the kit. End the slide on a
  still frame.
- **A render fails with a LaTeX error**: the build log
  (`lectures/.build/.../build.log`) holds the full message. In `kit.prose`,
  escape `%`, `&`, and `#`.
