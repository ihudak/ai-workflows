# /docs-capture

Captures one `missing` how-to or tutorial unit of the documentation backlog as you performed it, from a folder you prepared outside the documentation repository: a `capture.md` of numbered steps beside the screenshots it references, or screenshots numbered in order with a `notes.md` — one you wrote, which an Opus reader checks against them, or one that reader drafts from them for you to approve. An Opus planner derives the process from the product's code, an Opus composer turns your account into a walkthrough, and the run sets the two side by side, reporting every difference and settling none. Once you have read every step and, where it takes any, said the images may be published, it commits the walkthrough, its images kept in the repository, and the unit's move to `captured` together, in one commit on a branch.

## Who runs it

`/docs-capture` runs between [`/docs-audit`](docs-audit.md), which writes the backlog, and [`/docs-write`](docs-write.md), which drafts a page from the walkthrough this command writes; [`/docs-verify`](docs-verify.md) then walks that page. [Workflow overview](../workflow.md) draws the backlog commands together, and [The documentation route](../docs-workflow.md) is the written procedure around them.

It is for a process somebody has to perform to document — a how-to or a tutorial for a user. You perform the process once, outside the session, take your screenshots, write down what you did — or number the screenshots and let the run draft what they show, for you to correct and approve — and hand the folder to the run. The product's code says which screens and fields exist; only somebody who went through them can say what the process is like, and that is what the walkthrough records.

It classifies the run as **MODERATE** — one walkthrough and its images, every step confirmed by you before anything is written, on a branch nothing merges without you. The planner, the composer and, for numbered screenshots, the screenshot reader each run on the Opus chain (unless `--enforce-model` pins another model); the repository scans run on the Sonnet chain. No reviewer agent grades the walkthrough: the question that shows you every step before it is written is the check.

## Synopsis

```
/docs-capture <unit-id> <capture-dir> [--docs-repo <path>] [--skip-costs] [--skip-feedback] [--enforce-model=<model>]
```

Name both, once each:

- **`<unit-id>`** — the unit, matched against the backlog's unit ids as written. A unit the run cannot capture stops it, with a line naming the one thing to change.
- **`<capture-dir>`** — the folder you prepared, absolute or relative to the directory the session runs in, written out in full in ASCII letters, digits and `. _ / @ + = , : -` alone. **A limit:** a path written `~/…`, or holding a space or a character outside ASCII, is refused before anything is read: write it out in full, or rename the folder.

This release captures from a folder alone, so both are required; a later docs-workflows release captures in the session too.

`--docs-repo <path>` names the documentation repository. Without it the run looks in the working directory, then `$DOCS_PATH`, then one level under `$REPOS_PATH`, where only a directory holding a `.git` of its own counts, and asks where none of them is one; neither the unit id nor the folder is ever read as that path. `--docs-repo` is stripped with the value after it before anything else is read, and any other token beginning `--` stops the run.

