# Statistics

Statistics from a table of numbers to the research frontier. Most chapters are
written at four levels: once for a class 12 student, once for an
undergraduate, once for a postgraduate, and once for someone choosing a
research problem. Some topics are dedicated to particular levels, such as
index numbers at school or conformal prediction at research, and are written
only for those.

Read one level straight through and you have read a whole book at that level,
with the dedicated topics that belong to it. Stay on one chapter and climb,
and you meet the same idea up to four times, each time with the scaffolding
the level below had to leave out. Nothing on the way up tells you the level
below was wrong: a lower tier omits conditions, it never states a different
result.

## The four tiers

| Tier | Reader | Follows | What it gives |
|---|---|---|---|
| School | Class 12, Indian schooling | A class 12 statistics syllabus | The idea in plain words, the formulas, one worked example with numbers |
| Undergraduate | First proper course | Wackerly, Weiss | The derivation, the assumptions, and what breaks when they fail |
| Postgraduate | Mathematical statistics sequence | Casella and Berger, Marden | The theorem, the proof idea, and the framework it sits in |
| Research | PhD and beyond | The literature, with links | What is open, how to think about it, and where it turns up in machine learning |

The research tier serves two readers at once. One wants to do theoretical
statistics, so every chapter says what a good question in the area looks like
and what technique the proofs use. One wants to do machine learning research,
so every chapter names the classical object and the object it became, with
papers.

The school, undergraduate, and postgraduate tiers also end with problems,
modelled on the exams and textbooks of each level and written fresh for this
site. Classwork is solved in full. Homework keeps its hint, its answer, and
its working hidden until you ask for each one. The practice pool holds about
twenty more per tier, shown five at a time, with choice and numerical answers
checked on the page.

Each tier can also have a **Going deeper** part after the core text: fuller
derivations, more worked examples, counterexamples, and further reading. It
appears in the web book only. Each of the school, undergraduate, and
postgraduate tiers has a narrated lecture video, with captions, and two sets of
slides: student slides, the lecture's frames, which everyone sees, and teacher
slides, an authored deck with speaker notes, which only teachers see.

## What is in here

| Path | Contents |
|---|---|
| `content/chapters/` | One directory per chapter, each holding a shared opening and a tier file for each level it is written at, and most holding a `problems.yaml` of classwork, homework, and practice problems and a `deep/` directory of "Going deeper" files. |
| `content/lectures/` | One manifest per lecture, `SLUG/TIER.json`, naming the video, captions, and slides in the media bucket. |
| `content/slides/` | One authored slide deck per chapter and level, `SLUG/TIER.md`, in the format `docs/SLIDES.md` describes. These are the teacher slides. |
| `lectures/` | The manim pipeline that renders, captions, and uploads the lectures. |
| `backend/` | FastAPI: the contents, one chapter, search, lectures, and the teaching API. Sign-in and lesson plans live in one SQLite file. |
| `backend/tests/` | The backend's tests, run with `pytest`. |
| `frontend/` | React and Vite: the reader, the tier switch, and thirteen interactive demos. |
| `frontend/src/demos/` | The demos, the shared plotting kit, and the numerics behind them. |
| `docs/` | The content contract, the curriculum, the narrative thread, the chapter briefs, and the research notes. |
| `frontend/src/book/` | The print layout for the PDF editions of the book. |
| `scripts/` | Content validation, link checking, the book's data dump, and the deploy script. |

## The curriculum

**Part 1 — Reading data.** What statistics answers, summarising one variable,
correlation, fitting a line.

**Part 2 — The language of uncertainty.** Probability as a measure,
conditioning and Bayes, random variables, expectation and moments.

**Part 3 — Distributions and limits.** The standard families, several
variables at once, sampling distributions, large samples.

**Part 4 — Estimation.** What makes an estimator good, likelihood, sufficiency
and data reduction, confidence intervals, the Bayesian account.

**Part 5 — Testing.** Hypothesis tests, optimal tests, counts and categories,
many tests at once.

**Part 6 — Models.** The linear model, generalised linear models, resampling
and rank methods.

**Part 7 — Statistics at scale.** Model selection and regularisation, causal
questions, data in time, statistics inside language models.

[The full list, with the question each chapter answers](docs/CURRICULUM.md).

## The thread

The chapters only read as one book if each one inherits the question the
chapter before it left open. Every chapter carries a `builds_on` line and a
`leads_to` line, which render above and below the body on every tier, and the
two sides of each handover are written together in
[docs/THREAD.md](docs/THREAD.md). `scripts/check_content.py` refuses a chapter
that breaks the thread.

## Run it locally

You need Python 3.12 or later and Node 20 or later.

1. Install and start the backend:

   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -r backend/requirements.txt
   .venv/bin/uvicorn backend.app.main:app --reload --port 8000
   ```

2. In another terminal, start the frontend:

   ```bash
   cd frontend && npm install && npm run dev
   ```

Open `http://localhost:5173`. The Vite dev server proxies `/api` to the
backend, and the PDF editions come through it too, at `/api/book/FILE`. Reading needs no sign-in: the book is public, and a reader's tier and
place in the book live in their own browser's local storage.

