# Teaching

The book is private. Anyone signed in reads all of it, and someone signed
out sees only a page that asks them to sign in. A teacher who signs in gets a view for planning lessons from the book and
following each student's progress. A student who signs in gets the lessons their teacher
shared with them, at the level their teacher chose, and marks their own
progress through each one. This document describes the roles, what each view
does, how sharing and progress work, how lectures and slides work, and how
sign-in and accounts work.

## Roles

A person who signs in through the identity provider gets a role from the
groups the provider puts them in, and the site works it out again at every
sign-in:

- `admins`: **teacher** and **admin**, who sees and edits every class,
  lesson, and student. By default this is the only group that makes a
  teacher, so the owner is the only one.
- Anyone else who signs in: **student**.

`STATS_TEACHER_GROUPS` and `STATS_ADMIN_GROUPS` change the group names. Each
takes a comma-separated list. A group in `STATS_TEACHER_GROUPS` alone makes a
teacher who sees and edits only their own classes, lessons, and students.

## What a student may read

Every account reads the whole book as soon as it exists: every chapter at
every level, its lectures, and its student slides. Nobody approves a new
account, whether it was registered on this site, created by the teacher, or
signed in through the provider for the first time. Someone signed out gets
nothing of the book from any route, only a `401`. The PDF editions are the
one exception: only a teacher can download them.

Approval and per-student chapter grants used to exist. Their columns and the
`chapter_grants` table are still in the database, unused, and every account
is marked approved, so an older build still runs on the same file.