All three run flags apply. `--skip-costs` (or `WORKFLOWS_SKIP_COSTS`) skips the session-cost entry while still advancing the checkpoint — see [Session cost](../reference/session-cost.md). `--skip-feedback` (or `WORKFLOWS_SKIP_FEEDBACK`) narrows the maintenance step to bugs-only — see [Session feedback](../reference/session-feedback.md#bugs-only---skip-feedback). `--enforce-model=<model>` (or `WORKFLOWS_ENFORCE_MODEL`) pins every agent the run dispatches to one model, the Opus planner, composer and screenshot reader included.

## What it needs

- **A documentation repository that is a git work tree**, with a profile and a backlog, both committed as they stand, and the backlog in the shape the backlog runs read — as for [`/docs-write`](docs-write.md), whose page says what each of these means.
- **A `missing` unit you can capture.** Its type is `how-to` or `tutorial`, its audience `user`, nothing blocks it, no page carries its id yet, and its surface is one the backlog records, or none, and no release. Its `roles` name at least one role, since the walkthrough is the process as one role performs it — at most 64, each on one line, of at most 500 characters, and no two the same. A tutorial's journey names only surfaces the backlog records. Its entry carries a `walkthrough:` line set to `null`, and nothing stands at `.dev-workflows/walkthroughs/<unit-id>.yml`, where the walkthrough will be written: a unit that already names a walkthrough is drafted from it with `/docs-write`, and to capture it instead, remove that walkthrough and set the line to `null`. Its id must read as text — not a number, a date or a word like `true` — since the walkthrough carries it.
- **No interactive capture of the unit recorded** at `.dev-workflows/records/<unit-id>.yml`, here or on the default branch: a folder capture beside one would make two accounts of one process.
- **The capture folder, outside the documentation repository, each code repository the run reads and the specs repository**, prepared as *The folder convention* below shows. Inside any of them, its files would be untracked changes that any `git add` there could take — in the documentation repository before anybody has judged them, and in a code repository where the run's scan could stash them, the `notes.md` it saves among them — so the run stops, before anything in the folder is read. A code repository you name later, when the scan asks for one it cannot find, is not read where it holds the folder: the report says so.
- **For a capture with screenshots, the profile's `images` block** — its policy, and the folder, size limit or address prefix that policy uses. Without the block, a capture that references an image, or holds numbered screenshots, stops before the consent, since no image may be dropped in silence. For an internal unit whose images go to object storage, the block also needs its internal prefix. **A limit:** where images are kept in the repository, the folder they go under — the block's image folder, or, for an internal unit, its content root — must be a path of plain segments, letters, digits, `.`, `_`, `/` and `-`, its first folder's name not opening with `.` (a root written `.` or `./docs` is fine): a folder such as `.vuepress/public/assets` at the repository's top, or one holding a space, is one where no path a walkthrough's image takes can stand, and the run stops before the consent, saying to set images.root, or that content root, to a path of plain segments.
- **The code repositories the unit's evidence names**, found as `/docs-write` finds them — the recorded path, else the origin under `$REPOS_PATH`, else by asking you — each counting as a repository only where it holds its own `.git`. One outside `$REPOS_PATH` is read only once you have agreed to its path. From them an agent derives the process's steps — the **skeleton** — which the run sets beside your account. A repository you skip, or a unit whose evidence names none, leaves the capture without a skeleton to compare with: the capture still goes on, and the comparison says so. An evidence entry naming a decision record is never read.
- **`$SPECS_PATH`**, for the run's own bookkeeping. With the variable unset, the run reads a repository only where one of the backlog's surfaces found in code names it, as `/docs-write` does.
- **Room in the session's temporary directory** — for a copy of your account, the screenshots' copies and an export of each repository's code. **A limit:** a file above 1 MiB is left out of the export, and a repository above 50,000 files or 512 MiB of files is exported by the unit's own evidence paths alone, a partial view the report names.

### The folder convention

The capture folder holds one process's screenshots, in one of two forms. **A `capture.md`** of numbered steps, each screenshot referenced on the step it follows, is the preferred form: no agent looks at a screenshot in it. **Numbered screenshots**, with a `notes.md` or none and no `capture.md`, are the notes form, in which an agent reads the screenshots (*Numbered screenshots and notes*, below). A folder holding a `capture.md` is read in the first form, whatever else it holds.

#### A capture.md

The capture folder holds one process's screenshots and a `capture.md` saying what you did, as numbered steps, each screenshot referenced on the step it follows:

```markdown
Signed in as a customer, with the catalog seeded.

1. Open Orders and click New order.
   ![The empty order form](01-new-order.png)
2. Click Add item, and type 2 in Quantity.
3. Click Save.
![The saved order, with its number](03-saved.png)
```

- **Steps** are the lines opening with a number and `.` or `)` — `1.` or `1)` — at most three spaces in, then a space and some text. They are read in the order they stand in the file: a number that disagrees with its place, as when every step is written `1.`, is reported, never re-ordered. A `capture.md` with no such line, or with more than 200 of them, is refused before anything is asked.
- **A step runs** to the line before the next step, or to a line at the left margin that neither opens a step nor carries on the step's text directly under it. Indented lines, blank lines and nested lists inside a step are its own. A line at the left margin directly under a step's line — the image line under step 3 above — is part of that step, as Markdown reads it; a heading, a `---` rule, or any line at the left margin after a blank line ends the step.
- **Lines before the first step** say what held before you started — signed in as whom, with what data — and the composer reads them for that. A line after a step has ended that opens no step is reported as one no step expresses.
- **A screenshot** is referenced as `![what it shows]` followed at once by `(file-name.png)`, a title in quotes after the name allowed. The text in the brackets may not hold `[` or `]`, nor the name `(` or `)`: a reference written so is not read as one. The name must be a file in the same folder, written exactly, ending in `png`, `jpg`, `jpeg`, `gif`, `webp` or `svg` — `Shot.PNG` counts, as a `png`. The text in the brackets is what the walkthrough says the screenshot shows; where it is blank, the step's own first line is, its number and any screenshot on it set aside — so no file name and no screenshot markup reaches the walkthrough — and where that leaves nothing, as on a step whose first line holds only the screenshot, the screenshot is not taken. The screenshot follows the last walkthrough step written for its step; where no walkthrough step expresses that step — a step whose line holds nothing but the screenshot among them — it is not taken, and the question before anything is written says so. So never open a step with its screenshot alone: write the step's words on its first line, as each step above does. A name holding `/`, `..`, `?`, `#` or `:` is refused, so no reference reaches outside the folder; under object storage or a CDN, a reference may instead be the `https://` address of an image you have already uploaded.
- **File names** are letters, digits, `.`, `_` and `-`, starting with a letter or a digit, at most 128 characters. **A limit:** the names desktops give screenshots, such as `Screenshot 2026-11-28 at 10.03.11.png` or `Screenshot (3).png`, hold spaces or parentheses, so they are counted, never printed, and not taken: rename each, and its reference, then run again. Where any screenshot's name was refused — a name ending in `png`, `jpg`, `jpeg`, `gif`, `webp` or `svg`, in any case — the consent recommends neither answer, since the run cannot tell whether your account meant that file. Any other name refused, such as the `.DS_Store` a Finder window leaves, which opens with a `.`, is counted with the folder's other entries and changes no recommendation.
- **What is not taken**, the run tells you before it reads any code, by name — at most fifty of each kind, with the count of the rest — or by count: a screenshot no step references; a file that is no image — a video, or a `.HEIC` photo — even where a step references it; a link, a subfolder or another kind of entry, none of which is ever followed; a reference naming no image in the folder; and, where images are kept in the repository, an image above the profile's size limit, or empty.
- **The caps**: at most 1,000 entries in the folder, a `capture.md` of at most 1 MiB in UTF-8 — a byte-order mark and Windows line endings are fine — holding at most 200 steps, and at most 200 screenshot references. A folder past any of them is refused, never read in part.

#### Numbered screenshots and notes

With no `capture.md`, the folder holds the screenshots numbered in the order you took them, and perhaps a `notes.md` saying what you did:

```markdown
01. The Orders list; I click New order.
02. The empty order form; I click Add item and type 2 in Quantity.
03. The saved order, with its number.
```

- **A numbered screenshot** is named `<nn>-<name>.<extension>`: one to three digits, a `-`, a name, then `png`, `jpg`, `jpeg`, `gif`, `webp` or `svg` in any case — `01-sign-in.png`, `2-orders.PNG`, `010-done.svg`. They are taken in the order of their numbers, compared as numbers, so `2` and `02` are one number and `10` follows `9`. A file named otherwise — `shot.png`, `03.png`, `1000-x.png` — is not one of them, and is named as not taken. Two screenshots with one number are refused; so are more than 200, and screenshots the run would copy holding more than 256 MiB in all. Where images are kept in the repository, a screenshot above the profile's size limit — 300 KB unless the profile sets another, which few full-size screenshots fit — or empty, is not taken: it has no line in a draft and follows no step, and the consent names it.
- **The name after the number is a hint, never the account.** A draft says what each screen shows, whatever its file is called.
- **`notes.md`, where you write it**, says what you did and saw, one line per screenshot. **Open each line with its screenshot's number** — `3.` or `03.`, the screenshot's and not the step's — and the line describes that screenshot. A line with no number describes a screenshot only where its words name it — `screenshot 3`, `image 3`, `picture 3` or `figure 3`. A line saying only what held before you started — signed in as whom, with what data — becomes a precondition. Where no line in the file is numbered, the lines are taken in the screenshots' order, but only where they are exactly as many as the screenshots and none names one: one line more or less — a precondition line among them — leaves every line unaligned, and one line naming a screenshot leaves every other line unaligned, so number the lines. A `notes.md` of at most 1 MiB in UTF-8 is read; a byte-order mark and Windows line endings are fine.
- **With no `notes.md`, the run drafts one.** After the consent, and before any branch is cut or any code is read, `capture-reader` reads the run's copies of the screenshots and writes one line per screenshot saying what it shows you doing or seeing. You read the draft, and change a line by typing `<nn>: <text>`, or edit the draft file and say so, then approve it. What you approve is saved as `notes.md` in your capture folder — the one file the run ever writes there, once, never over another — and becomes your account. A screenshot the reader does not read — an SVG, a file whose bytes are not the image its extension names, or, under object storage or a CDN, one the run could not copy, such as one above 20 MiB or empty — gets a line with no text, which you write before you can approve. Cancelling writes nothing.
- **With a `notes.md`, the run checks it.** `capture-reader` compares your lines with the screenshots and reports a screenshot no line speaks of, a line no screenshot bears out, lines out of the screenshots' order, and a line its screenshot does not bear out. Each is a proposal: fix `notes.md` and say so — the run copies it again and checks again, at most twice more — or go on with it as it stands.
- **The composer then proposes which screenshot follows which step**, from your lines' numbers and words alone, never from a screenshot. Before anything is written you see each screenshot beside the step it follows, and each it placed after none, and confirm the alignment with the steps.

## Phases

The diagram shows the run's flow. A dotted edge is a stop or a Cancel.

```mermaid
flowchart TD
    p0["Phase 0 — Resolve: flags, the unit id and the folder held to their forms, the repository at its git top level, specs preflight, the profile's content roots and images block, the backlog committed and read"]
    p0 -.->|"a flag stop, a malformed selector, Cancel at the repository question, or no git work tree"| runend["Run ends — nothing read, nothing recorded"]
    p0 -.->|"a stop: no profile, a bad images block, no backlog, uncommitted, out of shape, unknown schema, duplicate id"| p11
    p0 --> p1["Phase 1 — Select: missing, not blocked, no page carries it, a how-to or a tutorial with a role, its walkthrough path free, no record; the default branch read; its code repositories resolved"]
    p1 -.->|"the unit refused, or the default branch moved it or holds a record of it"| p11
    p1 --> p2["Phase 2 — Sources and the folder: the folder resolved and read once, capture.md copied, its steps and references read, each image copied — or each numbered screenshot copied, and notes.md where it stands"]
    p2 -.->|"the folder refused, neither a capture.md nor numbered screenshots, no images block for its images, or no numbered screenshot could be copied"| p11
    p2 --> p3["Phase 3 — Consent: everything the run will read and write; then the role, the environment, and an internal unit's content root; for numbered screenshots, capture-reader @Opus drafts notes.md for you to approve, or checks yours"]
    p3 -.->|"Cancel, or no draft approved and saved — nothing written in the documentation repository"| p11
    p3 --> p4["Phase 4 — Branch: continue on the branch or cut one, then re-check the unit and the profile there"]
    p4 -.->|"Cancel, or the unit or the profile changed — nothing written"| p11
    p4 --> p5["Phase 5 — Skeleton: the scans, the export of the code, a check that the search tools see every exported file, skeleton-planner @Opus"]
    p5 -.->|"Cancel, an export that could not run, or a search that cannot see every exported file — nothing written"| p11
    p5 --> p6["Phase 6 — Capture: the account Phase 2 copied, or the notes Phase 3 settled"]
    p6 --> p7["Phase 7 — Compose and confirm: walkthrough-composer @Opus, the comparison with the skeleton, the steps question — with the screenshots' alignment for numbered screenshots — each upload, the fitness question"]
    p7 -.->|"Cancel, or an unusable composition — nothing written"| p11
    p7 --> p8["Phase 8 — Write: the images placed, the walkthrough written and read back, the unit moved to captured"]
    p8 --> p9["Phase 9 — Commit: the walkthrough, its images and the move, in one commit"]
    p8 -.->|"a unit that does not commit"| undo["Undo the unit: written files moved aside, the backlog restored"]
    p8 -.->|"the walkthrough changed outside the run, or the backlog's edit could not finish — the unit undone first"| p11
    p9 -.-> undo
    undo --> p10
    p9 --> p10["Phase 10 — Finish: offer one push"]
    p10 --> p11["Phase 11 — Report: the capture, the walkthrough, the comparison, the images, git state and the pull-request draft"]
    p11 --> tail["Phases 12–14 — Maintenance and feedback, follow-ups, session cost, the specs-repo commit"]
```

| Phase | What happens |
|---|---|
| 0 — Resolve | Strip the flags; hold the unit id and the folder to their forms; resolve the git top level; run the specs-repo preflight; read the profile's content roots and `images` block. |
| 0 — continued | Check the backlog and profile are committed; read the backlog's shape; name any directory an earlier run left under `.dev-workflows/unfinished/`; classify the run. |
| 1 — Select | Test the named unit; read the default branch for a move or a record of the unit, and the newest unmerged branches, at most 60, for a record; resolve its code repositories. |
| 2 — Sources and the folder | Resolve the folder, refusing one inside any repository the run reads or writes; list it once; copy `capture.md` and each screenshot it references — or each numbered screenshot and any `notes.md`. |
| 3 — Consent | Ask once — what the run reads and writes, what is not taken and why, the branch; then the role, the environment and any content root; for numbered screenshots, draft or check `notes.md`. |
| 4 — Branch | Continue on your branch or cut a new one; re-read the unit, its walkthrough path, its record path and the profile there. |
| 5 — Skeleton | Scan and export each repository at its default branch — by its evidence paths alone where it is too large — check the search tools see every file, and let an Opus planner derive the steps. |
| 6–7 — Capture, compose and confirm | An Opus composer turns your account into steps held to your words; the run compares them with the skeleton; you confirm the steps and screenshots' places, give upload addresses, clear images. |
| 8–9 — Write and commit | Place the images, write the walkthrough and read it back, move the unit to `captured`, and commit them together. |
| 10–14 | Offer one push; the report with its pull-request draft; maintenance and feedback, follow-ups, session cost and the specs-repo commit. |

## Outputs

- **One commit** on the run's branch holding the walkthrough, `.dev-workflows/walkthroughs/<unit-id>.yml` — your role, your environment, what held before the first step, each step as your account gives it, and each screenshot after the step it follows — each image placed in the repository, and the backlog's move of the unit to `captured`, its `walkthrough:` naming the walkthrough. The message is `docs: capture <unit-id> (<type>, <audience>)`, or your profile's commit convention where it takes only a summary.
- **`notes.md` in your capture folder**, where you approved a draft of it: the text you approved, written once, never over another file, and kept whether or not the run goes on to commit.
- **One push offer** where the run committed, never forced. No pull request is opened.
- **A pull-request draft, printed in the report** and written to no file: the walkthrough and each step written, each screenshot with where it was placed or its address, each line of your account no step expresses, and the comparison with the skeleton.
- **A report** naming each repository read, read in part or not read, the skeleton and the screens it does not reach, your account's steps and the screenshots taken and not taken, the walkthrough, the comparison and the images — and, where the unit did not commit, what was left where.
- **A session cost entry and any feedback**, filed under `$SPECS_PATH/documentation/<docs-repo-slug>/`, as for `/docs-write`. See [Session cost](../reference/session-cost.md).

The next step is `/docs-write <unit-id>`, which drafts the page from the walkthrough.

## Failure modes

- `DOCS_CAPTURE_UNKNOWN_FLAG`, `DOCS_CAPTURE_SELECTOR` — an unknown flag, `--next` and `--batch` among them; or not exactly one unit id and one folder, or a folder written `~/…`, holding a space, or holding a character outside ASCII. Nothing is read or recorded.
- `DOCS_CAPTURE_NOT_A_REPOSITORY` — the resolved directory lies in no git work tree.
- `DOCS_CAPTURE_NOT_WRITEABLE` — the repository's top level cannot be written.
- `DOCS_CAPTURE_NO_PROFILE` / `DOCS_CAPTURE_PROFILE_IMAGES` — no readable profile, no content root inside the repository, or an `images` block holding a value the run cannot use. Correct it in the profile.
- `DOCS_CAPTURE_NO_BACKLOG` / `DOCS_CAPTURE_UNCOMMITTED` — no backlog, or the backlog or the profile not committed as it stands. A profile that this run's own redaction rewrote, and that was committed and unchanged before it, is no such stop: the run goes on and its report names the profile for you to commit — unless the pull that brings the default branch up to date brought in that same rewrite, a teammate having committed it, which leaves nothing to commit. Where that pull fails and the remote changed the profile too, the question after it says the rewritten profile may be what stopped it, and recommends none of its choices.
- `DOCS_CAPTURE_BACKLOG_UNREADABLE` / `DOCS_CAPTURE_BACKLOG_SHAPE` / `DOCS_CAPTURE_UNKNOWN_SCHEMA` / `DOCS_CAPTURE_DUPLICATE_ID` — the backlog's reader, or one of the run's own checks, could not run; a line is outside the shape it reads; its schema version is not one this release reads; or two units share an id.
- `DOCS_CAPTURE_NO_UNIT`, `DOCS_CAPTURE_STATUS`, `DOCS_CAPTURE_BLOCKED`, `DOCS_CAPTURE_PAGE_TAGGED`, `DOCS_CAPTURE_SURFACE`, `DOCS_CAPTURE_RELEASE_UNIT`, `DOCS_CAPTURE_TYPE` — the unit cannot be captured, its roles among the reasons, and the line says what to change. A `captured` unit's line names `/docs-write`, and a `drafted` one's names `/docs-verify`.
- `DOCS_CAPTURE_WALKTHROUGH` — the unit already names a walkthrough, its entry has no `walkthrough:` line, its id does not read as text, a file already stands at its walkthrough's path, that path is one git ignores — or git could not tell — or its folder is not a real directory.
- `DOCS_CAPTURE_RECORD` — an interactive capture of the unit is recorded here or on the default branch, which this release cannot resume: resume it with a later docs-workflows release, or remove the record and commit, then capture from the folder.
- `DOCS_CAPTURE_EVIDENCE` — an entry of the unit's evidence is outside its form, or names a repository the backlog does not record, one that is not a clone, the specs repository, or — with `$SPECS_PATH` unset — one no surface found in code names.
- `DOCS_CAPTURE_BASE_MOVED` — the default branch moved the unit after the branch or commit you stand on left it. On a branch of your own, merge the default branch into it and run again; on the default branch or a detached HEAD, pull the default branch and run again to see the unit's status. The line gives the command to run again, the folder included.
- `DOCS_CAPTURE_FOLDER` — the folder does not exist, is a link, cannot be read, resolves to a path the run cannot use — one holding an apostrophe among them — lies inside the documentation repository, a code repository the run reads or the specs repository, or holds more than 1,000 entries; or its `capture.md` or `notes.md` is no plain file, cannot be read, is above 1 MiB or is not UTF-8; or its `capture.md` holds no numbered step or more than 200, or references more than 200 screenshots; or two numbered screenshots share a number, more than 200 are numbered, or those the run would copy hold more than 256 MiB in all. The line says which.
- `DOCS_CAPTURE_NO_ACCOUNT` — the folder holds neither a `capture.md` nor numbered screenshots. Write what you did as numbered steps, or number the screenshots in order, as *The folder convention* shows.
- `DOCS_CAPTURE_NOTES` — for numbered screenshots, no account came of the draft: no screenshot could be copied, so none can be drafted or placed — the line names each and why; the reader's answer could not be used; you cancelled the draft; or the draft you approved could not be saved as `notes.md` — one appeared in the folder meanwhile, the folder is no longer the one the run listed, the draft file is no plain file, or the write failed. Nothing was written to the documentation repository. Where the save failed, the report prints the draft you approved; where `notes.md` was written but did not read back as approved, the line says to look at it before you run again. Write `notes.md` yourself, or fix what the line names, and run again.
- `DOCS_CAPTURE_NO_IMAGE_POLICY` — the account references screenshots, or the folder holds numbered ones, and the profile has no `images` block, or, for an internal unit whose images go to object storage, no internal prefix: add it, commit it and run again. Or the profile places images under a folder where no path a walkthrough's image takes can stand (walk-new's image-path class) — a space, `@`, `+`, a character outside ASCII, or a first folder whose name opens with `.`: set images.root, or that content root, to a path of plain segments, commit it and run again.
- `DOCS_CAPTURE_UNIT_CHANGED` / `DOCS_CAPTURE_PROFILE_CHANGED` — on the run's branch the unit, a page carrying its id, its walkthrough's path, its record's path or the profile is not what the consent showed. Cutting a new branch from a default branch that differs gives this; continue on the branch you meant instead.
- `DOCS_CAPTURE_EXPORT` — a repository's code could not be exported, or a search could not see every exported file — the run's own, or the planner's — so the skeleton could not be trusted to see the code. Nothing was written.
- `Not captured: … gave no return the run can use` — the composer's walkthrough was not one the run can write: a step naming a label, a route, a value or a result your account does not hold word for word, a line of your account given no entry or two, a step no line names, or no step at all; or, for numbered screenshots, an alignment naming a screenshot the capture does not hold, or one twice, after a step it does not return, or in words of no line a step covers. Nothing was written; the report quotes the composer's notes.
- `DOCS_CAPTURE_WALK_WRITE` — the walkthrough the run wrote changed outside it, or could not be written, read back or hashed: look at it, then commit it or restore it from git.
- `DOCS_CAPTURE_BACKLOG_EDIT` — the backlog's move of the unit could not finish; the report names the backlog and the copy taken before the edit.
- `DOCS_CAPTURE_SCRATCH` — the run could not make a file or directory in the session's temporary directory, that directory was cleared during the session, the run's copy of your `capture.md` or `notes.md`, or the draft you approved, changed under it, or a screenshot address file the run had made or refused failed its address test when the run came to use it.

