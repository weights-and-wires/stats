# Teaching

The book is public, and anyone can read it without an account. A teacher who
signs in gets a view for planning classes from the book, and a student who
signs in gets the lessons their teacher planned for them, at the level their
teacher chose. This document describes the roles, what each view does, how
slides are made, and how sign-in works.

## Roles

A person's role comes from the groups their identity provider puts them in,
and the site works it out again at every sign-in:

- `teachers` or `admins`: **teacher**. A teacher sees and edits their own
  classes.
- `admins`: also an **admin**, who sees and edits every class.
- Anyone else who signs in: **student**.

`STATS_TEACHER_GROUPS` and `STATS_ADMIN_GROUPS` change the group names. Each
takes a comma-separated list.

## The teacher view

Teachers find it at `/teach`, or under **Teach** in the account menu. It has
two tabs:

- **Classes**: each class with its student count, lesson count, next lesson,
  and join code.
- **Library**: every chapter at a glance, with totals across the book and, for
  the level you pick, each chapter's reading time, sections, demos, self-check
  questions, classwork, homework, and slides. Expand a chapter to see its
  sections and problems, preview its slides, or add it to a class.

A class's page, `/teach/classes/ID`, is the planner. It has the following
tabs:

- **Lessons**: the lessons in teaching order. To reorder them, drag a lesson by
  its handle, or use the arrow buttons. The **More** menu on each lesson
  duplicates it, moves it to another class, presents it, or deletes it.
- **Roster**: the join code, and each student's default level and a private
  note. **New code** replaces the join code, and the old one stops working.
- **Progress**: which students have marked which lessons as done.

A lesson's editor, `/teach/lessons/ID`, has four tabs:

- **Details**: title, date, length, status, level, objectives, notes for
  students, and notes for the teacher alone. Students see a lesson only after
  its status is **Planned** or **Taught**, never while it's a **Draft**.
- **Content**: which of the level's sections and problems the lesson covers.
  By default it covers all of them.
- **Slides**: hide any of the derived slides, and add slides of your own in
  Markdown, with mathematics, after any slide.
- **Tailoring**: for each student, a different level, a note that only they
  see, extra problems, or **Skip** to leave the lesson out for them.

A student's level for a lesson is the first of these that's set: the lesson's
tailoring for that student, the student's default level in the class, then the
lesson's own level.

## The student view

Students find it at `/learn`, or under **My lessons** in the account menu. A
student joins a class with the six-character code their teacher gives them.
Letter case, spaces, and dashes don't matter. The page lists coming lessons by
date. A lesson's page shows the objectives, the teacher's notes, the sections
and problems the teacher chose at the student's level, and its slides. The
student can mark the lesson as done.

## Slides

Every chapter has a deck at every level, derived from the chapter itself by
`backend/app/slides.py`. You can open one at `/slides/SLUG/TIER`. A deck is
the following sequence of slides:

1. The chapter's title and the question it answers.
1. Where the chapter starts, from its `builds_on` line.
1. One slide per `##` section. The slide keeps the section's lists, display
   formulas, tables, and demos, or its first paragraph when it has none of
   those. A long section continues onto more slides.
1. The self-check questions.
1. One slide per classwork problem.
1. Where the chapter leads, from its `leads_to` line.

Condensing a section only ever selects whole blocks of the chapter, so a slide
never states anything the chapter doesn't. Each slide's speaker notes hold the
whole section, the answers, or the worked solution. The ids are stable, so a
lesson's hidden and custom slides survive a change of wording in the chapter.

In the presenter, the arrow keys, **Space**, and **Page Up** or **Page Down**
move between slides, **N** shows the speaker notes, **F** goes full screen,
and **Esc** leaves. Students see a lesson's slides without speaker notes,
because the notes hold the answers.

## Sign-in

The site signs people in through the owner's Authelia instance at
auth.ifkash.dev, acting as an OpenID Connect provider. Authelia's session
cookie belongs to a different domain, so forward auth can't work here.
Instead, the site is a confidential client using the authorization code flow
with PKCE. Once Authelia hands back a verified identity, the site starts a
session of its own in an HttpOnly cookie, and the database stores only a hash
of that cookie. `backend/app/auth.py` has the details, including the defence
against cross-site request forgery: every write under `/api` must send
`X-Requested-With: stats`.

The site reads the following variables from `.env` beside `compose.yaml` on
the VM:

| Variable | Value |
|---|---|
| `STATS_PUBLIC_URL` | `https://stats.dotslasha.me` |
| `STATS_OIDC_ISSUER` | `https://auth.ifkash.dev` |
| `STATS_OIDC_CLIENT_ID` | `stats` |
| `STATS_OIDC_CLIENT_SECRET` | The client secret registered with Authelia |

Sign-in is on only when the issuer and the secret are both set. When it's off,
the site shows no **Sign in** button, and readers see the book as before.

Authelia needs a client registered with the following settings:

- Client ID `stats`, confidential, with a client secret.
- Redirect URI `https://stats.dotslasha.me/api/auth/callback`.
- Scopes `openid`, `profile`, `email`, and `groups`.
- Token endpoint authentication `client_secret_basic`.
- PKCE required, with challenge method `S256`.
- An authorization policy that admits only the `teachers`, `students`, and
  `admins` groups.

Authelia's file backend has no self-service sign-up, so an administrator adds
each teacher and student to Authelia's users file with the right group. After
a group change, the person's new role takes effect the next time they sign in.

## Data

Everything the teaching views store lives in one SQLite file,
`data/stats.db`, set by `STATS_DATA_DIR`. It holds the following tables:
users, sessions, pending sign-ins, classes, enrollments, lessons, tailoring,
and progress. The schema is versioned with `PRAGMA user_version` and migrates
itself at startup. Back up the `data` directory with the rest of the VM.
