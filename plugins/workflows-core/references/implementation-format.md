# Implementation record — Shared Reference

The shape of `implementation.md`, the file `/implement` appends to when it finishes work for a keyed
run, and the commit convention that makes work findable when the plugin was not the one that did it.
Design authority: `docs/superpowers/specs/2026-08-31-specs-native-pipeline-design.md` §7.3 and §7.3.1 (removed from the tree 2026-09-23; `git show 62e791e8:docs/superpowers/specs/2026-08-31-specs-native-pipeline-design.md` retrieves it).

**Written by `/implement`. Read by `/document` and `/release-notes`**, which hand the refs it records
to `diff-summarizer`; and, for whether it holds a block (§1) or for the repositories its entries
name, by `references/epic-picker.md`'s ● marker, `/ready`, `/specify`, `/epics` and `/document`,
whose keyed run puts its nothing-built question where no record in its scope holds a block and its
commit scan finds no commit; and, for the
date each block's heading carries and the instant its `at:` gives it (§1), by §5's order of blocks (*Latest, earlier and earliest*), and by `/dev-workflows:ready`'s
*Delivery verified* and *Release Preparation* tests (its Phase 1 steps 2b and 2c), which count a
block dated later — by instant where both carry one, else by date — than the PRD's conformance
record, or than a release-preparation draft, as work implemented since; and, for the
branch that carries a unit's work and whether it has merged, by the consumers of §5's `unit-branch`,
which §5 names. §3's commit
convention is a separate thing with a wider writer set — all three of the commands that change code
— and §3 says how each of them writes it.

## 1. The block

One `## <YYYY-MM-DD> — /implement` block per run that committed (below), with one entry: the code repository the run branched, its `repo:` that repository's `<repo-slug>` (`workflows-core:components` §1) — the name `/docs-workflows:document` and `/docs-workflows:release-notes` resolve against their slug→clone maps — or, where it has no `origin` and so no slug, its top-level directory's name, which no such map resolves. A change another code repository needed is a later run from there, with a block of its own. A block appended before `dev-workflows` 4.7.0 may carry one entry per repository that run touched, and a reader takes every entry. For example:

```markdown
# Implementation — ACME-77-01 order intake

## 2026-08-31 — /implement
- repo:    orders-service
  branch:  feat/ACME-77-01-order-intake
  base:    main
  commit:  a3f91c2
  pushed:  true
  at:      2026-08-31T14:02:11Z

## 2026-09-02 — /implement
- repo:    billing-api
  branch:  feat/ACME-77-01-order-intake
  base:    main
  commit:  7be0d41
  pushed:  false            # local only — resolvable on this machine
  at:      2026-09-02T09:47:30Z
```

**Each entry `/implement` writes carries `at:`**, after `pushed:` and before any `accepted:` (below): the instant Phase 4.7 appends the block, in UTC, exactly `^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$`, written by pasting the output of `date -u +%Y-%m-%dT%H:%M:%SZ` verbatim. The instant is taken when the block is written, so it is never earlier than the work the block records. The heading keeps the writer's own date, so its day and the instant's can differ. A value that does not match the pattern — hand-typed, in an offset form, truncated — is no instant, and it never makes the block unreadable. Nor is a value that names no real UTC time, where `python3 -c 'import sys,datetime; datetime.datetime.strptime(sys.argv[1],"%Y-%m-%dT%H:%M:%SZ")' "<value>"` exits non-zero, as it does for `2026-11-12T25:00:00Z`. A block's `at:` is held to those two tests alone: `/dev-workflows:ready` trusts one later than the instant its own run started, since such a value can only make the block read as later, which asks for a re-run. **A block's instant** is the valid `at:` its entries carry, where every entry carries the same one; otherwise the block has none. Only a block with several entries can differ that way: one appended before `dev-workflows` 4.7.0 may carry one entry per repository (above), and an `at:` only where a hand edit put it. A block written before `dev-workflows` 4.63.0 carries no `at:` unless a hand edit put one there; a block with none has no instant. The field's readers are `/dev-workflows:ready` (Phase 1 steps 2b and 2c) and §5's *Latest, earlier and earliest*, which orders blocks by it for every consumer of `unit-branch` and of the merged test. No other reader takes the field.

**Append-only.** No command edits or removes a block, and a re-run adds a block rather than
replacing one. This is the shape `grounding/baselines.md` already uses, one layer up. The one hand
edit this file names is the operator's move below.

**An entry may carry `accepted:`** — the lineage links the run went on past when `workflows-core:document-lineage` §6 asked, each an upstream's path and the blob accepted, indented under the field:

```markdown
## 2026-11-03 — /implement
- repo:    orders-service
  branch:  feat/ACME-77-01-order-intake
  base:    main
  commit:  c41d9e0
  pushed:  true
  at:      2026-11-03T15:20:04Z
  accepted:
    - path: specifications/PRD-ACME-77-checkout/prd.md
      blob: 9f2c1e7a4b0d8c3f6e5a1b2c3d4e5f6a7b8c9d0e
```

Only `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/lineage.py" accept` writes it, into the block the same run has just appended — part of writing that block, not an edit of a written one — and only `document-lineage`'s check reads it, from every block, so an acceptance an earlier run recorded stays honoured where it sits. It lives in the block, never in a frontmatter: `workflows-core:specs-repo-git` settles this file as a set of blocks and refuses a header the two sides changed differently. No other reader of this file takes the field.

**A record is present only where it holds a block.** Every reader that tests whether a folder has a
record — `/implement`'s ● marker (`references/epic-picker.md`), `/ready`'s artifact inventory, and
any other — tests whether its `implementation.md` holds at least one `## <YYYY-MM-DD> — /implement`
block. A file holding only its heading records nothing, which is what a PRD folder's file is left
as when its one block is moved out (below).

**Where it lives: in the folder of the unit the run implemented.** `/implement` implements one unit
per run — an Epic, whether its address named the Epic's folder or the run chose the Epic under a
PRD address, or a broad PRD-level slice — and the record is that Epic's folder's, or the PRD
folder's for the slice. A file the run creates opens with `# Implementation — <key> <slug>`, the
key and slug of the folder it sits in. **A block names no unit**: nothing in the shape above says
which, so the folder is what attributes a block to one, and no reader infers a unit from a branch
name. That is what lets an Epic-level reader read its Epic's record alone, the picker mark an Epic
done from its own folder, and a PRD-level reader take the PRD folder's record and every Epic's
under it.