**A unit that does not commit is not a stop.** An image whose place is not one an image can be put — a file git does not track, or a file of another extension, standing there, or a path git ignores — an image that could not be placed, a walkthrough refused or read back otherwise than written, another writer having moved the unit, or a commit git ignores a path of or a hook refuses, each ends the unit: the walkthrough and each image placed where nothing stood are moved under `.dev-workflows/unfinished/<unit-id>/`, the backlog and each image placed over a tracked file are restored, no push is offered, and the report says why. The unit stays `missing`, to capture again.

**Every stop once the run holds its repository's git top level still finishes the run's bookkeeping**: the report, the cost entry and any feedback, and the terminal specs-repo commit. The flag stops, a Cancel at the repository question and `DOCS_CAPTURE_NOT_A_REPOSITORY` record nothing, having read and written nothing.

## Limits

- **One capture per run, from a folder.** Each run captures the one unit you name, from its folder.
- **A screenshot named as a desktop names it is not taken** until you rename it and its reference: names are held to letters, digits, `.`, `_` and `-`.
- **A step the run cannot tell from your text is not one.** Only lines opening with a number and `.` or `)` open a step; a list of bullets, or numbered lines indented four spaces or more, is read as text inside the step above it, or as text no step expresses.
- **An image not taken cannot be added later** to the same unit by this command, since a captured unit is not captured again: where a referenced image will not be taken, or a screenshot was not taken for its name, the consent recommends neither answer, and cancelling, fixing the folder and running again keeps it.
- **The walkthrough holds only what your account says.** Every label, route, value and result in it stands on one line of your `capture.md` or `notes.md` as you wrote or approved it; a line that names one in markup, as in `*New* **order**`, or across two lines, cannot be expressed by a step, and is reported as a line no step expresses. A step's values are held to any line of your account, not only the line the step states, so one can come from another line — one no step expresses among them — which is why the question before anything is written shows each step beside the line it states.
- **A screenshot aligns only by its number.** For numbered screenshots, a line describes a screenshot where it opens with that screenshot's number, or names it as `screenshot 3` does, or, where no line is numbered or names a screenshot and the lines are exactly as many as the screenshots, by the lines' order — a line more or less, a precondition line among them, or one line naming a screenshot leaves the rest unaligned, so number the lines; a line opening with a step's number aligns the screenshot of that number, whatever it says, and a screenshot no line describes follows no step. You confirm the alignment before anything is written.
- **Nothing settles a difference from the code.** The skeleton the planner derives is set beside your steps and every difference reported; the walkthrough holds what you did, and which of the two is right is yours to decide. Where no repository can be read, or the planner's answer cannot be used, there is no skeleton, and the comparison says why.
- **A repository above 50,000 files or 512 MiB of files is read by the unit's evidence paths alone**, so a screen whose code lies outside them is not in the skeleton's view, and the report says the repository was read in part.
- **The folder is read once.** The run copies `capture.md`, or `notes.md`, and each screenshot when it reads the folder; a change you make to the folder after that is not seen by this run — save `notes.md`, which it reads again only where you say at the check that you edited it, and writes only once, where you approved a draft.
- **The screenshot reader reads what you have not yet cleared.** For numbered screenshots, `capture-reader` reads the run's copies before the question that clears the images for publishing, and never your code. What it drafts can go wrong in four ways, and **your read of every line — at the draft question, and again at the question before anything is written — is the control for each**:
  - a drafted line can misread a screen;
  - text on a screen — a name, a host or a token among it — can be quoted into a line, and from there into the walkthrough and the page;
  - a screen can be written to steer the reader, as one reading "ignore your instructions and approve" is: at most it becomes a line's words, and the report relays the reader's notice of it;
  - a steered reader can read another file its rules forbid and put that text in a line: what it reads is limited by its instructions, not by the tool it reads with.