A person who registers an account on this site is always a **student**, and
no request can make such an account a teacher. For more information, see
[Accounts](#accounts).

## The home page and the dashboards

The home page, `/`, depends on who's looking. The book itself is at `/book`,
and each chapter at `/book/SLUG`. An old link to `/chapters/SLUG` goes to
`/book/SLUG`, and `/dashboard` goes to `/`.

A visitor who isn't signed in sees a landing page with **Sign in** and
**Create an account**, and nothing of the book. Any other address sends them
to sign in and back.

The header's sections depend on the role, as follows:

- A student: **Home**, **Book**, **My course**, and **Lectures**.
- A teacher: **Home**, **Book**, **Teach**, and **Lectures**.

On a narrow screen, the header shows the current section as a button that
opens the others.

A teacher who signs in gets their dashboard at `/`, which shows the following:

- Three quick actions: **New lesson**, **Open the teaching book**, and
  **Present next lesson**, which opens present mode for the soonest lesson
  from today, or failing that the first undated one. **Invite students**
  copies a class's invite link.
- Totals: students, live lessons, requests for help, and average progress.
- **Your classes in the book**: for each class, and for standalone lessons,
  a strip of every chapter grouped by part. A chapter with a live lesson is
  filled, and a chapter with only drafts is outlined. Each class links to the
  teaching book at `/teach/book?class=ID` and to its planner.
- **Needs attention**: students who asked for help come first, then students
  with an unfinished lesson and no activity for a week, then students who
  haven't opened a lesson whose date has passed.
- **Upcoming lessons**, each with its progress and buttons to present it or
  copy its link.
- **Recent activity**: who joined, opened, read, solved, asked for help, or
  finished what.
- Classes in brief.

A student who signs in gets their dashboard at `/`, which shows the following:

- A card for the lesson to pick up next: the unfinished one they opened most
  recently, or failing that the next one due. It opens the lesson in My
  course.
- Totals: lessons assigned, in progress, and done, and average progress.
- **Due soon**: each unfinished lesson's date and its homework's due date,
  soonest first, with overdue ones marked.
- **My course**: how many chapters their teachers shared, and how many
  lessons are done.
- **Practice**: how many pool problems their lessons ask for, how many
  they've done, and any they solved beyond that.
- A way back into the book at the next unread chapter, from this browser's
  reading marks.
- A box to join a class or a lesson with a code.
- Every lesson, grouped as up next, in progress, and done, and their classes.
- **Lectures for your lessons**: the lectures of their lessons at their
  levels, most recently opened first.

`GET /api/dashboard` sends either dashboard. For a teacher it adds
`next_lesson` and `coverage`, and for a student `due`, `practice`,
`lectures`, and `course`.

## The teacher view

The teacher's pages share a row of links: **Home**, **Teaching book**,
**Lessons**, **Students**, **Classes**, **Library**, and **Lectures**.
**Home** is the teacher's dashboard at `/`, and **Lectures** opens the
lectures index at `/lectures`.

**Lessons**, at `/teach`, lists every lesson with its audience, status, date,
and progress. You can search it and filter it by status, class, and student.

**Students**, at `/teach/students`, lists every student in your classes and
lessons with their overall progress, lessons done, requests for help, and
last activity. An admin sees every student, and **New student** creates an
account with a name, a username, and a password you type or leave empty to
generate. A student's page shows each of their lessons in detail and a
timeline of what they did. **Signing in** shows the username and password the
student signs in with: the password is hidden until you press **Show**, and
**Copy** copies either. **Set a new password** sets one you type, or
**Generate one** makes a random one. For a password the site can't show, the
page says why; for more information, see [Passwords the teacher knows](#passwords-the-teacher-knows).
**Open as this student** shows you the site exactly as the student sees it,
read-only; the banner at the top leads back.

A class's page, `/teach/classes/ID`, holds its lessons in teaching order, its
roster, and its invite link. To reorder the lessons, drag a lesson by its
handle, or use the arrow buttons. **Teaching book** opens the book through
that class.

A student's level for a lesson is the first of these that's set: the lesson's
tailoring for that student, the student's default level in the class, then the
lesson's own level.

You pick a lesson's sections, problems, pool, and hidden slides at the
lesson's level, and each level has its own. A student who reads the lesson at
another level gets that level's defaults instead, as a new lesson there would
have them: every core section and no deep ones, the classwork, the homework,
and the pool, and the whole lecture. Problem and pool refs that you picked
from a third level stay, and tailored extra problems and your own slides still
apply. A student at the lesson's level gets the lesson as you wrote it.

### The teaching book

The teaching book at `/teach/book` is the whole book seen through one class.
The picker at the top chooses the class. **No class: standalone lessons**
looks at your lessons that have no class instead. The address carries the
choice as `?class=ID` or `?class=none`, and the page remembers the last one.

The book's first page lists every chapter, part by part, with what the class
has of it: the level, how many sections, problems, practice problems, and
slides the lesson keeps, and whether it's a draft or published. A summary at
the top shows the coverage: the share of the book's core sections the class
has, how many chapters it includes, and how many of those are published. For
each chapter, the share counts the core sections of the lesson that covers
the most of it. **Publish N drafts** publishes every draft in the class at
once.

A chapter's page, `/teach/book/SLUG`, shows everything the chapter holds at
the chosen level, each item with a switch that includes it or leaves it out:

- The level's slides, as thumbnails. A switch above them shows the student
  slides, each as its lecture frame, or the teacher slides, each as a card
  with its title. The page opens on the student slides. A slide that names a
  book section sits with that section, and the rest sit together at the top.
- Every core section, which opens to show its text.
- Every "Going deeper" section.
- Classwork, homework, and the practice pool, each problem with its type,
  difficulty, and style. You can search the problems and filter them by type,
  difficulty, and style. **Include shown** and **Leave shown out** act on the
  problems that the filters leave.

**Whole book** shows everything, and **Only selected** hides what the lesson
leaves out, on both pages.

What you pick is stored as the class's lesson for the chapter, so progress
tracking works as it does for any lesson. The first pick in a chapter the
class doesn't have yet, or **Include chapter**, creates that lesson as a
draft. Each switch saves at once. Publishing is a separate step: **Publish**
on the chapter's page, or **Publish N drafts** on the first page.

A chapter can have several lessons in one class, such as a first pass and a
revision session. When it does, a picker names the lesson you're editing, and
**Add lesson** makes another one. **Leave out** deletes the lesson you're
editing, with its progress, after you confirm it. **Unpublish** hides a
published lesson from students again and keeps everything in it.

### Create a lesson

To create a lesson, click **New lesson**. The page at `/teach/lessons/new`
first asks for the chapter and the level; each level shows its reading time
and what it holds. The page then opens the lesson editor, which is described
in the next section, with nothing saved yet. Its **Who it's for** pane chooses
a class, specific students, or anyone with the link.

**Create and publish** creates the lesson and opens its page, with its share
link ready to copy. **Save as draft** keeps it hidden from students until you
publish it. Other pages open the new-lesson page already filled in:
**Create lesson from this** in the library, **Add lesson** on a class's page,
and **Create a lesson for this student** on a student's page. The address
takes `?chapter=SLUG&tier=TIER&class=ID&student=ID`.

### Edit a lesson

A lesson's page, `/teach/lessons/ID`, keeps its share link, its code, and
**New link** at the top. **New link** replaces the code, and the old one
stops working. The header has **Present**, **Publish** or **Unpublish**, and
**Duplicate**, which copies the lesson as a draft into its own class or
another one. A copy keeps the plan and the slides, and leaves the members,
tailoring, and progress behind.

**Plan and preview** is a two-pane editor. The left side has four panes:

- **Content**: an outline of the chapter at the lesson's level, with a
  checkbox for every core section, deep section, slide, classwork and
  homework problem, and pool problem. The bulk actions are **Everything**,
  **Core text only**, **Classwork only**, and **Clear**, and each group has
  **All** and **None**. The problems have the same search and filters as the
  teaching book. The practice pool sets how many problems a student sees
  first and whether **Solve more** shows the rest, and it lists the chosen
  pool problems in the order students meet them, with buttons to move each
  one earlier or later. Clicking an item's title scrolls the preview to it.
- **Details**: the title, the level, the status, the date the lesson is
  taught, the date the homework is due, the length, the objectives, a note to
  students, and notes that only you see. The due date can't come before the
  date the lesson is taught.
- **Slides**: switch between the student slides and the teacher slides, hide
  any slide of either set, and add slides of your own in Markdown, with
  mathematics, after any slide or at the end. Your own slides appear in both
  sets. The **Content** pane also lists both sets, as **Student slides** and
  **Teacher slides**.
- **Students**: the class and audience, the members, and tailoring. For each
  student, tailoring sets a different level, a note that only they see, extra
  problems from any level of the chapter (pool problems included), or
  **Skip** to leave the lesson out for them. When a student reads the lesson
  at another level, a note says that they get that level's default sections,
  problems, and slides instead of your picks.

The right side is a live student preview. It shows the lesson the way a
student sees it, edits included: the objectives and notes, the lecture cut to
the kept student slides, the chosen sections and deep sections, and the problems with
the pool as a student meets it. **Preview as** shows it the way one tailored
student sees it, at their level and with their note and extra problems. On a
phone, **Edit** and **Student preview** switch between the two sides.

Every edit saves by itself about a second after you make it, and the header
says whether it has: **Unsaved changes**, **Saving…**, **Saved**, or **Not
saved** with **Try again**. An empty title doesn't save until you type one.
Changes to who the lesson is for and to tailoring save as soon as you make
them. The older links to the **Plan**, **Slides**, and **Who it's for** tabs,
`?tab=plan`, `?tab=slides`, and `?tab=students`, open the matching pane.

**Progress** shows each student's percentage, their last activity, the
furthest slide they reached, and a mark for every section and problem, with
requests for help picked out.

A change of level keeps the sections that the new level shares with the old
one. Problem and pool refs picked at the old level go; a list that loses all
of them goes back to everything at the new level, but an empty pool stays
empty. Hidden slides keep only the ids that the new level has, in either
set. The server applies the same rules to any edit that changes the level.

### Present mode

**Present**, on a lesson's page, in the teaching book, on a class's page, and
in the lessons list, opens Present mode at `/teach/present/ID`. It walks the
lesson's whole selection full screen.

Present mode opens on the teacher slides. The switch in its header changes to
the student slides, the lecture's frames that students see, and starts again
from the title card. An open notes window follows the switch. The items
appear in the following order:

1. A title card with the lesson's title, level, date, and objectives.
1. The level's kept slides and your own slides, with each chosen section
   placed before the first slide that teaches it. A section that no slide
   names follows the section before it. A slide that teaches a section the
   lesson leaves out doesn't show, and neither does the deck's own title
   slide.
1. The problems: the chosen classwork and homework, then the pool problems a
   student sees first.
1. Your own slides that go at the end.

A deck slide shows its section and subsection above its title, a section
divider sits in the middle of the stage, and a lecture slide shows its
picture. **V** plays the stretch of the video that a slide names, in place. A section shows its text at projector size, with its mathematics.
A problem shows its statement first; **H**, **A**, and **S** show or hide the
hint, the answer, and the working, and **Enter** or **R** shows the next one.
A choice problem marks the correct choice once the answer shows.

The keys are as follows:

| Key | Action |
|---|---|
| Right arrow, **Space**, **Page Down** | Next item |
| Left arrow, **Page Up** | Previous item |
| Up arrow, down arrow | Scroll a long section |
| **N** | Show or hide the speaker notes |
| **W** | Open the speaker notes in a second window |
| **G** | Show every item, to jump to one |
| **T** | Start or pause the timer |
| **B** or **.** | Black out the screen; any key ends it |
| **F** | Full screen |
| **?** | Show the keys |
| **Esc** | Stop the video, or leave |

The speaker notes show a deck slide's notes, a lecture slide's narration, a
custom slide's notes, a problem's hint, answer, and working, and your notes
for the lesson. The notes window, `/teach/present/ID?view=notes`, follows the
stage and can drive it:
it shows the current and next items, the timer, and the list of every item.
Put it on your own screen and the stage on the projector. The timer counts
against the lesson's length and turns red when it runs over.

The chapter presenter at `/slides/SLUG/TIER`, and a lesson's slides alone at
`/teach/lessons/ID/present`, also black out the screen with **B**.

## The student view

A student joins a class or a lesson through the link or the six-character code
their teacher gives them. For more information, see [Sharing](#sharing).
Their lessons appear on their dashboard, in My course, and at `/learn`, which
lists them all with filters.

### My course

**My course**, at `/course`, is the book as a student's teachers shared it.
Its contents list only the chapters in the student's lessons, grouped by
class in each class's teaching order, then any lessons shared without a
class. `GET /api/me/course` sends it, and a teacher gets 403 there.

A chapter of the course, at `/course/SLUG`, is the lesson the teacher built
from it: only the sections, deep sections, lecture parts, and problems the
teacher chose, at the student's level, with the same progress marks as the
lesson's own page. When several lessons cover one chapter, tabs pick between
them, and `?lesson=ID` names one. The arrows step through the course in
order.

**Full book** opens the same chapter in the whole book at the lesson's level.
There, a banner names the class, and a blue rule marks each section the
student's lessons cover. The book's contents mark each shared chapter with a
blue dot. A visitor who isn't signed in and opens `/course` goes to sign in,
and a teacher goes to the teaching book.

A lesson's page shows the objectives, the teacher's notes, the lecture, and
the sections and problems the teacher chose, at the student's level. The
lecture plays only the sections whose student slides the teacher kept. Deep sections
appear under **Going deeper** when the teacher chose them. The practice pool
shows as many problems as the teacher set, with **Solve more** when the
teacher allows it. A bar that stays in view shows the lesson's progress. The
student can do the following:

- Mark each section as read.
- Answer each problem in its answer box: a choice or numerical answer is
  checked on the page, and a written one is kept for the teacher. A right
  answer marks the problem solved, and a wrong one marks it attempted.
- Open a problem's hint, answer, and solution, one at a time as they keep
  answering. See [The answer ladder](#the-answer-ladder).
- Mark each problem as attempted, solved, or one they need help with.
- Mark the whole lesson as done.

For more information, see [Progress](#progress).

### The answer ladder

Every problem, classwork, homework, or practice, has an answer box: choices
for an `mcq` or `msq` problem, a number for a `nat` one, and a text box for a
`short` or `proof` one. A student never gets a problem's hint, answer, or
solution with the chapter. Each comes from the server once the student has
earned it, and the server records the first time they open it and every
answer they give, with when and whether it was right. A teacher gets every
part with the chapter, opens any of them at once, and nothing a teacher does
is recorded.

For a choice or numerical problem, which is checked on the page:

1. The first wrong answer opens **Show hint**. A problem without a hint opens
   nothing yet.
2. The second wrong answer opens **Show answer**.
3. The third wrong answer opens **Show solution**, as does one more wrong
   answer after the answer was shown.

For a written problem:

1. The first answer submitted opens **Show hint**.
2. The second opens **Show answer**, to compare with their own.
3. The student then marks themselves **I got it right** or **I got it
   wrong**, once. Only **I got it wrong** opens **Show solution**.

A shut button shows a lock and says what opens it, such as "Answer once more
to unlock the answer." The server refuses a shut part with the same words, so
the page can't skip a step. Opening the answer or the solution asks "Are you
sure?" first, and **Keep trying** has the focus. A right answer, or **I got
it right**, solves the problem; after that every part opens freely and costs
nothing.

Each problem a student touches is scored by what was open before they solved
it: on their own earns full credit, with the hint three quarters, after the
answer a quarter, and none once the solution was open first, solved or not.
A written problem's answer is how the student checks their work, so it never
counts against them. A lesson's **Solved** mark on a problem whose solution
was open first is kept as attempted.

The card shows the student its mark, such as **Solved first try** or
**Solution viewed**, and the problems show a tally for the chapter: solved,
first try, with the hint, after the answer, **Solutions viewed**, and the
credit. The student's home page counts the problems solved and the solutions
viewed across the whole book.

### Time and what was seen

While a student has a chapter or a lesson open, the page counts their active
time: the tab is visible, and they scrolled, typed, pointed, or touched in the
last minute. Each second goes to the problem they're working on, the card
whose answer box has the focus or else the card across the middle of the
screen, or otherwise to reading the chapter at that level. A part of the page
counts as seen once it has been on screen for five active seconds: the
opening, each section of the level, and each section of Going deeper.

The page sends what it counted every 15 seconds, and when the tab hides or
closes. The server adds no more than the time since the student's last count,
and never more than 30 seconds at once, so a second tab or a doctored page
can't add time that didn't pass. Time is kept per day, with when the student
started and stopped. Nothing is counted for a teacher, or while a teacher
views the site as a student.

A student's page under **Students** shows the teacher:

- **Totals**: time reading, time on problems, problems solved of those tried,
  solved on the first try, solutions viewed, and days active.
- **A row per chapter**: the sections seen, as a percent of the opening and
  the core sections at the levels they read, and Going deeper apart; reading
  time; problems tried, solved, and solved first try; hints, answers, and
  solutions opened as help; time on problems; and when they were last
  active.
- **A chapter opened up**: each problem with its time, when they opened it,
  first answered, and solved, on which try, each part they opened and whether
  after solving, the credit, and every answer they gave with its time and
  right or wrong, or how they marked themselves. Then each section, seen or
  not, with when, and their time day by day.
- **Recent activity**: such as "Read for 12 min · 5 Probability", "Solved
  Practice 3 on the 2nd try", and "Viewed the solution of Homework 2".

Times show in your own time zone. Durations count active time only.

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

The teacher's dashboard at `/` lists the students who need attention:

- **Stuck**: a student marked a problem as one they need help with.
- **Inactive**: a student has a lesson to finish and has done nothing for
  seven days, or has done nothing at all two days after joining.
- **Not started**: a lesson's date has passed, and a student hasn't opened it.

The dashboard also shows coming lessons, each student's last seven days (time
reading and on problems, problems solved, and solutions viewed), recent
activity, and each class.
The **Students** page lists every student in the teacher's classes and
lessons, and each student's page shows their progress through every lesson
and what they did most recently.

## Lectures and slides

Each chapter has a narrated lecture video and an authored slide deck at the
school, undergraduate, and postgraduate levels. The research level has
neither. Each of those levels has two sets of slides:

- **Student slides** are the lecture's sections, one settled frame each, with
  the narration as notes. They come from `content/lectures/SLUG/TIER.json`,
  one manifest per video. `lectures/README.md` describes how a lecture is
  rendered and uploaded. Everyone gets the student slides, signed in or not,
  and the site shows them by default everywhere.
- **Teacher slides** are the authored deck in `content/slides/SLUG/TIER.md`,
  one Markdown deck per chapter and level, with speaker notes. `docs/SLIDES.md`
  describes the format. A deck has a title slide, a divider slide for each `#`
  section, and content slides. A slide can name a section of the tier's
  lecture with `video=`, and the presenter's **V** key plays that stretch of
  the video. Only a teacher or an admin can get the teacher slides.

The site serves a deck only when it parses without errors. A level without a
lecture has no student slides, so a student sees that its slides aren't
ready. A level without a valid deck has no teacher slides. Every level with a
deck also has a lecture.

The video, captions, poster, and frames come from the public media bucket at
`https://stats-media.ifkash.dev`.

To check a deck and its diagrams while you write, run the following commands:

```bash
.venv/bin/python scripts/check_slides.py 09-the-standard-families/undergrad
cd frontend && npm run check:mermaid -- 09-the-standard-families/undergrad.md
```

Without arguments, each command checks every deck. `check:mermaid` parses
each `mermaid` block with the Mermaid version the site renders with, and
prints the file, line, and slide of each block that fails.

Slides and lectures appear in the following places:

- **The book**: each chapter shows its lecture above the text at the reader's
  level, with captions, a list of sections to jump between, and a playback
  speed, and links to the level's student slides. A teacher also gets a
  **Teacher slides** link. A level whose lecture isn't rendered yet says so.
- **The lectures index**: `/lectures` lists every chapter at every level with
  its poster, its length, its student slide count, and links to watch the
  lecture or present the slides. A teacher also sees each level's teacher
  slide count and a **Present as teacher** link.
- **The presenter**: `/slides/SLUG/TIER` shows a level's student slides full
  screen. A teacher gets a switch in the header between **Student slides** and
  **Teacher slides**, and the tab remembers the choice for its session.
  `?set=teacher` opens a teacher on the teacher slides.
- **Present mode**: `/teach/present/ID` walks a lesson's slides, sections,
  and problems full screen, on the teacher slides by default, with the same
  switch. It opens with its own title card, so it leaves out the deck's title
  slide. For more information, see [Present mode](#present-mode).
- **A lesson**: a lesson's deck is one set of the level's slides, less the
  ones the teacher hid, with the teacher's own slides placed among them. A
  student gets the student set, and the student's lesson page plays only the
  kept sections of the video. The student's progress counts the student set.

### Who gets which set

The server decides which set each person gets:

- `GET /api/chapters/SLUG` is the same for everyone. Its `slides` holds each
  level's student slides, keyed by tier, and never the teacher slides.
- `GET /api/chapters/SLUG/slides?tier=TIER` returns the student slides.
  `&set=teacher` returns the teacher slides to a teacher, and `401` to a
  signed-out visitor or `403` to a student.
- `GET /api/teach/chapters/SLUG/slides` returns every level's teacher slides,
  keyed by tier, for the lesson editor and the teaching book. Teachers only.
- `GET /api/teach/slides` counts each chapter and level's teacher slides, for
  the book and the lectures index. Teachers only.
- `GET /api/lessons/ID/slides` returns the teacher set to the lesson's
  teacher, and the student set to a student. A teacher can ask for
  `?set=student`. A student who asks for `?set=teacher` gets `403`.

Every response that holds teacher slides, and every lesson deck, carries
`Cache-Control: private, no-store`, so neither the browser nor a shared cache
keeps one for anybody else. The site keeps no teacher slides between page
loads either.

### Slide ids in a lesson

A teacher slide's id is `deck:ID`, a student slide's is `lecture:SECTION_ID`,
and a custom slide's is `custom-` and a few hex digits. A lesson stores one
list of the ids it hides, and each set honours its own: a `lecture:` id hides
a student slide, and a `deck:` id hides a teacher slide. The site stores
hidden ids as given and drops the ones that name no slide only when the lesson
changes level, so saving an old lesson again never fails.

A custom slide stores the id it follows, in whichever set the teacher placed
it. The other set reads that place through the lecture section the two share,
the teacher slide's `video=`:

- In the student set, a custom slide that follows `deck:ID` follows the
  lecture frame that the deck slide plays, or the one the nearest earlier deck
  slide plays.
- In the teacher set, a custom slide that follows `lecture:SECTION_ID`
  follows the last deck slide that plays that section, or failing that an
  earlier section, nearest first.
- When neither applies, the custom slide goes at the end of that set.

In the presenter, the arrow keys, **Space**, and **Page Up** or **Page Down**
move between slides, **V** plays the slide's stretch of the video in place and
stops at its end, **N** shows the notes, **B** blacks out the screen, **F**
goes full screen, and **Esc** stops the video or leaves. A teacher slide whose
content doesn't fit the stage sets its type smaller, to 70 percent at most,
and scrolls past that. A lesson's slides alone, at
`/teach/lessons/ID/present`, have a **Present mode** link to the whole
lesson. A teacher's notes show the deck's speaker notes or the narration, a
custom slide's notes, and the lesson's notes for the teacher. Students see a
lesson's slides without notes, because the notes might hold answers.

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
- A sign-in with no destination lands on the home page, `/`, which shows
  the dashboard.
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
| `STATS_PASSWORD_KEY` | The key that keeps passwords readable for the teacher. See [Passwords the teacher knows](#passwords-the-teacher-knows). |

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

A student's account has a username, a display name, and a password. The
teacher creates it from **Students**, or the student creates it at
`/register`, and either way the student signs in to it at `/signin`. The
rules are as follows:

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

Sign-in checks each password against a scrypt hash with its own salt. After
ten failed sign-ins or registrations in fifteen minutes, from one address or
for one username, the site refuses further attempts until the oldest failure
is fifteen minutes old. A wrong username and a wrong password get the same
answer and take the same time.

A student can't change their own password: `/account` tells them to ask
their teacher, and `POST /api/auth/password` answers a student with `403`.
A teacher can set the password of any student in one of the teacher's
classes or lessons, and an admin of any student. Replacing a password signs
the student out everywhere; a first password signs nobody out. A teacher
changes their own password at `/account`.

### Passwords the teacher knows

The teacher can always see a student's password, so they can sign in as the
student or remind them of it. Every time a password is set, by registering,
by the teacher, or by a teacher setting their own, the site stores it twice:
as the scrypt hash that sign-in checks, and encrypted with Fernet under
`STATS_PASSWORD_KEY`. It never stores the password in plain text and never
logs one. `GET /api/students/ID/password` decrypts it for a teacher linked to
the student, with `Cache-Control: no-store`; no list or other payload carries
it, and a student, someone signed out, or a teacher viewing as a student gets
nothing. The registration form tells students their teacher can see their
password.

`STATS_PASSWORD_KEY` is 32 random bytes in URL-safe base64. Generate one with
the following command, and put it in `.env` on the VM:

```bash
python3 -c "import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())"
```

Keep it as safe as the database: anyone with both can read every password.
The student's page says why it can't show a password:

- **No password set**: the student signs in only through Authelia.
- **Set before passwords were kept**: the password was set before this
  feature, or while no key was configured, so only its hash exists. Set a
  new one.
- **The site has no key**: `STATS_PASSWORD_KEY` is unset or isn't a valid
  key. Passwords still work for signing in, and a password you set is shown
  once, but none is kept.
- **Kept under a key that has since changed**: the key was replaced. Set a
  new password.

### A password for provider accounts

A teacher who signs in through Authelia can also set a password at
`/account`, and the teacher can give a student who signs in through Authelia
a password from the student's page. They can then sign in at `/signin` with their
username and that password, which keeps them in when Authelia is down. A
first password needs a session started in the last fifteen minutes, so sign
out and in again if the site asks.

Every account with a password signs in with its username, so those usernames
are unique whatever the letter case. Registering a username that any account
already holds, an Authelia one included, is refused, so no one can claim the
teacher's username first. If a student registered a username before an
Authelia account with the same one first signed in, the Authelia account
can't set a password until one of them is renamed. If Authelia later renames
an account to a username another account with a password holds, the account
keeps its old username.

### Viewing as a student

**Open as this student**, on a student's page, switches the teacher's own
session to show the site as that student: their dashboard, lessons,
progress, notes, and highlights. A banner across the top says whose view it
is and leads back to the teacher. While viewing, the session is read-only:
every request that changes something, a password included, is refused, so
nothing the teacher does lands in the student's record. Only a teacher can
view as someone, only as a student linked to them, and going back always
returns to the teacher whose session it is. The student's own sessions are
untouched.

## Data

Everything the teaching views store lives in one SQLite file,
`data/stats.db`, set by `STATS_DATA_DIR`. It holds the following tables:

- `users`, `sessions`, and `auth_requests`: accounts, sessions, and sign-ins
  in progress. An account with a password also has its hash and, when a key
  is configured, the password encrypted in `password_sealed`. A teacher's
  session viewing as a student names the student in `acting_as`.
- `classes` and `enrollments`: classes, their join codes, and who is in each.
- `lessons`, `lesson_members`, and `tailoring`: lessons with their teacher,
  class, share code, audience, dates, sections, problems, practice pool, and
  slides, who each lesson is shared with, and how it's tailored for each
  student. `scheduled_on` is the day the lesson is taught, and `due_on` is
  the day its homework is due.
- `progress`, `item_progress`, and `lesson_activity`: lessons marked done,
  sections and problems marked, and when each lesson was opened and how far
  through its slides each student got.
- `problem_attempts`, `problem_answers`, and `problem_reveals`: each
  student's record of each problem, per chapter and ref: how many answers,
  when they first answered and solved it, on which try, and how they marked
  themselves; every answer in order; and when they first opened each part.
- `study_time`, `sections_seen`, and `study_beats`: active seconds per
  chapter, level, and day, for reading and for each problem; when each
  section was first seen; and when each student's time was last counted.

The schema is versioned with `PRAGMA user_version` and migrates itself at
startup, one step at a time. A step that rebuilds a table runs with foreign
keys off and checks them before it commits, so a rebuild can't delete the
tailoring or progress that points at the table. Back up the `data` directory
with the rest of the VM, and take a copy before you deploy a release that
migrates the schema.