Sign-in uses the deployed OAuth2-proxy bridge at
`https://auth.dotslasha.me/oauth2/start`. It delegates authentication to the
central Authelia service at `https://auth.ifkash.dev`, then returns the browser
to the exact validated current stats URL. Caddy's existing `(sso)` import
authenticates requests through that bridge and supplies `X-Auth-Request-User`.
The app accepts identity only from Caddy's trusted `Remote-User` header
together with a private `X-SSO-Proxy` secret. Caddy removes all three
identity/proxy headers supplied by browsers before importing `(sso)`, then
maps the trusted `X-Auth-Request-User` to `Remote-User` and injects the proxy
secret before forwarding to `stats:8000`.

For local development, public reading still works without an identity
provider. To exercise protected teaching APIs, run behind the authenticated
reverse-proxy path; there is no local password or development login.

The SSO bridge supplies a username, not the course application's role claims.
Protected accounts must therefore already exist in the course database, and
their stored role and user ID remain authoritative. The app does not create a
user or infer a role from the header. Provision each bridge identity with a
unique username matching the existing course account. A new identity without
a unique matching account remains unauthorized until it is safely provisioned.

The tracked [`Caddyfile.snippet`](Caddyfile.snippet) protects private API and
course routes with the deployed Caddy `(sso)` import; public reading routes
stay public. Append it to the deployed Caddyfile. The stats app's `.env`
sets `STATS_SSO_PROXY_SECRET` to the same value Caddy already uses for
`SSO_PROXY_SECRET`. The app and Caddy must share this unpredictable secret.
Keep the stats container reachable only through the trusted proxy network.

Sign-out clears the OAuth2-proxy session through its `/oauth2/sign_out`
endpoint. The available deployment details do not establish a supported
central Authelia logout endpoint or a safe chained return URL, so this does
not end the central Authelia session; the bridge may authenticate the user
again without prompting. Central-session sign-out is therefore not claimed.

To run the backend's tests, run the following commands:

```bash
.venv/bin/pip install -r backend/requirements-dev.txt
.venv/bin/python -m pytest backend/tests
```

The backend caches the chapters and the lecture manifests after the first
read, so restart it when you add one.

The lectures have the following read-only routes:

- `GET /api/lectures`: every lecture, in book order, with its poster and
  length, and every chapter and tier that has student slides, with the slide
  count.
- `GET /api/lectures/SLUG/TIER`: one lecture with its sections.
- `GET /api/chapters/SLUG/slides?tier=TIER`: a tier's student slides, the
  lecture's frames, as a deck. With `&set=teacher`, a teacher gets the tier's
  teacher slides instead, and anyone else gets `401` or `403`.

`GET /api/chapters/SLUG` also carries the chapter's lectures and student
slides by tier, and each tier's `deep` part and practice pool. It never
carries the teacher slides. A tier without a lecture is absent from both.

Every chapter in `GET /api/chapters` and `GET /api/chapters/SLUG` carries
`levels`, the tiers it is written at, and `dedicated`, which is true when that
is fewer than four. `GET /api/chapters/SLUG` adds `nav`, which places the
chapter among the chapters at each of its levels with `prev`, `next`, `index`,
and `count`. The top-level `prev`, `next`, `index`, and `count` count the whole
book.

The lecture videos, captions, posters, and slide images are served from an R2
bucket whose CORS rule allows only `http://localhost:5173`,
`http://127.0.0.1:5173`, `http://localhost:8000`, and
`https://stats.dotslasha.me`. On any other origin, such as a dev server on
another port, the lectures don't load and the page reports that the video
didn't load.

## Write a chapter

[docs/CONTENT_CONTRACT.md](docs/CONTENT_CONTRACT.md) is the binding
specification: the directory layout, the front matter, the required sections
per tier, the notation every chapter shares, the prose style, and the demo ids.
[docs/BRIEFS.md](docs/BRIEFS.md) says what each chapter's tiers owe the
reader, so the chapters' authors do not overlap or leave a hole between two
chapters. A topic for some levels only lists them in its front matter's
`levels`, and its directory can take a letter after the number, such as
`22a-analysis-of-variance`, to sit between two chapters without renaming
them.

Validate what you write:

```bash
python3 scripts/check_content.py 11-sampling-distributions
```

That checks the front matter, the required sections and their order, the word
counts, the demo ids against the registry the app actually loads, the banned
words, the mathematics for commands KaTeX cannot render, and the thread. It
also checks the problems, down to the fields each problem type needs, and the
"Going deeper" files. A tier or kind that isn't written yet is a warning, so
a chapter in progress still passes. Omit the slug to validate everything. The
same script runs in CI on every push.

Check the citations separately, because it goes out to the network:

```bash
python3 scripts/check_links.py
```

Publishers rate-limit and several refuse a request without a browser's headers,
so a 403 from a journal is usually the publisher rather than a dead link. Read
the report and check what it names.

## The demos

A chapter places an interactive figure with a fenced block:

````markdown
```demo
{ "id": "clt-sampler", "caption": "Draw samples and watch the mean settle into a normal shape." }
```
````

`frontend/src/demos/index.ts` maps an id to a lazily loaded component, so a
chapter pays nothing for the demos it does not use. Every demo draws from a
seeded generator rather than `Math.random`, so a reader who reloads sees the
same picture, and every demo takes the colour of the tier the reader is on.

The text around a demo has to stand on its own. A reader whose browser blocks
scripts loses a figure, not an explanation.

## The PDF book

The **PDF** button in the header downloads the book in one of five editions:
the complete edition, which gives every chapter at every level it is written
at, or one level read straight through, which holds only the chapters written
at that level. Each edition has a cover, a contents page with
page numbers, a bookmark outline, and running heads. Each level ends with its
self-check questions and their answers, and each demo prints as a numbered
still figure that names the page where you can use it.

The server lists the editions at `GET /api/book` and sends each file from
`/api/book/FILE`, so the web book keeps `/book` for its own pages. A link to
an edition's old address, `/book/FILE.pdf`, redirects to the new one.

To build every edition into `book/`, run the following command:

```bash
node frontend/scripts/build-book.mjs
```

The script dumps the chapters with the backend's own loader
(`scripts/dump_book.py`), leaving out the "Going deeper" parts and the
practice pools, which belong to the web book. It then builds the print
layout in `frontend/src/book/` with Vite, and prints it with headless Chrome.
It prints each edition twice. The first pass records the page that each link
target lands on. The script then fills those numbers into the contents,
prints again, and adds the bookmark outline with pdf-lib.

The script needs Chrome or Chromium. It looks in the usual places on macOS and
Linux, and `CHROME_PATH` overrides that search. For Python, it uses `PYTHON`,
then the repository's `.venv`, then `python3`. It skips the build when no
chapter or layout file has changed since the last one; to rebuild anyway, pass
`--force`. To build some of the editions, pass `--only school,complete`.

The build fails in two cases:

- KaTeX can't render a formula.
- Something is wider than the text block. Chrome shrinks the whole book to fit
  its widest line, so one long formula would set every page in smaller type.

CI builds every edition on each push and keeps the PDFs as a workflow artifact
for seven days.

A demo that starts empty, such as the dice or the sampling distribution, runs
its simulation once when it prints, through `useWhenPrinted` in
`frontend/src/demos/kit.tsx`. A new demo that waits for a button needs the same
hook, or it prints as an empty plot.

## Accuracy

Every result, formula, condition, and rate on this site has to be correct, at
every tier. A chapter that states a result without deriving it carries the same
burden as one that derives it.

The research tier names papers, and every paper it names carries a link that
was checked against the publisher or arXiv before it went in.
[docs/research/](docs/research/) holds the four surveyed literature notes the
research tiers draw on, which is where to look first before adding a citation.

## Deploy

The site runs at [stats.dotslasha.me](https://stats.dotslasha.me). The VM holds
its own clone at `~/docs/deployments/stats` and reaches the shared Caddy over
the external `web_network`, the same way every other service on that host is
reached. This bundle never publishes 80 or 443 itself.

```bash
./scripts/deploy.sh
```

The VM authenticates to GitHub with its own key, so a deploy is a push here, a
fast-forward pull there, and a rebuild. The script waits until `/api/health`
reports the commit it pushed.

The one piece of state is `~/docs/deployments/stats/data` on the VM: the
SQLite database of users, classes, lessons, and progress. Git ignores it, so
a deploy leaves it alone, and the deploy script hands it to the container's
user, uid 10001. The schema migrates itself when the container starts, so copy
`data` before deploying a release that changes it. Set `STATS_SSO_PROXY_SECRET`
to the same value in stats' mode-600 `.env` and Caddy's deployment environment
before enabling the `(sso)` route in `Caddyfile.snippet`. Identities supplied
by the SSO bridge must match a pre-provisioned stats username; the existing
stats role and user ID remain authoritative. There is no local registration or
development login.

The PDF editions are built on the deploying machine, because printing them
needs Chrome and the VM doesn't have the disk or memory to spare. The deploy
script builds them first, copies `book/` to the VM with rsync, and the
container mounts that directory read-only. A server without the PDFs runs as
before and shows no download button. To deploy without rebuilding or copying
the PDFs, set `STATS_SKIP_BOOK=1`.

The vhost block lives in [Caddyfile.snippet](Caddyfile.snippet). Caddy's
configuration is bind-mounted as a single file, so editing it in place orphans
the mount, and a reload against the container's own path reads the stale inode.
Reload from stdin instead:

```bash
cd ~/docs/deployments/caddy
docker exec -i caddy caddy reload --config - --adapter caddyfile < Caddyfile
```

## The source texts

The five PDFs the chapters were written from sit at the repository root and are
excluded by `.gitignore`. They are the material, not the product, and they are
not ours to redistribute. Each tier's front matter names the sections it
follows, so a reader can go to the book.

## Licence

MIT. See [LICENSE](LICENSE).