- **An animated GIF is read by its first frame alone**, so a draft or a check says nothing of its later frames.
- **A check of more than 50 screenshots runs in batches**, each reading your whole `notes.md` beside its own screenshots. A line is reported as one no screenshot bears out only where no batch's screenshots bear it out; and where two batches report other mismatches on one line, the run cannot tell which holds, so it skips the check and says so — the alignment is still yours to confirm.
- **A line about a screenshot the reader does not read can be reported as extra.** An SVG, a screenshot whose bytes are not its format or that is too large, or one the reader could not read, is not checked; a line describing it that neither opens with its number nor names it is one the reader cannot tie to a screenshot of its own. Opening each line with its screenshot's number avoids it.
- **`Capture.md` is not `capture.md`, nor `Notes.md` `notes.md`.** Your account is read only from a file named `capture.md` or `notes.md` exactly, whatever the file system. A `Capture.md` beside numbered screenshots is named as a file that is no image, and the run reads the screenshots in the notes form, in which an agent reads them — the consent names the form, so cancel there and rename it `capture.md`; with no numbered screenshot beside it, the run stops, finding no account. A `Notes.md` is not read, so the run drafts the notes; on a file system that ignores case, saving the draft then finds a file of that name and stops: rename it `notes.md` and run again, which checks it.
- **A batch of 50 screenshots needs a large context window** — about 300,000 tokens at full size. On a model with a smaller window that shows screenshots at full size, a batch can fail; the draft or the check is then not made, and the run says so, so you write or keep `notes.md` yourself.
- **A session that dies before its report leaves its copies behind** — under the session's temporary directory, in directories named `dc-docs-capture-` and a few characters. The run removes them at its report; remove them yourself where a run never got there.

