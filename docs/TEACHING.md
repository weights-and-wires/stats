# Teaching

The book is public, and anyone can read it without an account. A teacher who
signs in gets a view for planning lessons from the book and following each
student's progress. A student who signs in gets the lessons their teacher
shared with them, at the level their teacher chose, and marks their own
progress through each one. This document describes the roles, what each view
does, how sharing and progress work, how lectures and slides work, and how
sign-in and accounts work.

## Roles

A person who signs in through the identity provider gets a role from the
groups the provider puts them in, and the site works it out again at every
sign-in:

- `teachers` or `admins`: **teacher**. A teacher sees and edits their own
  classes, lessons, and students.
- `admins`: also an **admin**, who sees and edits every class, lesson, and
  student.
- Anyone else who signs in: **student**.

`STATS_TEACHER_GROUPS` and `STATS_ADMIN_GROUPS` change the group names. Each
takes a comma-separated list.

A person who registers an account on this site is always a **student**, and
no request can make such an account a teacher. For more information, see
[Accounts](#accounts).

## The dashboard

Everyone who signs in lands on `/dashboard`, which the header links to as
**Dashboard**. It's a different page for each role.

The teacher's dashboard shows the following:

- **New lesson** and **Invite students**, the two most common actions.
- Totals: students, live lessons, requests for help, and average progress.
- **Needs attention**: students who asked for help come first, then students
  with an unfinished lesson and no activity for a week, then students who
  haven't opened a lesson whose date has passed.
- **Upcoming lessons**, each with its progress and buttons to present it or
  copy its link.
- **Recent activity**: who joined, opened, read, solved, asked for help, or
  finished what.
- Classes in brief.

The student's dashboard shows the following:

- A **Continue** card for the lesson to pick up next, with its progress and
  its slides.
- Totals: lessons assigned, in progress, and done, and average progress.
- A box to join a class or a lesson with a code.
- Every lesson, grouped as up next, in progress, and done.

## The teacher view

The teacher's pages share a row of links: **Home**, **Lessons**,
**Students**, **Classes**, **Library**, and **Slides**. **Slides** opens the
lectures index at `/lectures`.

To create a lesson, click **New lesson**. The page at `/teach/lessons/new`
asks for the following, on one page:

1. The chapter and the level. Each level shows its reading time and how many
   sections and problems it has.
1. Who the lesson is for: specific students, a class, or anyone with the link.
1. Optional: a title, a date, a note to students, and which sections and
   problems to cover. By default a lesson covers all of them.

**Create and get link** publishes the lesson and shows its share link, ready
to copy or send. **Save as draft** keeps it hidden from students until you
publish it. Other pages open this page already filled in: **Create lesson
from this** in the library, and **Create a lesson for this student** on a
student's page.

**Lessons**, at `/teach`, lists every lesson with its audience, status, date,
and progress. You can search it and filter it by status, class, and student.

A lesson's page, `/teach/lessons/ID`, keeps its share link, its code, and
**New link** at the top. **New link** replaces the code, and the old one
stops working. A draft shows a **Publish** button there too. The page has
four tabs:

- **Progress**: each student's percentage, their last activity, the furthest
  slide they reached, and a mark for every section and problem, with requests
  for help picked out.
- **Plan**: title, date, length, status, level, objectives, notes for
  students, notes for the teacher alone, and which sections and problems the
  lesson covers.
- **Slides**: hide any of the lecture's slides, and add slides of your own in
  Markdown, with mathematics, after any slide.
- **Who it's for**: the class and audience, the members, and tailoring. For
  each student, tailoring sets a different level, a note that only they see,
  extra problems, or **Skip** to leave the lesson out for them.

**Present** opens the lesson's slides with speaker notes, and **Preview as
student** shows the lesson the way a student sees it.

**Students**, at `/teach/students`, lists every student in your classes and
lessons with their overall progress, lessons done, requests for help, and
last activity. A student's page shows each of their lessons in detail and a
timeline of what they did. For a student who registered on this site,
**Reset password** sets a random password and shows it to you once.

A class's page, `/teach/classes/ID`, holds its lessons in teaching order, its
roster, and its invite link. To reorder the lessons, drag a lesson by its
handle, or use the arrow buttons.

A student's level for a lesson is the first of these that's set: the lesson's
tailoring for that student, the student's default level in the class, then the
lesson's own level.

## The student view

A student joins a class or a lesson through the link or the six-character code
their teacher gives them. For more information, see [Sharing](#sharing).
Their lessons appear on their dashboard and at `/learn`, which lists them all
with filters.

A lesson's page shows the objectives, the teacher's notes, the lecture, and
the sections and problems the teacher chose, at the student's level. The
lecture plays only the sections whose slides the teacher kept. Deep sections
appear under **Going deeper** when the teacher chose them. The practice pool
shows as many problems as the teacher set, with **Solve more** when the
teacher allows it. A bar that stays in view shows the lesson's progress. The
student can do the following:

- Mark each section as read.
- Check a choice or numerical answer on the page. A right answer marks the
  problem solved, and a wrong one marks it attempted.
- Mark each problem as attempted, solved, or one they need help with.
- Mark the whole lesson as done.

For more information, see [Progress](#progress).

## Sharing

Every class has a join code, and every lesson has a share code of its own.
Both are six characters from the same alphabet, which leaves out 0, O, 1, I,
and L, and no two classes or lessons share a code. Letter case, spaces, and
dashes don't matter when a student types one. A lesson's share link is
`https://stats.dotslasha.me/join/CODE`.

A code leads to one of the following:

- **A class code**: the student joins the class and sees every lesson in it
  that goes to the whole class.
- **A lesson code**: the student becomes a member of that lesson alone. They
  don't join its class.

Anyone can open a code's link before signing in. The page shows the title,
the teacher's name, the chapter, the level, and the class, and nothing about
who else has joined. Joining twice changes nothing. A teacher can't join a
class or a lesson.

Each lesson has an *audience*:

- **Class**: every student in the lesson's class, plus its members.
- **Selected**: only its members.

A lesson with no class is a *standalone* lesson, and its audience is always
**Selected**. A standalone lesson suits a custom lesson for one student. A
teacher adds members by hand, from the students already in one of their
classes or lessons, or a student adds themselves with the lesson's code.

A student sees a lesson when all of the following are true:

- Its status isn't **Draft**.
- The teacher hasn't tailored it to **Skip** for them.
- They're a member, or they're in its class and its audience is **Class**.

A student can join a draft lesson with its code. The membership is kept, and
the lesson appears once the teacher publishes it.

A lesson made from the new-lesson page starts as **Planned**, so it reaches
its students at once. A lesson added from a class's planner starts as a
**Draft**. **New code** on a lesson replaces its share code, and the old code
and link stop working.

## Progress

The site records the following for each student in each lesson:

- When they first and last opened it.
- The furthest slide they reached, in the presenter or in the lecture video.
- Each section they marked read, core or deep.
- Each problem they marked attempted, solved, or stuck on.
- Whether they marked the whole lesson done.

A lesson's percent counts only the sections and problems the student sees:
their level, the sections and problems the teacher chose, and any extra
problems tailored for them. It's the sections read plus the problems attempted
or solved, divided by all the sections and problems, rounded to a whole
number. A lesson marked done is 100%. A problem marked stuck doesn't count
toward the percent, and it flags the student as needing help.

A lesson chooses its content in the following ways:

- **Sections**: a list of section ids, or every core section of the tier when
  the lesson names none. A deep section, whose id starts `d-`, is part of the
  lesson only when the lesson names it.
- **Problems**: a list of classwork and homework refs, or all of them when
  the lesson names none.
- **Practice**: a list of pool refs in the order the student sees them, or
  the whole pool when the lesson names none. `practice_visible` sets how many
  show first, five by default, and `practice_more` sets whether **Solve
  more** can show the rest. Without it, the student sees only the first
  `practice_visible`.

The practice pool counts toward the percent differently from the other
problems. The percent asks for `practice_visible` pool problems, or the whole
pool when it's smaller. A student who works more gets credit for them in the
teacher's report, but they don't raise the percent past what the rest of the
lesson allows. A tailored extra problem from the pool joins the student's
pool.

Every lesson that existed before the practice pool starts with an empty pool,
so no student's percent changed when the pool arrived. A teacher adds the
pool to such a lesson by hand.

A lesson is **Not started** until the student opens it or marks anything,
then **In progress**, then **Completed** once they mark it done. The percent is
worked out each time from what the student sees, so narrowing a lesson or
changing a student's level changes the totals too.

The teacher's dashboard at `/dashboard` lists the students who need
attention:

- **Stuck**: a student marked a problem as one they need help with.
- **Inactive**: a student has a lesson to finish and has done nothing for
  seven days, or has done nothing at all two days after joining.
- **Not started**: a lesson's date has passed, and a student hasn't opened it.

The dashboard also shows coming lessons, recent activity, and each class.
The **Students** page lists every student in the teacher's classes and
lessons, and each student's page shows their progress through every lesson
and what they did most recently.

## Lectures and slides

Each chapter has a narrated lecture video at the school, undergraduate, and
postgraduate levels. The research level has none. The lecture is cut into
sections, and each section is one slide: the section's final, settled frame,
with its narration as the speaker notes. `lectures/README.md` describes how a
lecture is rendered and uploaded. The site reads one manifest per lecture from
`content/lectures/SLUG/TIER.json`, and the video, captions, poster, and slide
images come from the public media bucket at `https://stats-media.ifkash.dev`.

The lectures appear in the following places:

- **The book**: each chapter shows its lecture above the text at the reader's
  level, with captions, a list of sections to jump between, and a playback
  speed. A level whose lecture isn't rendered yet says so.
- **The lectures index**: `/lectures` lists every chapter at every level with
  its poster, its length, and links to watch it or present its slides.
- **The presenter**: `/slides/SLUG/TIER` shows a level's slides full screen.
- **A lesson**: a lesson's deck is the lecture's slides, less the ones the
  teacher hid, with the teacher's own slides placed among them. A student's
  lesson page plays only the kept sections of the video.

A lecture slide's id is `lecture:SECTION_ID`, and a custom slide's is
`custom-` and a few hex digits. A lesson stores the ids it hides. A tier with
no lecture gives a deck of the teacher's own slides alone.

In the presenter, the arrow keys, **Space**, and **Page Up** or **Page Down**
move between slides, **V** plays the slide's stretch of the video in place and
stops at its end, **N** shows the speaker notes, **F** goes full screen, and
**Esc** stops the video or leaves. A teacher's speaker notes show the
narration, a custom slide's notes, and the lesson's notes for the teacher.
Students see a lesson's slides without speaker notes, because the notes may
hold answers.

The derived decks that earlier versions built from the chapter text are gone.
When the database migrates, a lesson keeps only the hidden slides that name a
lecture section, a custom slide anchored to a derived slide moves to the end,
and each student's furthest slide starts again from zero.

## Sign-in

There are two ways to sign in:

- **Teachers** sign in through the owner's Authelia instance at
  auth.ifkash.dev.
- **Students** sign in with an account on this site. For more information,
  see [Accounts](#accounts).

Both end in a session of the site's own, held in an HttpOnly cookie, and the
database stores only a hash of that cookie. `backend/app/auth.py` has the
details, including the defence against cross-site request forgery: every
write under `/api` must send `X-Requested-With: stats`.

Authelia acts as an OpenID Connect provider. Its session cookie belongs to a
different domain, so forward auth can't work here. Instead, the site is a
confidential client using the authorization code flow with PKCE. Once
Authelia hands back a verified identity, the site starts its session.

The flow is built to cope with a browser that does something unexpected:

- A sign-in lasts 30 minutes from the moment it starts, so a slow sign-in
  page doesn't expire it.
- When a callback arrives twice, from a double click, the back button, or a
  second tab, and the browser already holds a session, the site sends it to
  the dashboard rather than to an error.
- A failed sign-in goes to `/signin?error=CODE`, which explains the failure
  and offers **Try again**. The reason goes to the log, and no token is ever
  logged.
- A sign-in with no destination lands on `/dashboard`.
- When the first request for the provider's discovery document or signing
  keys can't connect, the site tries once more.

**Sign out** ends the site's session only. It doesn't sign the person out of
Authelia, because Authelia's sign-out page can't send the browser back to
this site, and it would sign them out of every other site that uses Authelia.

The site reads the following variables from `.env` beside `compose.yaml` on
the VM:

| Variable | Value |
|---|---|
| `STATS_PUBLIC_URL` | `https://stats.dotslasha.me` |
| `STATS_OIDC_ISSUER` | `https://auth.ifkash.dev` |
| `STATS_OIDC_CLIENT_ID` | `stats` |
| `STATS_OIDC_CLIENT_SECRET` | The client secret registered with Authelia |
| `STATS_REGISTRATION` | `open`, `invite`, or `off`. The default is `open`. |

Teacher sign-in is on only when the issuer and the secret are both set.
Accounts on this site work either way, as `STATS_REGISTRATION` allows.

Authelia needs a client registered with the following settings:

- Client ID `stats`, confidential, with a client secret.
- Redirect URI `https://stats.dotslasha.me/api/auth/callback`.
- Scopes `openid`, `profile`, `email`, and `groups`.
- Token endpoint authentication `client_secret_basic`.
- PKCE required, with challenge method `S256`.
- An authorization policy that admits only the `teachers`, `students`, and
  `admins` groups.

Authelia's file backend has no self-service sign-up, so an administrator adds
each teacher to Authelia's users file with the right group. After a group
change, the person's new role takes effect the next time they sign in.

## Accounts

A student creates an account at `/register` with a username, a display name,
and a password, and signs in to it at `/signin`. The rules are as follows:

- A username is 3 to 32 characters: letters, digits, periods, underscores,
  and hyphens. Letter case doesn't matter, so `Rosa` and `rosa` are the same
  account.
- A password is 8 to 128 characters.
- A display name is 1 to 120 characters.

`STATS_REGISTRATION` controls who can register:

- `open`: anyone. A class or lesson code is optional, and the new account
  joins it.
- `invite`: only someone with a valid class or lesson code.
- `off`: no one. Existing accounts still sign in.

The site stores each password as a scrypt hash with its own salt, never the
password itself. After ten failed sign-ins or registrations in fifteen
minutes, from one address or for one username, the site refuses further
attempts until the oldest failure is fifteen minutes old. A wrong username
and a wrong password get the same answer and take the same time.

A student changes their password at `/account`, which signs them out on every
other device. A teacher can reset the password of a student who has an
account on this site and is in one of the teacher's classes or lessons. The
site shows the new password to the teacher once, and signs the student out
everywhere.

## Data

Everything the teaching views store lives in one SQLite file,
`data/stats.db`, set by `STATS_DATA_DIR`. It holds the following tables:

- `users`, `sessions`, and `auth_requests`: accounts, sessions, and sign-ins
  in progress. An account on this site also has a password hash.
- `classes` and `enrollments`: classes, their join codes, and who is in each.
- `lessons`, `lesson_members`, and `tailoring`: lessons with their teacher,
  class, share code, audience, sections, problems, practice pool, and slides,
  who each lesson is shared with, and how it's tailored for each student.
- `progress`, `item_progress`, and `lesson_activity`: lessons marked done,
  sections and problems marked, and when each lesson was opened and how far
  through its slides each student got.

The schema is versioned with `PRAGMA user_version` and migrates itself at
startup, one step at a time. A step that rebuilds a table runs with foreign
keys off and checks them before it commits, so a rebuild can't delete the
tailoring or progress that points at the table. Back up the `data` directory
with the rest of the VM, and take a copy before you deploy a release that
migrates the schema.