**A block an earlier run left in the PRD folder for an Epic is the PRD folder's.** Until
`dev-workflows` 4.1.2 `/implement` wrote into the folder its address resolved, so a PRD-addressed
run that chose an Epic — through its picker, or as the PRD's only Epic — appended its block to the
PRD folder's record. That block says nothing of the Epic, so it is read as every PRD-folder block
is: by a PRD-level reader, and by no Epic-level one. No run moves or copies it — the file is
append-only — and the picker's ● marker, which reads the Epic's own folder, does not count it.

**Until that block is moved, the Epic reads as not implemented to everything Epic-level.**
`/implement`'s picker lists it as not started, ○, a row the default cursor can take, where its
`specification.md` and `design.md` are both on the default branch, and otherwise leaves it out,
naming what it needs first; `/ready` derives its phase from an Epic folder holding no record; an
Epic-level `/document` or `/release-notes` reads none of its refs, and an Epic-level `/document`
whose commit scan finds no commit for the Epic's tokens puts its nothing-built question, *Stop*
recommended, the lines above it and the line *Stop* prints naming the move below; and §5's `unit-branch` answers
`none` for that Epic, so no consumer of it finds the Epic's branch. **Population: every Epic
implemented under a PRD address before `dev-workflows` 4.1.2.** And where the PRD folder also holds
a flat `specification.md` on a PRD that is not multi-component, or one the 0-Epic override built whole, a PRD-level `/ready` counts the block as the **broad PRD-level slice's
own record** (on a multi-component PRD, `${CLAUDE_PLUGIN_ROOT}/references/components.md` §3, a PRD-folder block is what marks the PRD as built whole by the 0-Epic override, so `/ready` reads the PRD as that slice and counts the block toward it — a leftover block for an Epic is therefore moved before a multi-component PRD's readiness is read), the PRD folder's record being the slice's — which moves the slice to *In Progress*
only where the PRD folder also holds a `design.md`, since `/ready` Phase 3(0) takes the furthest
rung whose expected artifacts all exist and the lower rung where they straddle
(`dev-workflows:workflow-states`, the Epic ladder); `/implement <PRD>` counts it the same way, and asks before it implements that slice again where the slice is the one unit left (`/implement` Phase 0). **Population: every PRD folder holding both a
flat `specification.md` and such a block, from `dev-workflows` 4.1.2, whose `/ready` is the first to
read that record.**

**The way out is the operator's: move that block by hand — cut it from the PRD folder's
`implementation.md` and append it to the Epic folder's**, creating the Epic's file where the folder
has none, under the heading a run would write: `# Implementation — <key> <slug>` with the Epic
folder's key and slug. Append-only binds the commands that write this file, not the operator, and
the move edits no block: it changes only the folder that attributes the block, which is the job
this section gives the folder. **A move, not a copy**: a copy left in the PRD folder is harmless to
the diff readers, since a read that takes both records counts the ref once (§4), but `/ready` still
counts it toward the broad slice where it carries one.

**Which block is the Epic's is not written anywhere, so it is read off the code.** A block names no
unit, and before `dev-workflows` 4.1.2 the commit it records carried the PRD's key in its subject
too (§3), so neither the block nor its commit subject says which unit the work was for. The
operator identifies it by what the commit changed: `git show <commit>` in the repository the entry
names, read against the Epic's own `specification.md`. **A block that cannot be attributed that way
stays where it is and stays the PRD folder's** — a block moved on a guess attributes work to an
Epic that did not get it, and every Epic-level reader then reports it as that Epic's.

**Branch for convenience, commit for durability.** A merged branch is usually deleted, so the record
names the commit as well — the one commit `/implement` Phase 4.6 made for the run. A run that committed nothing — `--no-commit`, or a commit that did not land — writes no block (from `dev-workflows` 4.36.0; an earlier `/implement` appended one with `commit: null`, which no reader here defines and which the operator may delete by hand, as the move below is a hand edit too). After a merge
commit or a fast-forward that commit is reachable from the base; after a squash or a rebase merge the
base holds a copy of the change rather than the commit, so once the branch is deleted no branch
reaches it and it survives only while a clone still holds it — which is why `diff-summarizer` falls
back to a key-commit search there, where its caller supplies keys — `/document` does; `/release-notes`
does not, and there the element comes back unread. Whether a block's work has merged, by either
route, is §5's merged test, and which branch carries it now is §5's `unit-branch`. `diff-summarizer` accepts the branch or the commit, and recording
both is what makes the file survive branch cleanup; how it reads a commit that has already landed on
the base is that agent's own rule.

**`pushed:` is recorded, not assumed.** A later run reading `pushed: false` says *"this was never
pushed"* rather than reporting an empty diff against a ref the remote does not have.

## 2. What it does not hold

**No summary of what was implemented.** A summary is a *description*, and `references/source-truth.md`
exists because descriptions drift from the code they describe — one here would be a new, unverified
description sitting in a folder of grounded artifacts, with nothing to check it against.

A ref cannot drift. Git resolves it or it does not, and either answer is true.

**Two limits, and the second is narrower than it used to be:**

- **`/implement` in direct mode writes nothing** — no address, no folder, nothing to append to. A
  directly-implemented change has no block, exactly as before.
- **This file records only what the plugin did.** Work done by hand or by another tool leaves no
  block — which is why it is not the only source. §3's convention and the scan that reads it recover
  that work, and §4 says how the two are combined.

## 3. The commit convention — and who actually writes it

**The key goes where a human will see it and copy it.** Who writes it is narrower than it first
appears, and the difference matters:

| Command | What it does with the code | What it does about the convention |
|---|---|---|
| `/implement` | branches, then commits and pushes through `dev-workflows:code-handoff`'s `finish-code-branch` (Phase 4.6) | **writes the subject itself** |
| `/upgrade` | branches, commits each component in step 6.5, pushes once in step 7.5 | **writes the subject itself**, with no key: it takes no address, so its run is keyless (`/upgrade` Phase 0) |
| `/vuln` | `vuln-fixer` branches and applies the fix; the orchestrator commits and pushes in Step 3.9, using its own template | **writes the subject itself**, from the template in `/vuln`'s Git Workflow |

**All three write the subject — `/upgrade` with no key to put in it — and the history is worth keeping** because it explains why the convention is
also *documented* rather than merely emitted. Until `code-handoff.md` existed, `/implement` and
`/upgrade` left the working tree dirty and could only ask the operator to name the key — strictly
weaker than doing it, and a command that does not commit cannot write a commit subject. That is no
longer any command's situation: the commit is prompt-free (`code-handoff.md` §1 rule 5), so a run
ends uncommitted only by choice — it typed `--no-commit` — or where no commit could be made — for example a failed
gate or a hook rejection (`code-handoff.md` §2.1 and §2.3 respectively, each reported on a
`NOT committed` line, §3.1). The convention still needs to be
written down, because the people whose commits the §4 scan has to find are mostly not running the
plugin at all — which is what `docs/reference/commit-convention.md` is for.

- **The commit subject ends with `[<key>]`** — `feat(orders): add order intake [ACME-77-01]`.
  **The key is the unit's** — the Epic's wherever the run implemented an Epic, even one
  `/implement` chose under a PRD address, and otherwise the folder the address resolved: the folder
  §1 puts `/implement`'s block in, so a commit is found by the same key as the record beside it.
- **A `Work-Item: <workitem_key>` trailer**, when that unit's folder carries one
  (`references/prd-format.md`). Never invented; the trailer is simply absent when the field is.
- **The branch carries the key too** — `<prefix>/<key>-<slug>`, per `references/branch-naming.md`,
  the same unit's key. That is a recovery path for a **person** reading the log or the branch list,
  never for §4's scan: a key inside a branch name is followed by `-` and the slug, and §4 matches a
  token only as a whole key, so the scan never reads one there.

**In the subject rather than a trailer, and that is the whole point.** A trailer does not survive
`git log --oneline`, so it is invisible to the person deciding what their own commit should look
like — and people copy the shape of the commits already in the log. A convention stated only in a
trailer is a convention nobody sees.

**The convention is documented as a convention**, in `docs/`, not merely implied by what the plugin
emits: a contributor who has never run `/implement` still has to be able to write a commit the scan
can find.

## 4. Reading it — the two sources, and their boundaries

A consumer combines **this file's blocks** with a **scan of commit messages** for the identifiers
the run already holds:

```
git -C <repo> log --no-merges --extended-regexp --regexp-ignore-case \
    --grep='(^|[^A-Za-z0-9_-])<key>([^A-Za-z0-9_-]|$)' \
    --grep='(^|[^A-Za-z0-9_-])<workitem_key>([^A-Za-z0-9_-]|$)'
```

over the repositories this file names — or, when it names none, the repositories resolved from
`$REPOS_PATH`, never the specs repository, whose commits carry the tokens by the family's own
conventions — with one `--grep` for each key and each `workitem_key` below; git lists a commit
that matches any of them anywhere in its message, its trailers included. **In the repository that
holds the documentation**, where the scan covers it — this file names it, or names none and it is
among those resolved from `$REPOS_PATH` — and the run knows a content path there, none of them the
whole repository, the scan never takes a commit that touches only paths in the documentation set,
since `/document`'s own commits there carry the tokens by the same conventions; a commit that also
touches a path outside the set is taken. The probe below drops a commit there that touches only
paths in the documentation set too, and a merge that brought in no path outside the set over its
first parent. **Where the run knows no content path there, or knows one that is the whole
repository**, no path rule applies: the repository is left out whole, as the specs repository is
— or, where this file names it, scanned whole like any other, its documentation commits taken as
code. `docs-workflows`' `references/key-discovery.md` §1 states which paths are content paths and
which make up the documentation set.

**The scan takes no merge commit (`--no-merges`).** A merge commit's range is the whole branch it
merged — work the blocks and the scan already reach commit by commit, which it would report a second
time — or, where the base was merged into a work branch, the base's own work, which is not this
key's at all. A forge writes a merged pull request's title, `[<key>]` included, into the merge
commit, so without the flag nearly every merge-commit landing would come back as unrecorded work.
Every commit the scan returns therefore has at most one parent — a root commit has none, and so does
a shallow clone's boundary commit, a merge there included, which shows no parents and is returned,
save where the scan matches one in a clone of the repository that holds the documentation read by
path: there the paths it touches cannot be tested, and the clone is reported unread
(`docs-workflows`' `references/key-discovery.md` §3) — and a commit with a parent, or a true root
read against the empty tree, has its own change as its whole content; a shallow clone's boundary
has none the clone can show.
**The cost:** work a merge commit's message carries alone — a hand-made branch whose own commits name
no key — is not found. The unanchored probe below is the one `git log` here that keeps merge
commits, since a branch name, or a whole key, inside a merge commit's message is what it looks for.

**A token matches only as a whole key.** Each `--grep` wraps its token in
`(^|[^A-Za-z0-9_-])` and `([^A-Za-z0-9_-]|$)`, every ERE metacharacter in the token
(`\ . [ ] ( ) { } * + ? ^ $ |`) escaped with a backslash, so the token neither follows nor is
followed by a letter, a digit, `_` or `-` — the characters a key is made of
(`references/addressing.md` §1). Unanchored, the scan over-matched: a PRD key `ACME-7` also matched
`[ACME-77]` and `[ACME-70-01]`, a `workitem_key` `PROJ-12` matched `PROJ-123`, and every such commit
reached `diff-summarizer` as this scope's unrecorded work. It is the rule `specs-repo-git.md` §3.5's
`branch-key` follows — a key the run holds, tested at a boundary, never one read out of the text —
with a stricter boundary: a branch name continues a key with `-` or `_` and a slug, so there those
two end a key, while here they belong to it.

**The one thing that legitimately continues a key in a commit message is a branch name inside it**,
and the boundary deliberately does not reach it. A merge commit's own subject is
`Merge branch 'feat/ACME-7-order-intake'`, built `<prefix>/<key>-<slug>` by
`references/branch-naming.md` §1.4, so the key there is followed by `-` — and admitting `-` or `_`
to reach it would admit `[ACME-70-01]` and `[ACME-7-01]` again, which is the over-match this
boundary exists to remove. A boundary aware enough to tell the two apart, admitting `-` only where
a digit does not follow, would still not reach the merge commit, which the scan does not take
(`--no-merges`, above). What it would add is a one-parent commit whose message names a branch — on a
forge that writes the branch into a squash commit (`Merged in <branch> (pull request #N)`), that
branch's whole landed work. It is not taken, by decision (2026-10-28, measured first): it would read
a key out of a branch name, for which no known set exists to resolve it against, it changes the one
boundary every reader of this file shares, and a squash commit normally carries the pull request's
title or its commits' messages, keys included, which this scan already matches. The probe below
reports such a commit on a repository the scan left at zero matches.

**What that costs:** the scan finds no commit of a branch whose own messages name no key: its
merge commit is not scanned (above), and where the subject the forge wrote for it names the key only
inside the branch name, this boundary would not reach it even if it were. **Population: every `/document` scan,
and every `/release-notes` scan with diff grounding on, over a repository where a key's work is
carried by a branch name alone — from `workflows-core` 1.7.1, since the unanchored grep it replaces
did match inside a branch name, and matched every longer key with it — and, from `workflows-core`
1.10.0, over one where it is carried by a merge commit's message alone, the `--no-merges` cost
above.**

**The recovery is a report, not a read: where the whole-key scan matches nothing in a repository,
run one unanchored probe over it.** Repeat that repository's `git log` with **its tokens bare** and without `--no-merges` —
the same token set the scan used there, one `--grep` each, every ERE metacharacter in each still
escaped exactly as above, but with neither `(^|[^A-Za-z0-9_-])` nor `([^A-Za-z0-9_-]|$)` around
them — and print each commit it matched by **its SHA, date and subject**, as *"may name this key
inside a branch name or in a merge commit — inspect by hand"*. The escaping is not optional here: a `workitem_key`
carrying a `.` matches any character without it, which is a wider probe than the one this exists to
recover from. **Nothing is read.** Not one of those commits is handed to `diff-summarizer`, none
enters the run's read set, and none enters a drop set, so the probe owes no boundary rule of its
own and leaves nothing behind for a later run: the operator is told where to look, and the run's
own sources are exactly what they were.

**The probe is also where the `--no-merges` cost shows**: on a repository the scan left at zero matches, a merge
commit whose message names the key whole, which the scan skips, comes back here, and so does one
naming it inside a branch name. Where the scan matched anything, the probe does not run, and work
only a merge commit's message carries shows nowhere.

**The trigger is per repository, and stays there.** It fires **only** on a repository the whole-key
scan left at zero matches — the one state in which the loss above is indistinguishable from a
repository holding no work for this run's tokens at all. Where that scan matched something in a
repository, the probe would add over-matches **beside** anything it recovered: a repository holding
both `[ACME-7]` and `Merge branch 'feat/ACME-7-hotfix'` returns the merge commit — the genuine case
the loss names — and any `[ACME-77]` or `[ACME-70-01]` the repository holds with it, in a
repository whose work the scan has already reported. So the trade is signal-to-noise, not
correctness, and it is only worth taking where the scan reported nothing at all. Scoping the
trigger per **token** instead would fire wherever any one token matched nothing, which on a PRD
with many Epics is most of them, and take that noise in a repository the scan has already reported
on the strength of the tokens that did match.

**Making the scan itself match a branch form was considered and refused**: a repository's
own documented convention wins over `references/branch-naming.md` §1.4's shape
(`references/branch-naming.md` §1.1), so there is no branch form to derive; the loss lives mostly in
branches people named by hand, which no derived form matches; and where a derived form *would*
match, those commits already carry their key and the scan already has them.

**The keys are those of the records the read takes, so its scope decides them.** An Epic-level read
greps that Epic's key and its `workitem_key`. A PRD-level read, which takes the PRD folder's record
and every Epic's under it (§1), greps the PRD folder's key and every `EPIC-` folder's, each with its
`workitem_key`. **The per-Epic greps are what find an Epic's commits at PRD level**: matched whole,
the PRD's key no longer reaches the Epic keys `/epics` mints by extending it (`<PRD-KEY>-NN`), and
it never reached an Epic's `workitem_key`, or an Epic key that does not extend the PRD's.

**This is a search for tokens the run already holds, never an extraction.** Each key is read off
its folder's carrier (`references/addressing.md` §4) — an Epic's off the `EPIC-` folder the run
listed under the PRD folder, its name held to `references/addressing.md` §2's class before any
command is built from it, and a folder outside it that may be an Epic folder named by its position,
with its remedy, its record and its key unread (§2 there, *A folder refused by its name*) — and each
`workitem_key` off the same folder. Nothing parses an
identifier out of a commit message, which is the rule `CLAUDE.md` states and the difference between
resolving and guessing.

**The pull-request layer, optional.** Where a scanned clone's `origin` is on github.com and `gh` is installed and logged in, the scan's consumers also search the GitHub pull requests of every owner a clone under `$REPOS_PATH` belongs to for the same tokens, keep one only where its title or body names a token whole — by the boundary above — and take a merged one's landed commits into the scan's result — only where its merge commit is on the scanned ref and its range brings in no other branch's merges, so a release pull request is reported, never read: the branch's own commits for a merge commit, the one commit for a squash, the rebased run for a rebase, each read off the clone — in the repository that holds the documentation, where the scan above reads a clone of it by path, only those that touch a path outside the documentation set, a pull request that landed nothing else being reported, never read; where the scan leaves that repository out whole, or where a content path is known there, none of them the whole repository, but the scan holds no clone of it, its pull requests are dropped, none of them reported, as the specs repository's are; and where the scan reads it whole, they are taken as any repository's. A landed commit whose own message names no token joins the scan's commits as one only the scan found, its tokens those its own message names and those of every pull request that landed it; an open, unmerged or out-of-clone pull request in a repository whose pull requests are not dropped is reported, never read. Like the scan, it searches for tokens the run already holds; a pull request's number, branches and merge commit come from `gh`'s JSON, never from parsed text. `docs-workflows` runs the scan, its probe and this layer through one script (its `references/key-discovery.md`).

**Merged and deduped by SHA.** A ref two records name — the same repository and the same commit, as
where an operator copied a block into its Epic's record rather than moving it (§1) — is one ref,
counted once by a read that takes both. **Every comparison against a block's `commit:` resolves it
first.** §1's template writes that field abbreviated — seven characters in its example — so testing
it against a `git log` SHA by equality matches nothing, and every recorded commit then comes back
from the scan as unrecorded work on a run whose record is complete. Resolve each block's `commit:`
in its own repository (`git rev-parse`) and compare the resolved values, never the values as
written; `docs-workflows:release-note-types` §1 fixes the 12-character form a read set is written
and compared in, which is that comparison's own case. What the scan finds beyond the recorded
blocks is reported as **unrecorded work**, named as such with its commits listed — a run that
quietly folds hand-made commits into the recorded set makes the record look more complete than it
is.

**The two consumers take different boundaries, and the difference is not stylistic:**

- **`/document` reads every block under its scope** — the PRD's, which is the PRD folder's record
  and every Epic's under it, or, on an Epic address, that Epic's (§1). It documents the feature as
  it now stands, so every change that reached it is in scope, and no note bounds its scan: every
  block in its scope is read, so merging by SHA already keeps each recorded commit out of the
  unrecorded work.
- **`/release-notes` reads only what no earlier note covering it read.** A second release must not
  re-describe the first one's work, and with no imported release field the notes already in
  `release-notes.md` are the only honest boundary. Each records its scope and every commit its run
  read (`docs-workflows:release-note-types` §1, which fixes the form): a note for the PRD covers
  every record under it, and a note for an Epic that Epic's record alone, so a note drafted for one
  Epic moves no other Epic's boundary. **Two kinds of note bound nothing**: one marked superseded — a line opening
  `<!-- superseded by` above it (`docs-workflows:release-note-types` §1) — whose replacement
  covers what it covered; and, on a run whose draft is filed under `# Unreleased`, every note there
  whose scope names this run's own key, which that run supersedes. So a superseding note reads
  again every commit the note it replaces read, and names them in its own read set: were the old
  note to bound it, the live note would describe only what changed since, and the one note that
  read the rest would be marked superseded and still bound every later run. **A note's boundary is the set of commits it read, never a
  date**, because a date cannot say whether a note saw a commit: a branch committed before a note
  and merged after it is dated inside the span the note covers, and no note read it. So for each
  record the run reads — by the same scope as `/document` — it takes every block that records a
  commit no earlier note covering that record read, that record's own notes and the PRD's; a block
  is skipped only where every commit it records is in such a note's read set. **That test is
  block-granular while the scan below is commit-granular, so a partly-covered block is read
  whole**: where a note covered every commit a block records but one, the block is taken, the
  covered ref goes to `diff-summarizer` again and a change the earlier note already described is
  summarised a second time — so this bullet's opening *reads only what no earlier note covering it
  read* holds per block, not per commit. It is chosen rather than inherited: a block is one
  `/implement` run's refs, and handing the writer a run with a hole in it is the worse failure.
  **Population: every `/release-notes` run with diff grounding on over a note that covered a block
  only partly** — a block appended before `dev-workflows` 4.7.0, when one run could record several repositories, naming two where the earlier run resolved one and not the
  other, or where one dispatch failed, since a commit that run could not read is no part of its
  read set (`docs-workflows:release-note-types` §1). **The run names the blocks it used**, which
  makes a wrong boundary visible rather than silent, but it names such a block as it names any
  other.

  **The scan takes the same boundary**, or every commit a covered block records, and every
  hand-made commit an earlier note already described, comes back from the scan as unrecorded work
  on every later run. It drops every commit whose SHA a block in the records the read takes names
  — covered or not, since an uncovered block's commits are read from the block — and every commit
  in the read set of an earlier note covering a record whose token it matched: the PRD folder's
  record for the PRD's key or `workitem_key`, an Epic's for that Epic's. It drops nothing else,
  save what the one fallback below drops. So **a commit is skipped only where an earlier note
  covering it read it — or, under that fallback alone, where its date, or the heading date of a
  block recording it, puts it behind a note whose read set is unrecorded, which the run then
  lists, the commit itself or the block that accounts for it** — and outside that fallback a
  commit no note read comes back however it is dated. **The block's date is a second route and not
  a restatement of the first**: the first of the two drops above — the SHA drop — takes a commit
  whose SHA a block names whether or not that block was read, so a block the fallback date-skipped
  still takes its commits out of the scan, and a rebase or a cherry-pick that dates a commit
  *after* its own block's heading puts it behind the note by that heading alone.

  **The one fallback is an earlier note that records no read set** — a draft carrying no scope
  line at all, which is every draft appended before `docs-workflows` 1.2.2, and one carrying the
  one-line `<!-- release-note scope: <KEY> <YYYY-MM-DD> -->` form that release replaced before it
  shipped. It still bounds by date, as notes did before: a block or a commit dated before the
  latest such note covering its record is dropped, and one dated on that note's day or later is
  read; a commit matching several records' tokens is dropped by date only where every one of them
  drops it. A block is dated by its heading, and a commit by its committer date as `git log
  --date=short-local --format=%cd` prints it — in the zone of the machine running the scan, so
  that at least every date git supplies is read in one zone, where `--date=short` prints each
  committer's own and moves a late-evening commit onto the wrong day. **A block heading and a
  scope line are taken as written and are not converted**: each was written in the zone of
  whatever machine ran that command, so a block a run in another zone appended, and a note written
  on another machine, can each sit a day off the zone this scan reads its commit dates in. One
  zone for git's dates is what this buys, and not one zone for the whole comparison. **This
  fallback can drop what no note described**: a commit merged after such a note but dated before
  it, a block that reached the specs checkout after it, a commit whose own date clears the note
  while the heading of a block recording it does not, and a commit or a block within a day of the
  boundary wherever the writer of either worked in another zone. **Population: every
  `/release-notes` run with diff grounding on over a `release-notes.md` an earlier release wrote,
  and none of the notes written from `docs-workflows` 1.2.2
  on, since a note that records its read set never reaches this rule.** So the run lists, beside the
  ones it used, **every block the date rule dropped — by its record and heading date — and every
  commit that rule dropped by that commit's own date, by SHA, date and subject.** A commit dropped
  **with a block recording it** is not written out again: **that block's listing accounts for it**,
  the listing naming the record and the heading date and the block itself naming its commits. So
  nothing is dropped silently, though a block's listing does not say which of its commits cleared
  the note — a rebased commit dated after that heading is found by comparing the two dates by hand,
  which is what the listing gives the operator the material for.

**What is honestly still lost, and what a run therefore says out loud:** only a non-merge commit whose
message names the key is findable, no convention compels a human to follow one, and so **the run reports how
many commits it scanned — the non-merge commits it walked, `git -C <repo> rev-list --no-merges
--count HEAD`, or, on a clone of the repository that holds the documentation read by path, only
those touching a path outside the documentation set (`docs-workflows`'
`references/key-discovery.md` §2) — and how many matched**. A zero-match scan in a repository that
has commits is a signal about the convention, not proof that no work happened.

## 5. The unit's branch — `unit-branch`

Three commands need to know which branch carries a unit's work in one repository, and what state that branch is in:

- `/dev-workflows:implement`, to continue on it;
- `/dev-workflows:conformance`, to trace it;
- `/security-workflows:scan`, to scan it.

Each runs this entry point for that, never a guess. The branch is the one this file records.

**Inputs:**
- `<repo>`, the clone;
- `<repo-slug>`, its slug (`workflows-core:components` §1);
- `<key>`, the unit's key;
- this file, in the unit's own folder;
- `<ref>`, the repository's default ref (`workflows-core:read-only-repos` §3).

**A recorded branch name.** A block's `branch` and `base` are text a committed file holds, and so is its `commit`: `/dev-workflows:implement` writes the two names from branches `workflows-core:read-only-repos` §3's *Branch names* holds to the safe class, and the commit from `git rev-parse --short HEAD`, so only a hand edit or a hostile commit puts anything else there. Every step below writes them into commands — the fetch by explicit refspec (*Steps 2 and 3 read local refs only*), the tip's `rev-parse` and `merge-base` (step 2), step 3's tests, the merged test's ancestry leg and its walk — and a consumer writes `base` into its own. So before any command names one, each is tested with a program handed the value as one single-quoted argument, each `'` it holds written `'\''`, never with a here-document and never by writing the value into any other command first: `branch` and `base` against `workflows-core:specs-repo-git` §3.2's safe class, as that section tests a branch name, `python3 -I -c 'import re, sys; sys.exit(0 if re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._/@+-]*", sys.argv[1], re.ASCII) else 1)' '<value>'`; and `commit` against a commit's shape, `python3 -I -c 'import re, sys; sys.exit(0 if re.fullmatch(r"[0-9a-f]{4,64}", sys.argv[1], re.ASCII) else 1)' '<value>'`; each exits 0 where the value is in. **A block whose `branch` is outside the class is read as one that names no branch**: nothing fetches it, the tip does not resolve (step 2), step 3 reads `missing`, and `branch` is null in the output. A `commit` outside its shape is read as a recorded commit that does not resolve (the merged test, below), and a `base` outside the class is null in the output, its consumer reading the block as recording no base. Such a value is never printed: text that would name it reads `a branch whose name is outside the safe class`, or `a recorded commit outside a commit's shape`, in its place.

**Latest, earlier and earliest.** Where this section picks one block among several — the latest, or the earliest earlier one — it orders them by one key. Each block stands at its instant (§1's *A block's instant*) where it has one, and otherwise at the earliest instant its heading's date can name anywhere, `10:00:00Z` on the day before it, since the heading is the writer's local date and local midnight falls as early as UTC+14's; of two at the same point, the one further down the file is later. Never by place in the file alone: an entry-set merge (`scripts/session-branch.py`'s `entry_set_merge`) appends the blocks one side lacks after the other's, so the file need not stand in time order. A block with no instant thus stands before any block an `/implement` that writes `at:` appended after it on the same local date or later. **Its limits:** a block with no instant appended after one that has one — a teammate's older `/implement`, say — stands before it on that date; and between two blocks with no instant the order is by heading date, written in each writer's own zone, and on one date by place in the file, which a merge does not keep in time order. This order picks one block; `/dev-workflows:ready`'s pair rule, which compares a block with a draft or a record and never needs one latest, is its own.

**Steps:**

1. **The block.** Take the latest block whose `repo:` is `<repo-slug>` (*Latest, earlier and earliest*, above). Never take only the newest block overall, since a companion run in a second repository and a re-run in the same one each add a block. Where there is none, the state is `none`. Test its `branch`, `base` and `commit` as *A recorded branch name* says, before step 2 names any of them.
2. **Merged?** Run the merged test below on that block — it uses the tip and the content test this step defines — and let `M` be the default-branch commit it passed on: `<ref>` itself where the ancestry or the content leg passed, otherwise `S`, the newest commit the subject leg found. The tip is the commit `<branch>` resolves to — or `origin/<branch>`'s, where `<branch>` does not resolve, or where it does and is an ancestor of `origin/<branch>` (`git -C <repo> merge-base --is-ancestor <branch> origin/<branch>`), a local copy that missed commits pushed from elsewhere. Where the block names no branch (*A recorded branch name*), no tip resolves and no command names one. **The content test** asks whether the tip adds anything to a commit `<X>`: `git -C <repo> merge-tree --write-tree <X> <tip>`, read against `<X>`'s own tree, `git -C <repo> rev-parse <X>^{tree}`. It has three outcomes:
   - exit 0, printing `<X>`'s own tree: the tip **adds nothing** to `<X>`;
   - exit 1 printing a tree on its first line — a conflict — or exit 0 printing another tree: the tip **adds work**;
   - anything else: the call **compared nothing** — any other exit, among them `refusing to merge unrelated histories` (exit 128) in a shallow clone, whose cut-off default branch shares no commit with the branch's history; or an exit 1 that prints no tree, as `<X> - not something we can merge` does — and is handled as on an older git, below.

   **On a read-only mount** (`workflows-core:read-only-repos` §1), a plain call cannot write the objects its merge needs. Where the tip adds work it exits 128, compared nothing. On a read-only filesystem it exits 128 even where the tip adds nothing: git freshens an object it already holds by touching its modification time, and, where it cannot, writes the object anew. Run each call there with a scratch object directory, the clone's own store as its alternate, by the block below, a subshell. **Its lines run in one Bash call**: split across calls, the block's parentheses no longer pair within a call, so the shell refuses each part that holds one as a syntax error (exit 2) and the merge never runs; stripped of its parentheses as well, it runs the merge with `$alt` and `$d` empty, since no shell variable survives from one Bash call to the next, which git refuses (`not a git repository`, exit 128). Either way the call compares nothing. Its `exit $rc` ends that subshell, never the Bash call, so whatever follows the block in the call still runs, a second block included. Within the subshell, resolve the clone's store **first, in a statement of its own**: `git rev-parse --git-path objects` follows `GIT_OBJECT_DIRECTORY` once that is set, and would then name the scratch directory itself, so the call could resolve neither ref and would exit 1 printing no tree. In this order:

   ```
   ( alt="$(git -C <repo> rev-parse --path-format=absolute --git-path objects)"
     d="$(mktemp -d -t merge-tree-objects.XXXXXX)"
     GIT_ALTERNATE_OBJECT_DIRECTORIES="$alt" GIT_OBJECT_DIRECTORY="$d" git -C <repo> merge-tree --write-tree <X> <tip>; rc=$?; rm -rf "$d"; exit $rc )
   ```

   The call then writes its new objects into the scratch directory alone. The clone's store gains no object; where its filesystem permits, git still refreshes the modification time of an object it already holds there, and that is the only change. **Read the outcome from the exit status the subshell ends with**, the merge's own, which `rc` keeps across the cleanup and `exit $rc` returns: a block that ended on `rm -rf "$d"` would report the `rm`'s 0, and a conflict that prints `<X>`'s own tree — a branch that deletes a file `<X>` modified, on git 2.43 — would read as adding nothing. Where the block ends its Bash call, that status is the call's; where anything follows it in the same call, print it straight after the closing parenthesis, `echo "exit $?"`, since the call's own status is then that of whatever ran last.

   The state is `merged` where the merged test passes **and**, where the tip resolves, the tip adds nothing to `M` or adds nothing to `<ref>` — the content test for `<X>` = `M`, then `<ref>`, a call the merged test already made never run again. Where the merged test passes but the tip adds work both lack, the state is step 3's and `after_merge` is true. That is a commit made on the branch after its pull request merged — or, deliberately, one of two misses that err toward asking and never claim an open pull request: a rebase-merged branch whose review commit carried no `[<key>]` and whose line `<ref>` has since rewritten; and a stale local branch whose `origin/<branch>` is gone, where commits only `origin` held changed what the branch wrote. A third cause errs the other way and claims the merge of a pull request still open: the subject leg's misses toward merged (the merged test, below). Where the merged test fails, the state is step 3's, and `after_merge` is false. The merged test's content leg has one miss of its own, which errs the other way and reads a merged branch as open: on a git older than 2.38, which cannot run it, and where `<ref>` has since rewritten, or edited beside, lines the branch changed, since `merge-tree` then conflicts — where the subject leg, whose walk tries the pull request's own head against `S`, still finds the merge while the subject kept `[<key>]`, save its miss toward open (below). The content test runs where `git -C <repo> merge-tree -h` lists `--write-tree` in its usage text, as git 2.38 and newer do; `-h` exits 129 on every git, so the listing decides, never the exit status. On an older git a `merge-tree --write-tree` call fails rather than merging, and that failure is not "adds work"; nor is a call that compared nothing. **Where the content test cannot run, or a call of it compared nothing,** the merged test's subject leg passes on the subject alone and its content leg contributes nothing (both below); where the merged test passes, the state is `merged` on it alone, `after_merge` is false, and the consumer says it did not compare the tip. **Where the subject leg passed in its left-behind case** (below), the merge rests on the subject alone too, whatever state the tip then gives, and the consumer says so in a line of its own — the tip was compared and conflicts, and `origin/<branch>` is gone — never that it did not compare the tip.

   **In a shallow clone** (`git -C <repo> rev-parse --is-shallow-repository` prints `true`) both tests can be cut off: the merged test sees no default-branch commit beyond the clone's depth, and the content test compares nothing. A merged branch whose squash lies beyond the depth, or lost its key, then reads as open — `local` or `remote` — beside the misses above. A consumer that fetches says so (below), and never deepens the clone.

   **Removing a stale tracking ref** (below) trades evidence for truth, beside those misses. On a forge that deletes a pull request's head branch once it merges, that ref can be the only copy of the tip the content leg would compare: a squash whose subject lost `[<key>]` then reads `missing`, and its consumer asks rather than reading it merged. And where a local branch was behind the deleted remote one, it alone is left as the tip, and where commits only the remote held changed what it wrote, it adds work the default branch lacks. Where the squash kept `[<key>]`, the merged test passes, so it reads `local` with `after_merge` true — the second miss above, which the removal reaches too. Where the squash lost its key, the subject leg finds no commit and the content leg finds that work as well, so it reads as open — `local`, `after_merge` false — as the branch of a pull request still under review would.
3. **Where the branch is.**
   - `git -C <repo> branch --show-current` prints `<branch>`: `checked-out`.
   - Otherwise, `git -C <repo> rev-parse --verify --quiet refs/heads/<branch>` succeeds: `local`.
   - Otherwise, `refs/remotes/origin/<branch>` resolves: `remote`.
   - Otherwise: `missing`. The branch is gone, or was never pushed from the machine that ran `/implement`. A block that names no branch (*A recorded branch name*) reads `missing` at once, none of the three tests above run.

**Output:** `{state, branch, base, commit, tip, after_merge}`. `branch`, `base` and `commit` are the block's, each null where *A recorded branch name* holds it outside its class or its shape. `tip` is the commit step 2 calls the tip, or null where neither ref resolves.

**`after_merge`** is true exactly where step 2 found the merged test passing and the tip adding work both `M` and `<ref>` lack, and false everywhere else. The unit's pull request has then merged — save the subject leg's misses toward merged (the merged test, below), where it is still open — while its branch differs from what merged, and the state alone reads as it would for an open pull request, so a consumer that needs to know whether the branch's pull request is still open reads `after_merge`.

**A consumer works on the tip.** Review commits move the tip past the recorded commit, and a rebase moves it off. Neither is an error, and a consumer that reports what it scanned or traced names the tip. Work added to the tip after the merge is `after_merge`'s case. Where `<branch>` resolves and the tip is not its commit, the tip is `origin/<branch>`'s and `<branch>` is behind it. A consumer that reads at a ref reads the tip. A consumer that works in `<branch>`, checked out there, first fast-forwards it to the tip with `git -C <repo> merge --ff-only origin/<branch>`, and says so; otherwise it names `<branch>`'s own commit as what it worked on.

**Steps 2 and 3 read local refs only.** A run that needs `origin`'s current state, of `<ref>` or of the branch, fetches first, best effort, and says so. It fetches the block's `<branch>`, where *A recorded branch name* holds it in the class, by its explicit refspec as well as the default ref — `git -C <repo> fetch origin +<branch>:refs/remotes/origin/<branch>` — because a single-branch clone's plain `fetch origin` never creates `origin/<branch>`. Where `origin` lacks the branch, that fetch fails with "couldn't find remote ref", which is no error here. Each fetch's output is read as `workflows-core:session-hygiene` §7 says of a call that reaches a remote, redacted or not at all, since where the server refuses a credential that origin's URL carries in its user part, git prints that credential whole: the caller tells "couldn't find remote ref" from the redacted output, or by a `case` test that prints only words of its own, as its own call is written, and a failure it reports quotes a line of that redacted output, or `git exited <n>`. Where that fetch found the branch not on origin and `refs/remotes/origin/<branch>` still resolves (`git -C <repo> rev-parse --verify --quiet refs/remotes/origin/<branch>`), the run removes that one tracking ref, `git -C <repo> update-ref -d refs/remotes/origin/<branch>`, as `--prune` would, and says it removed it: a fetch without `--prune` leaves it standing after the remote deleted the branch, and step 3 would read it as `remote`. Where it does not resolve, there is nothing to remove and nothing to say, since `update-ref -d` exits 0 on a ref that does not exist. The run removes it on a writable clone only, as it fetches. Step 3 then reads what the clone holds. A run that fetches also runs `git -C <repo> rev-parse --is-shallow-repository`, and where that prints `true` says that the merge state may read as open in a shallow clone (step 2).

**The merged test.** A block of an `implementation.md` is **merged** where any of three legs holds. `<key>` is the key of the folder whose `implementation.md` holds the block, `<commit>` is the block's recorded commit, and the tip and the content test are `unit-branch` step 2's — a caller outside `unit-branch` (`/dev-workflows:conformance`'s PRD run) tests the block's `branch` and `commit` as *A recorded branch name* says, then resolves the tip from the `branch` as that step does.
- **Ancestry:** `<commit>` is an ancestor of the default branch (`git -C <repo> merge-base --is-ancestor <commit> <ref>`).
- **Subject, corroborated:** a commit on the default branch made no earlier than that block carries `[<key>]` in its subject as a whole token (`git -C <repo> log <ref> --no-merges --since=<date> --format='%H %s'`, each subject matched as §4 matches a key; git lists the newest first) — call the newest `S` — **and** it is this block's work: one of the branch's own commits, from the block's work up, adds nothing to `S` or to `<ref>`. **The walk** is the commits the leg tries, in this order. Where the tip resolves, `<floor>` is the first of these that holds: the commit the earliest earlier block of this file — by *Latest, earlier and earliest*'s order — records for `<repo-slug>` under this block's `branch`, where it is in a commit's shape (*A recorded branch name*) and resolves (`git -C <repo> rev-parse --verify --quiet <that commit>^{commit}`), is an ancestor of the tip (`git -C <repo> merge-base --is-ancestor <that commit> <tip>`) and is **not** an ancestor of `<ref>` (`git -C <repo> merge-base --is-ancestor <that commit> <ref>` fails) — a commit the default branch already holds is an earlier pull request's, merged under a branch name a later run cut again from the default branch; then `<commit>`, where it is an ancestor of the tip. Where one holds, the walk is the tip's first-parent commits down to `<floor>` and never into the default branch's history, newest first and at most twenty — `git -C <repo> rev-list --first-parent --max-count=20 <tip> ^<floor> ^<fork>`, `<fork>` being what `git -C <repo> merge-base <ref> <tip>` prints, left out where it prints nothing — then `<floor>` itself, then `<commit>` where the walk does not already hold it. Where neither holds — a rebase moved the branch off both, or the tip does not resolve — the walk is the tip, then `<commit>`, each where it resolves. For each, the content test runs with the candidate in `<tip>`'s place — in its command and in the read-only block alike — for `<X>` = `S`, then `<ref>`, and the leg stops at the first call that adds nothing: at most twenty-two commits, forty-four calls, and forty-two where `<floor>` is `<commit>`. **The walk is what finds the merged pull request's head**: a squash whose review commits rewrote lines the recorded commit wrote conflicts with that commit, and a tip that went on after the merge adds that work, but the head the squash was made from, between the two, adds nothing — as does an earlier run's commit on the same branch where a later run's commit, committed before the squash, reached the branch only after its pull request merged. **First-parent**, because a branch that merged the default branch in would otherwise reach `S` itself through that merge; and **never below the block's own work**, because a commit under `<floor>` holds only part of what the pull request carries — an empty first commit, another branch's commits a branch cut from where its run stood carries, a commit a teammate cherry-picked — and adding nothing to `S` says nothing of the rest.

  **The leg passes** where a call added nothing; on the subject alone where no call ran — the walk is empty, neither `<commit>` nor the tip resolving, or the content test cannot run (`unit-branch` step 2) — or a call compared nothing; and on the subject alone, **the left-behind case**, where all four hold: a call conflicted, the tip is `<branch>`'s own commit, `refs/remotes/origin/<branch>` does not resolve, and the block records `pushed: true` — a local branch the forge's deletion of the pushed head left behind, which lacks the pull request's head, so a conflict is all it can show. **Otherwise it fails**, every call it ran adding work, cleanly or by a conflict: `S` is then another commit carrying the key — a teammate's following §3's convention, or an earlier run's pull request merging after this block from a branch this run did not continue — and this block's pull request has not merged. **Its misses toward merged**, where step 2 then reports `after_merge` true, or `merged` where the tip does not resolve: a pull request still open reads as merged where the clone holds neither the recorded commit nor the branch — a branch never pushed from the machine that ran `/implement`, its block `pushed: false`, or one whose head was deleted unmerged; where the left-behind case holds for a branch `origin` deleted unmerged and its work conflicts with another `[<key>]` commit; and where a teammate cherry-picked the commit an earlier run on the same branch recorded, which then adds nothing to `S` while the rest of the pull request is open. **Its miss toward open**, the direction a consumer asks in: a squash-merged pull request whose head is more than twenty commits below the tip reads as open, `after_merge` false.
- **Content:** where neither leg above holds and the tip resolves, the tip adds nothing to `<ref>` — the content test for `<X>` = `<ref>`, a call the subject leg already made never run again — since the work reached `<ref>` under a subject that lost `[<key>]`: a squash whose title was edited at merge time, or a forge whose squash subject is not the pull-request title.

`<date>` comes from the block's own `## <YYYY-MM-DD> — /implement` heading, as `--since="<the day before that date> 00:00"`. Git fills a bare date with the current time of day, which would cut off a squash merged earlier on the same day, and the heading is the Dev's local date. Where the recorded commit resolves in the clone, that commit's committer date (`git -C <repo> show -s --format=%cI <commit>`) replaces it, being exact.

A squash or a rebase keeps that subject, because `/dev-workflows:implement`'s pull-request title is its commit subject. The date keeps an earlier run's squash from standing in for a later run's unmerged work. A recorded commit that does not resolve — a squashed branch deleted before this clone fetched it — leaves the walk from the tip to corroborate the subject leg, and where the tip does not resolve either, the subject alone to show the merge.

**A unit's work is merged** where, for **each** repository this file names, **the latest block that names that repository** (*Latest, earlier and earliest*) is merged. That block's `branch` is the head of the pull request that carries the unit's work in that repository.

**Consumers** are what `grep -l 'args: "implementation-format unit-branch' plugins/*/commands/*.md plugins/*/agents/*.md` lists — a scope this file is outside. Each says what it does with each state.