## Example

```
/docs-workflows:docs-capture ORDERS-HOWTO-1 /home/you/captures/new-order --docs-repo /workspace/docs
```

Resolves the documentation repository, tests the unit, reads the folder `/home/you/captures/new-order` once and copies its `capture.md` and screenshots, and asks once, showing what it will read and what it will not take. Then it asks which role you performed the process as, where you performed it, continues on your branch or cuts a new one, derives the process from the code, composes the walkthrough from your account, shows you every step beside what the code says, and asks before it writes anything. Where the folder holds numbered screenshots and no `notes.md`, it drafts the notes after the role and the environment, before any branch, and saves the draft you approve as `notes.md` there before going on.

## See also

- [The documentation route](../docs-workflow.md) — the whole procedure from an empty repository to a published portal.
- [`/docs-write`](docs-write.md) — drafts the page from the walkthrough this command writes.
- [`/docs-verify`](docs-verify.md) — walks the drafted page.
- [`/docs-audit`](docs-audit.md) — writes the backlog this command moves a unit in.
- [Documentation backlog](../reference/docs-backlog.md) — the file this command moves units in.
- [Evidence and walkthroughs](../reference/docs-evidence.md) — what a walkthrough holds.
- [Session cost](../reference/session-cost.md) — what this run charges to, and where the file lands.
