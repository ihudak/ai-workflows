# Session hygiene (embedded — shared reference)

<!-- reference-parts
part core always
part resume-pointer
part guidance
part resume-environment
part env-check
alias resume-environment "§6"
alias env-check "§7"
alias resume-pointer "§1" "Location" "Skipped"
alias guidance "§2" "§3" "§4" "§5"
-->

<!-- part: core -->
The plugin-wide contract for **session-hygiene suggestions**: after a big command
finishes, the pipeline first **flushes resume-critical state to disk**, then **suggests
the right context action** (`/compact` or `/clear`) plus a session **`/rename`** aid.
Cited by the pipeline commands and by `next-phase-offer.md` / `context-management.md`,
so the contract lives in ONE place (the same shape as `next-phase-offer` and the
`emit-block` invariant).

Everything in §1–§5 is **guidance-only** — the plugin NEVER auto-invokes `/compact`,
`/clear`, or `/rename`. The goal is to stop relying on a human to keep asking "prepare
for a compact/clear": the pipeline does the prep and prompts the choice itself. §6 is not a
suggestion and is outside §5's contract: it is the check a command that keeps a session file runs
on the environment it recorded there, and it stops the run on a mismatch. §7 is not one either: it
compares every run's environment with the line the run's preflight printed, before the run writes,
and asks nothing.
<!-- /part -->

<!-- part: resume-pointer -->
## 1. Prepare-checkpoint (runs FIRST — unconditional for PRD-scoped runs, save one carrying `specs_git: misrooted`)

At command finalization — AFTER the deliverable artifact is saved/committed, AFTER
`emit-cost` / feedback / follow-up, and BEFORE the terminal `commit-artifacts` step
(`${CLAUDE_PLUGIN_ROOT}/references/specs-repo-git.md` §4) — a PRD-scoped run
writes/overwrites a **resume pointer**. It runs regardless of which suggestion (or none)
fires: **prepare always, suggest adaptively.**

**The write is its own terminal step — not part of the printed suggestion, and not part
of `emit-cost`.** The `### Context hygiene` block in a command's report carries the
`/compact` | `/clear` | `/rename` guidance only. The pointer is written by a **discrete
step that runs after the cost phase's `emit-cost` call has returned and before
`commit-artifacts`** — placed at the end of the command's terminal cost phase, but never
folded into `emit-cost`'s own procedure. `cost-emission.md` owns that procedure and
writes no resume pointer; giving it one would split ownership of `resume.md` across two
references. The order is three separate steps, as §5 rule 2 states: **cost →
`resume.md` → `commit-artifacts`**.

Binding the write to the printed block instead would break it twice over: several
commands compose their Final Report *before* their follow-up and cost phases run, so the
write would land before the cost entry it is supposed to follow, and it would stay
uncommitted, since `commit-artifacts` runs after cost. Prepare-first (§5 rule 2) is still satisfied:
the write happens before the run ends, and therefore before the user can act on the
printed suggestion.

**Run `env-check` first** (§7, `Skill(skill: "workflows-core:reference", args: "session-hygiene env-check")`), before anything of the pointer is written: it sets `specs_git: misrooted` where the run no longer stands in the environment its preflight printed.

**Not written on a run that carries `specs_git: misrooted`** (`specs-repo-git.md` §3.1): where `$SPECS_PATH` is misplaced, the pointer would land where the next run, with the variable corrected, never looks; where this reference's §6 *Stop* or §7's `env-check` set the flag, the run is no longer in the environment it recorded or started in, and writes nothing more.

**Guarded, on a run that keeps a run folder.** Where the calling run carries `run_folder: <path>` and has finished — the tail before `close-run`, never a stop's — writing the pointer is effect `tail-resume-pointer` (`Skill(skill: "workflows-core:reference", args: "run-folder run-effect")`). `done` — skip it. `none` — `effect <folder> tail-resume-pointer start`, write it as this section says, `effect <folder> tail-resume-pointer done`. `started` — an earlier session began it and never recorded its end: write it again, as this section says — the pointer is overwritten, never appended to, and the pointer this write reads first is the one that session wrote where it got that far, so this run's position stands in it once — then `done`. Without a run folder, and on a stop that writes one, it is written as this section says, unguarded.

**Skipped**: `/idea` (its brief is the anchor, and it is written and handed off in the same run), `/implement`
**direct** mode, `/document` **doc-edit** mode (Mode B), `/vuln`, `/upgrade`, `/frames`. There the
durable state is the artifact / branch / PR already on disk; no resume pointer is written.

**Three reasons sit in that list, and only one of them is "no PRD anchor".** `/implement` direct mode
and `/document` Mode B have no PRD directory to write into. `/vuln` and `/upgrade` are non-pipeline
runs whose durable state is the branch or PR already on disk, which is the reason §3 gives for them —
not a missing directory, since a keyed run of either resolves a folder and writes into it. `/idea` and
`/frames` do resolve one — but neither is a pipeline *phase* that a later run resumes: `/idea` hands its brief off in the
same run, and `/frames` rebuilds an index, which is a repair rather than a step with a next one. A
pointer to a phase nobody resumes is a file that only goes stale, so state the exemption in the
command rather than writing one.

**Location** (mirror `followup-emission.md` §2 resolution):

1. `$SPECS_PATH` resolvable + writable + the PRD dir exists → `<PRD-dir>/dev-workflows/resume.md`. *[primary]*
2. `$SPECS_PATH` writable but no PRD dir matched → skip the file; rely on the printed `### Next step`.
3. `$SPECS_PATH` not writable → skip the file; the suggestion still fires with a one-line
   `⚠ could not persist a resume pointer — set $SPECS_PATH`.

`resume.md` is a **"last known position" pointer, OVERWRITTEN each run** (NOT an append
log). It is intentionally tiny — one line per item, and an item leaves it once it is settled:

```markdown
# Resume — <KEY>[ / <EPIC-KEY>] (<role>)

- **Last completed:** <command> <args> — <phase or 'command complete'> (<ISO datetime with its UTC offset>)
- **Artifact:** <relative path to the deliverable just written/committed, or 'none (read-only)'>
- **Next step:** <the exact next command from ### Next step, or 'PRD fully processed'>
- **Suggested session name:** <KEY>-<slug>-<role>   (omit this line on a run whose own `### Context hygiene` block carries no `/rename` suggestion — that block is this command's own, so the test is decidable from the command being executed and needs no list to look up; §4 names which commands carry the line and why the rest do not)
- **Carry-forward decisions:** <0–N one-line items: the decisions the next phase needs that are NOT already in the artifact, and every item the pointer being overwritten carried that is not settled, by the one test *Read the pointer you overwrite first* gives — each of its carry-forward items, and each open item of its Next step that this run's Next step does not name, each such item that asks for a command to run ending `(waiting since <ISO datetime>)`, its waiting datetime; 'none' if none>
```

**Read the pointer you overwrite first.** It is the one `resume.md` its folder holds, written by
every run of every Epic and every role under that folder, so an item it carries may be another
Epic's or another lane's — a pending refine, a PRD update, a re-run, a push, a merge order — that
the next phase of this run's own lane never needs. The overwrite replaces the position, never an
open item: each item the old pointer carried — each of its carry-forward items, and each open item
of its *Next step* that this run's *Next step* does not name — goes into the new *Carry-forward
decisions* line, one line each, unless it is settled. **An item is settled where this run settled
it, or where the check for what the item waits on shows it settled** — each check a read that
fetches nothing and writes nothing, each settling only the kind of item named beside it. An item
that waits on more than one of these — a push and then its pull request's merge, say — is settled
only once each of its checks shows it settled, and one naming a pull request waits on that pull
request's merge; an item that names several branches, commands, questions or paths is settled only
once its check shows every one of them settled. **A branch an item names is text the pointer holds**,
and the merge and push checks below write it into commands — `branch-merged`'s ref, an ancestry test,
`origin/<branch>` — so before any of them names it, test it as `specs-repo-git.md` §3.2 tests a
branch name, with a program handed the name as one single-quoted argument, each `'` it holds written
`'\''`: an item naming a branch outside that safe class is settled by no check that would name it,
and is carried:
- **an item that waits on a merge** — of a branch, or of the pull request it names — by the merged
  check alone, never by a push. In the specs repository, `specs-repo-git.md` §3.5's
  `branch-merged` answers merged for the ref `phase-handoff.md` §2.2 rule 3 resolves —
  `refs/remotes/origin/<name>` where it exists, else `refs/heads/<name>` — or this run's
  preflight found that branch merged (§3.5 B2), as the block it printed says, or deleted it as
  merged (§3.4, its `Specs preflight: deleted merged <branch>` line), or, in a command
  that keeps its run state in a file, as that file records. In a code repository, the branch's
  tip is an ancestor of the default branch's tip in the refs the run holds, or
  `workflows-core:implementation-format` §5's merged test, where the run applied it to that
  branch, shows it merged;
- **an item that asks for a push** — its `origin/<branch>` ref holds the local branch's tip;
- **an item that asks for a follow-up to be done** — its line is ticked in its `follow-ups.md`;
- **an item that asks for a command to run** — a record that command writes as the item asks it to
  run — in the item's own mode and role, and in or for the repository the item names where it names
  one — is later than the item's **waiting datetime**, the datetime it waits from: the one its line
  ends with as `(waiting since <ISO datetime>)`, or, for an item of the old pointer's *Next step* or
  one whose line ends with none — an older pointer's, say — the old pointer's *Last completed*
  datetime. Where this check cannot tell who wrote what it reads, or when, it settles nothing: the
  item is carried, never dropped. In the folder the item names, that record is an
  `implementation.md` block, a `_conformance.md` entry or a `_security.md` block whose `kind` and
  role are the item's and whose `repo` is the item's where it names one. For
  `/product-workflows:prd-ground` it is a run's dated heading in `grounding/baselines.md` or
  `grounding/design-grounding.md`, files only that command writes a heading into —
  `/product-workflows:update-prd`, `/product-workflows:create-ard` and `/product-workflows:specify`
  write only `consumed_by`, inside a finding's block, never a heading — a `baselines.md` one, which every run but `--no-code` writes, for an item
  asking for a run that grounds code, and a `design-grounding.md` one, which every run writes, for
  an item asking for `--no-code`. Neither settles an item asking for `--rebaseline`, a run they do
  not tell from another, nor, while `design-grounding.md`'s `## Frame sets covered` section, which
  each run rewrites, records a set `skipped: --no-design`, one that does not ask for `--no-design`.
  For `/dev-workflows:ready` it is `_readiness.md`'s heading,
  `# Readiness check — <run timestamp, ISO 8601 UTC>`, which only that command writes, overwriting
  the file on each run. For `/security-workflows:scan` the record is also a run record under
  `security/<repo-slug>/runs/`, written where the run changed the register
  (`workflows-core:security-register-format` §1), whose `kind` and `role` are those that
  reference's §2 gives the run the item asks for — `kind` `verify` for `--verify-fixes`, `triage`
  for `--triage`, `import` for `--import` and `scan` for a scan, and `role` `dev` for a key run
  without `--triage` or `--verify-fixes` and `sec` otherwise — so no run of another mode or role
  settles it. On a repository path, `<repo-slug>` is the register's slug the item names beside the
  path, kept with it by every run that carries it, read from the item and never derived from the
  path on a machine where the path is not that repository; on a key, the record's `unit` is that
  key, in the register of the repository the item names or, where it names none, in any — the only
  record a `--triage` on a key leaves, since a run appends to `_security.md` only where it recorded
  a scan. A record that holds no mode or role of its own is of the mode and role its command and
  its folder fix. A record is dated by the datetime it records, `_readiness.md`'s compared with the waiting datetime directly. A waiting datetime written with no UTC offset — an older pointer's — is read as UTC, and one with no time as the end of its UTC day; either reading errs to carrying wherever it is no earlier than the pointer was written. A block of an append-only record — `implementation.md`'s or
  `_security.md`'s, or a run's in `grounding/baselines.md` or `grounding/design-grounding.md` —
  records a day alone, and is dated by its heading's own day first: one whose day is earlier than
  the waiting datetime's day, in UTC, is never later, and one whose day is later always is, whatever commit carried it; only a block of that
  same day is dated by the commit that added its heading line — the commit
  `git -C "$SPECS_PATH" blame -L <n>,<n> --porcelain -- <file>` names for heading line `<n>`
  (`<file>` its path from the specs repository's root), at that commit's `author-time`, which a
  rebase keeps where it moves the committer time, never the file's last commit, which a later block
  of another repository, mode or role moves too — and a same-day block whose heading line blame
  names no commit for, or the all-zero commit, dates nothing: one in a file the branch the checkout
  stands on does not track, one not yet committed, or, in `specs-repo-git` §8's session-branch mode,
  one committed on the session branch and not yet on the branch the checkout stands on. A
  `_conformance.md` is dated as a block of an append-only record is, its `Run:` line standing for
  the heading line: by that line's day first and, on that same day, by the commit blame names for
  it. A same-day block or `Run:` line whose blamed commit's `author-time` falls on a later UTC day
  than the line's own day dates nothing either, since a run commits the record it writes on the day
  it writes it, so a later day's commit is a re-write or a late one — a squash, a later run's flush;
  a run that spans midnight UTC, committing its record on the next day, or one whose heading or `Run:` line carries a local date behind UTC, dates nothing by the same
  rule, which errs to carrying;
- **a decision or a fact it states, or an open question** — recorded, the question with its
  answer, in a deliverable the next phase reads at the top level of the folder it belongs to:
  `prd.md`, `ard.md`, `epic.md`, `specification.md`, `design.md`, a `decisions.md` register or a
  `_*.md` record, never `resume.md` itself or a session file under `dev-workflows/`. This is the
  template's *NOT already in the artifact* test, applied to each of those deliverables rather than
  to this run's own artifact alone;
- **an item that asks for a path to be removed, or to be written or committed** — a path inside a
  repository the item names with it — once that path is absent from, or present at, that
  repository's default ref: in the specs repository the `<default-ref>` this run's preflight
  resolved (`specs-repo-git.md` §3.2), in a code repository its default branch's tip in the refs
  the run holds — `git -c safe.bareRepository=explicit -C '<repository>' cat-file -e '<ref>:<path>'`
  fails, or succeeds, each value single-quoted, each `'` it holds written `'\''`, where `<ref>` resolves, on a
  repository path that has passed
  `workflows-core:read-only-repos` §0's clone test first, since the pointer is a committed file; an
  item whose repository fails it carries. A path an item names for any other reason — a command's argument (the `<repo-path>` of
  `/security-workflows:scan`'s Security Engineer offers among them), the deliverable a merge
  carries, a file a decision is about — is settled with its item, by the check for what the item
  waits on. An item naming a worktree that `/security-workflows:scan` 0.2.0 or older failed to
  remove — the line that version's resume-pointer step wrote into *Carry-forward decisions* — is
  settled at once, as one the pointer never carries.

A settled item is dropped. The run that settled an item may keep one line saying so instead, and
the next run drops that line: a line saying its item is settled is settled. An item not settled —
by this run or by the check for what it waits on — is carried, without the run having to show it
still open; one a file the next run reads already records — `follow-ups.md`, say — is carried as
one line naming that file. An item that waits on a pull request names that pull request's branch
and its repository, so a later run can make the merged check, and an item that asks for a path to
be removed, written or committed names the repository it lies in and the path from that
repository's root, so a later run can make the absence or presence check. An item that asks for a
command to run is carried with its line ending `(waiting since <ISO datetime>)`, its waiting
datetime copied as the old pointer writes it, and this holds whatever else the item waits on, a pull request's merge included: such an item carries the marker too, and its waiting datetime is the one it was first carried with. Every run that carries the item keeps that
datetime, never replacing it with the run's own *Last completed* datetime: so a record that reaches
the checkout only after a later run wrote its pointer — pushed from another clone while a run that
carried the item was under way, held on another session branch until its pull request merged, or
kept local by a rejected push until it was pushed — still settles the item. The datetime is all the
marker adds to the item's one line: no path, and nothing **Redact before writing** removes. **A
path outside every repository the pointer's readers share** — a scratch worktree, a temporary
directory — **is never written into the pointer**: the pointer is pushed and shared while such a
path belongs to one machine, so its absence on one machine cannot be told from its removal on
another. A run that leaves one names it in its final report and its feedback instead. These stay
longer than they need:
a code repository's branch merged by a squash or a rebase, until a run applies
`workflows-core:implementation-format` §5's merged test to it — a run of the Epic the branch
belongs to, or `/dev-workflows:conformance <PRD>`; a branch or a path in a repository the run
holds no ref for, or only refs older than the merge, the removal or the write — a code repository
the run did not open or did not fetch, or a branch never fetched here — until a run holding
current refs settles it; a specs-repository
branch with neither its local nor its `origin/` ref left — deleted and pruned before any run that
wrote a pointer here saw it merged — which, without a fetch, cannot be told from a branch never
fetched here, so it stays carried; an item asking for `/security-workflows:scan` whose run changed
nothing in the register, and so wrote no run record, or whose scan a run of another mode recorded —
an `--import` of its report, say — until a run of the item's own mode and role records and so settles it, for
good where none can, as no change scan records once `unit-branch` reads its Epic's branch merged
with no work after it; an item only a block of `implementation.md` or `_security.md` of its waiting
datetime's own day can settle, in `specs-repo-git` §8's session-branch mode, until the session branch's pull request
merges — by a merge or a rebase, or by a squash on the block's own day — and the block reaches the
branch the checkout stands on; an item only a day-dated block or `Run:` line can settle whose commit
falls on a later UTC day than the line's own day — a pull request a squash merged on a later day, a
later run's flush, a run past midnight UTC, a heading written in a local date behind UTC — until a
record of a later day settles it, or a run of the item's command writing this pointer settles it
itself, and for good where that command writes another folder's pointer and nothing runs it again:
`/product-workflows:prd-ground <CHILD-KEY>` in a root BRD's pointer after a *Ground now* whose pull
request a squash merged on a later day; an item asking for a command that leaves none of the
records this check reads — one whose only record is its deliverable, a whole file the check does not read:
most name no date of their own, and other commands commit into several — or asking for one in a
mode those records do not tell — `/product-workflows:prd-ground`'s `--rebaseline`, or a run of it
that grounds design while `design-grounding.md`'s `## Frame sets covered` records a set
`skipped: --no-design` — until a run of that command writing this pointer settles it itself, so
one whose command ran on another clone without this pointer in front of it stays until then, and
for good where that command writes another folder's pointer or none:
`/product-workflows:brd-proposal` in a slice's pointer and `/product-workflows:prd-proposal` in its
root's or a sibling's, whose `priced-against` record names each input's content and no time, and
`/workflows-core:frames`, which writes none; an item asking for `/security-workflows:scan` on a repository path with no
register slug beside it — a Security Engineer offer an older `/security-workflows:scan` wrote, say
— until a run on a machine where that path is that repository — a clone by
`workflows-core:read-only-repos` §0's test, `test -e '<path>/.git'` first and then
`git -c safe.bareRepository=explicit -C '<path>' rev-parse --show-toplevel` printing its resolved
path, the path single-quoted, each `'` it holds written `'\''`, with an `origin` — settles it by the command check, with the slug it
derives there as `/security-workflows:scan` does (`workflows-core:components` §1), every other run
carrying it; and an item an older pointer wrote naming a pull request by its number alone, until a run settles
it. One can leave sooner than it should: blame names the commit that put a line on the branch the
checkout stands on, so a block or a `_conformance.md` of an item's waiting datetime's own day that a
later commit of that same day carried — a squash merge, a hand commit of a handoff its run
declined, a later run's flush — is dated by that commit and can settle the item though it was
written before that datetime; and so can a block whose heading, or a `_conformance.md` whose `Run:` line, carries a local date ahead of UTC,
written between local midnight and UTC midnight: its day is later than the UTC day it was written
on, so the day-first rule reads it as later than a waiting datetime of that UTC day that came after it; and an item whose waiting datetime an older pointer wrote in a local time behind UTC with no offset, or as a date alone written behind UTC after UTC midnight, can leave sooner too, since that datetime is read as UTC, or as the end of its UTC day, and so as earlier than it was.
Where
no pointer stands yet, there is nothing to carry.

**Redact before writing.** The `Carry-forward decisions` line may summarize
content pulled from a PRD or the session — redact any secret,
credential, token, or PII. A resume pointer records *what to do next*, never a
sensitive value.
<!-- /part -->

<!-- part: guidance -->
## 2. The suggestion — role-aware (reads next-phase-offer's role labels)

`next-phase-offer.md` already role-labels every next option (PM / PA / PE / Dev / Security Engineer). For
each next option the offer names, compare its role to the just-finished command's role:

- **Same role** (e.g. `/design E1 → /design E2`, Dev→Dev) → suggest **`/compact`** —
  context still relevant, keep the thread.
- **Different role** (e.g. `/epics` PE → `/design` Dev) → suggest **`/clear`** as the
  better choice when one person keeps wearing both hats (the prior role's reasoning is
  now noise). `/compact` still works if continuing right away; a genuinely different
  person just starts fresh and re-reads disk.
- Next options **span both** (e.g. `/create-prd` → PM `/release-notes` OR hand to PA/PE) →
  present **both branches**: "continuing as PM → `/compact`; handing off (even to
  yourself) → `/clear`."
- **User is done / ending the session** → suggest nothing.

Do NOT hardcode a per-command compact/clear verdict — read the role labels the command's
own `next-phase-offer` output already carries. The role graph is owned by
`next-phase-offer.md`; it is not duplicated here.

## 3. Mid-run suggestions & non-pipeline big commands

- **`/implement` suggests no `/compact` mid-run.** Its step groups are dispatched back to
  back, with no user turn between them to act on a suggestion, and its run-state file
  carries the run across an automatic compaction; a step list past one run's reach is
  decomposed into a unit of its own (`context-management.md`'s *Decompose*).
- **`/vuln`, `/upgrade`** (big, non-pipeline, no role transition) → a plain end-of-run
  **`/compact`** suggestion only; no `resume.md` (durable state is the branch/PR).

## 4. Session-name aid

**A command prints the aid where its own `### Context hygiene` block carries the line — that block,
not any argument shape, is what settles it.** Read off those blocks, the set is the PA/PE/Dev ladder —
`/create-ard`, `/epics`, `/specify`, `/design`, `/ready`, `/implement`, `/document`,
`/release-notes` — plus the two PM effort-proposal commands, `/prd-proposal` and `/brd-proposal`.
For those, print a suggested `/rename <KEY>-<slug>-<role>` line so the user can relocate the session
in `claude --resume` later (e.g. after going home).
<!-- /part -->

<!-- part: core -->
`<KEY>` is the key that named the folder this run resolved — a PRD key on the PA/PE/Dev ladder, the
root BRD key for `/brd-proposal` — and `<role>` is the just-finished command's lane tag
(pm / pa / pe / dev).
<!-- /part -->

<!-- part: guidance -->
Guidance-only — a command cannot run `/rename` itself.

**Do not restate that set as "every command that takes a `<PRD>`".** Argument shape does not settle
it: `/implement`'s address is optional (absent → the run is **direct**) and `/document`'s Mode B
takes none at all, so the phrase is false of two of the commands named above — both of those modes
sit in §1's `**Skipped**` list and write no pointer, so the aid question never reaches them; and
`/brd-proposal` resolves a BRD container rather than a PRD, so the phrase excludes a command that
does print the line. The block a command carries is the whole of the test.

**`/idea` and `/create-prd` are excluded** from the rename aid, and the reason is the phase
rather than the key. It is **not** that a PM run has no key to name a session after: both
commands take a mandatory key as their first argument and refuse without one
(`IDEA_NEEDS_KEY`, `CREATE_PRD_NEEDS_KEY`), so the key naming the folder is in hand before
either writes anything. The exclusion stands because the PM ideation phase is short enough
that no label is worth auto-suggesting; the PM names the session manually if they want one.

**`/update-prd` and all six commands of the BRD-to-PRD route carry no `/rename` line either** —
`/brd-intake`, `/brd-split`, `/prd-ground`, `/brd-interview`, `/brd-package`, `/brd-reconcile`.
Each of the seven writes a resume pointer, so §1's omit-condition has to dispose of them, and it
does so off their own blocks rather than off this list. None of them states a reason of its own and
none is invented here; `/prd-ground` is the one that also runs off the route, on an idea-route PRD
folder, and carries no line there either.

## 5. Contract (5 rules)

1. **Guidance-only** — never auto-invokes `/compact`, `/clear`, or `/rename`.
2. **Prepare-first** — the disk flush (resume pointer) always happens before the run
   ends, so acting on the printed suggestion is safe. Prepare is unconditional
   (PRD-scoped), save on a run carrying `specs_git: misrooted` (§1); only the
   suggestion is adaptive. The canonical terminal order is:
   **deliverable + handoff → feedback → follow-ups → cost → `resume.md` →
   `commit-artifacts` → the run's last printed output**. What binds every
   command is the **emitter tail** — feedback → follow-ups → cost →
   `resume.md` → `commit-artifacts`. A command's deliverable-side finish may
   sit anywhere relative to the tail, including between its members, at
   whatever point suits it: `/document`'s conditional `Phase 8.5 — Finish &
   handoff` sits between feedback and follow-ups — it is the docs-repo git
   finish, while `emit-auto` writes into `$SPECS_PATH`, so the two touch
   different repositories and their relative order carries no consequence
   (`${CLAUDE_PLUGIN_ROOT}/references/specs-repo-git.md` §4).
3. **Role-aware via a single graph** — the compact/clear split reads
   `next-phase-offer.md`'s role labels; the role graph is not duplicated here.
4. **Mode-aware** — direct / doc-edit / non-pipeline / pre-PRD runs → no
   `resume.md`, no `/rename`, and the suggestion degrades to a plain optional `/compact`
   note (or is omitted, consistent with `next-phase-offer`'s mode-aware omission).
   **Three reasons sit in that set and only one of them is "no PRD anchor"**, exactly as §1
   separates them: `/implement` direct mode and `/document` Mode B have no PRD directory to
   write into; `/vuln` and `/upgrade` are non-pipeline runs whose durable state is the branch
   or PR already on disk (§3); and `/idea` and `/frames` do resolve one, and are exempt
   because neither is a phase a later run resumes.
5. **Never blocks** — a nudge appended to the Final Report, exactly like the next-phase offer.

## Surface

A short **`### Context hygiene`** block appended right after the `### Next step` section
at the END of the command's Final Report (guidance-only prose), plus one invariant citing
this reference. `/vuln` + `/upgrade` place the `/compact` line near their
`impl-maintenance` handoff. `/implement` places none mid-run (§3).
<!-- /part -->

<!-- part: resume-environment -->
## 6. Resume environment — the session file records where the run stands, and a resumed run compares it

A run can be resumed in an environment other than the one it started in — a later invocation
resuming its session file, or the conversation itself resumed (`claude --resume`, a continuation)
in another container — with `$SPECS_PATH` and `$REPOS_PATH` pointing elsewhere and the reference
loader on another install. Unchecked, such a run goes on to branch, write and commit in a
repository it never resolved. §7 checks every run against the line its preflight printed, asking
nothing; this section checks a run that keeps a session file against that file, and asks. It is cited by every
command that keeps a session file it resumes from: `/design` (`_design-session.md`), `/specify`
(`_session.md`) and `/implement`, whose session file here is its run-state file,
`$(git rev-parse --git-path dev-workflows/implement-run.json)` in the code repository, which a later
`/implement` in the same worktree resumes from (**`/implement`'s record**, under **Record**).

**Record.** Whatever step first writes the session file — a fresh run's first write, in whichever
phase its command makes it, or the file a *Start fresh* answer begins again — opens it, after its
title, with:

```markdown
## Run environment

- specs_path: <realpath -- "$SPECS_PATH", or unset where $SPECS_PATH is unset or empty>
- specs_origin: <what git -C "$SPECS_PATH" remote get-url origin 2>/dev/null | python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" redact-url || printf unknown prints — none where get-url prints nothing, unknown where the helper cannot run — or none where $SPECS_PATH is unset or empty, since git -C "" reads the current directory's repository>
- repos_path: <$REPOS_PATH as the citing command resolved it, verbatim, or unresolved where it resolved none>
- reference_loader: <the base directory the harness named for the workflows-core:reference skill when it loaded in this run, or unobserved where it named none>
```

**`specs_origin` is origin's URL redacted**, since a session file is committed with the run's deliverable: `redact-url` is `scripts/specs-git.py`'s one redaction rule — `${CLAUDE_PLUGIN_ROOT}` being `workflows-core`'s root, as in every call this file names — which strips everything after a `<scheme>://` URL's `://` through the last `@` it holds, so neither a token in origin's URL nor one a `url.<base>.insteadOf` setting injects into what `get-url` prints is ever written there; it keeps an `ssh://` URL's plain login name (letters, digits, `.`, `_` and `-`) where that is the URL's one `@`, and an scp-like `<user>@<host>:<path>`'s user where that is a plain login name too, each an SSH login name, and prints `none` where `get-url` printed nothing. Where the helper cannot run, the call prints `unknown`, never `none`: a value that could not be read is never taken for a repository with no `origin`.

**Redact the record before reading it.** A session file an earlier release wrote can hold origin's URL whole in its `specs_origin`, credential and all, and reading it would print it. So before a run first reads a session file it did not create in this run — the read-back of its resume-vs-fresh question, a picker's look into it, a stage resume — and again at each point under **Compare**, it makes one Bash call, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" redact-url --session-file '<the session file's absolute path, each ' it holds written '\''>'`, never typing the recorded value into any command. It writes every `specs_origin` the file records over in its redacted form wherever the two differ — whatever its section, its bullet, bold around its name or colon, the spacing, or the case of the name or of the heading above it, a value in backticks kept inside them — so the file carries no credential from here on, before any commit, whatever a comparison then answers, *Stop* included — every other byte of the file kept, and prints nothing where there was nothing to write over, or **the credential line** where there was, or where a line naming `specs_origin` still holds a user part the call does not rewrite, which the run prints as it stands:

`Credential warning: an earlier release recorded origin's URL with its user part, which can be a credential, in <file>, and it may have been printed, committed and pushed: where it is a credential, rotate it, and remove it from the history of every repository it was pushed to.`

— `<file>` the file it was found in. The same line is printed, each time with its own file, by `/dev-workflows:implement`'s `run-state.py peek`, on stderr, by a run-folder command where `run-folder.py open` returns it as `credential_line` (`workflows-core:run-folder`), and by every `docs-workflows` command that reads a docs profile, for that profile (`workflows-core`'s `origin-url` skill, `--profile`). Where the call exits non-zero, it could not read the file, write it, or rid it of the credential — a line naming `specs_origin` still holds a user part the call does not rewrite, so it fails closed: print its line, and take that as a mismatch — `session file: unreadable at <path>` where its line says the file could not be read, `session file: not redacted at <path>` where it says the file could not be written or could not be redacted — on which *Stop* is taken, asking nothing, wherever the call ran, before a read-back as at a point under **Compare**: the file may still hold the credential, and *Stop* commits nothing.

**A run that stops puts the file back.** A run can write more than one session file over — a command that re-points its folder after the first call, or takes a further unit, redacts each folder's file in turn — so it notes the path of each file that call wrote over, the call having printed the credential line for it. Where that call wrote one or more session files over in this run and the run then stops — any stop of the citing command, a *Cancel* that ends it, or *Stop* below — it makes one more Bash call for each such file, after the last comparison the run makes — point 3's, where its stop tail runs that point first (**Compare**, below), since that point's redaction call would write the file over again, re-printing the credential line — and before that tail's first write or its `commit-artifacts`, whichever comes first: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" redact-url --session-file '<that file's path, each ' it holds written '\''>' --undo`. It writes the file back as the specs repository's HEAD holds it where the redaction is the only change the file carries, and otherwise changes nothing — a file the run has written into since, one HEAD does not hold, one outside a repository — and prints nothing. So a run that writes nothing into a file it redacted leaves that file as it found it, never a modified committed file that `workflows-core:specs-repo-git` §3.3's G1 would hold back every later preflight on; and a run that goes on commits each file it redacted with its deliverable — its session file in the folder it hands off, and, declared in the same handoff's `deliverable_paths`, each other file it wrote over that no earlier handoff of the run declared. The credential stays in HEAD's copy, where it already was — the credential line has said to rotate it — and the next run redacts the file again. Where a call exits non-zero, print its line and go on: that file then stays redacted.

A session file that holds no such section when the run resumes it — one an earlier release wrote —
gets it at that resume, from the values resolved then, and the run says in one line that there was
nothing to compare. *Go on in the current environment* (under **On a mismatch**) rewrites the
section with the values resolved now.

**`/implement`'s record** is the same four members, written as one JSON object into its run-state
file's `run_environment` key, never as a section, by Phase 1.4's `init`, from the object it is
handed, when it creates that file — a fresh run's first write into it, or the file a *Start fresh*
answer leads to. Each is resolved as **Record**'s template resolves it — `specs_origin` through `workflows-core`'s `origin-url` skill, which makes **Record**'s call — so `specs_path` reads
`unset` and `specs_origin` `none` where `$SPECS_PATH` is unset or empty, as on a direct run with no
specs tree, and `repos_path` always reads `unresolved`, since `/implement` resolves no `$REPOS_PATH`
— so that member is never compared. On a resume, wherever this section reads the
`## Run environment` section, `/implement` reads that key, off the file as its Phase 0 `peek`
printed it; a key that is `null` is a file with no section; and wherever this section writes or
rewrites that section — the record a file without one gets at that resume, or *Go on in the current
environment* — `/implement` writes the key with `run-state.py set`, once its resume has taken the
file over (`init --resume`), since until then the file is the earlier session's. **`/implement` makes no redaction call of its own**: `run-state.py`'s `peek`, `open` and `read` print `specs_origin` redacted, `peek` printing the credential line on stderr where the file holds the value whole, and every write it makes stores it redacted, `init --resume` — the resume's first write, whatever the comparison answered — among them. A *Stop* at point 1 comes before `init --resume`, so the file, which sits in the code repository's git directory and is never committed, keeps the earlier release's value until a later resume takes it over. In the
`RESUME_ENVIRONMENT_CHANGED:` stop line, `<address>` is the file's `key`, left out on a direct run,
and `<session file path>` the run-state file's path. `/implement` compares at point 1 alone.

**Compare** at three points, each named by the citing command:

1. **On a resume** — the run took the resume option of its resume-vs-fresh question, or resumed a
   session file its picker offered — once the command has resolved `$REPOS_PATH`, or, in a command
   that resolves none, straight after the preflight, and before anything the resumed run writes
   after Phase 0's preflight.
2. **Before the deliverable write that leads to `handoff-to-main`**, and so before the handoff.
3. **Before the run's first write in its emitter tail** — feedback, follow-ups, cost, `resume.md`
   (§5 rule 2) — and so before the terminal `commit-artifacts`, unless an earlier comparison this
   run ended in *Stop*.

Points 2 and 3 run on every run that created or resumed its session file, in a command that names
them: a resumed conversation is not something the run can observe, and this comparison is what
observes it. A command that names point 1 alone — `/implement` — leaves its handoff and its tail to
§7's `env-check`, which compares them with the line its preflight printed. **Each point loads
this part afresh** —
`Skill(skill: "workflows-core:reference", args: "session-hygiene resume-environment")` — even where it is already in the conversation word for word, the one
exception to the citing command's load-by-part rule: that load is what has the harness name the
loader's base directory now, and `reference_loader` now is the directory it names. Resolve
`specs_path`, `specs_origin` and `repos_path` again in one new Bash call, exactly as **Record**
resolves them — never from this conversation — and read the section from the session file at the
absolute path the run holds for it, once **Redact the record before reading it**'s call has run on that file. `reference_loader` is compared only where neither side reads
`unobserved`, and `repos_path` only where neither side reads `unresolved`. Every value compared
equal → go on, silently. At point 2 or 3, a session file that cannot be read at that path is a
mismatch, `session file: unreadable at <path>`, and a readable one with no such section is one
too, `run environment: not recorded`.

**`specs_origin` compares redacted, and `unknown` is a value that could not be read.** The redaction call has written the recorded `specs_origin` over in its redacted form, and **Record**'s call resolves the value now the same way, so the two compare as they read, and a mismatch line or the stop line prints each as it reads. A `specs_origin` reading `unknown` — the helper could not run when it was recorded, or now — is compared as unreadable: against `unknown` it is not compared, as `unobserved` is not, since nothing was read either time; against a URL or `none` it differs, and that difference is never by itself another specs repository — at point 1 it is asked with the second array below, and at points 2 and 3 *Go on pinned to the recorded environment* is not offered on it.

**On a mismatch, stop and ask; never go on silently.** Print each field that differs as
`<field>: recorded <value> — now <value>`, then ask. At point 1 every path the run holds was
resolved by this invocation in the current environment, so going on there is sound, and it is
recommended — the same specs repository reached another way, as after a container restart — save
where `specs_origin` differs, neither side reading `unknown`, which is another specs repository, where *Stop* is:

`choices: ["Stop — write nothing more (Recommended)", "Go on in the current environment — record it in the session file"]` where `specs_origin` differs;

`choices: ["Go on in the current environment — record it in the session file (Recommended)", "Stop — write nothing more"]` otherwise.

At point 2 or 3 the paths the run holds were resolved in the recorded environment, so the only
way on is to pin it:

`choices: ["Stop — write nothing more (Recommended)", "Go on pinned to the recorded environment"]`

— offered only where the recorded `specs_path` is an existing directory whose `origin`, resolved as
**Record** resolves it, reads the recorded `specs_origin` now, neither reading `unknown`, and each recorded `repos_path` entry, where one is recorded, is an
existing directory. Where it is not, there is no way on to offer: print the mismatch and take
*Stop*, asking nothing. *Go on pinned to the recorded environment* starts every later Bash call of
the run — a later comparison's included, which then compares equal — with
`export SPECS_PATH='<recorded specs_path>';`, followed by 
`export REPOS_PATH='<recorded repos_path>';` only where the recorded `repos_path` is not `unresolved`. A `reference_loader`
mismatch is not undone by pinning — every reference loaded from here comes from the current
install — and the final report names it. A free-text answer is normalised into the array's
options or the question is asked again; a typed cancel is *Stop*.

**_Stop_ sets `specs_git: misrooted` for the rest of the run**, with its stop line, `RESUME_ENVIRONMENT_CHANGED:`,
as the notice that set it — reusing that flag's handling, `workflows-core:specs-repo-git` §3.1, rather
than adding a flag, because the case is one it records: the run is no longer in the environment
it recorded. So the run writes and hands off nothing more — `handoff-to-main` refuses on the flag
— and goes on to its terminal phases, where every emitter of the tail falls to report-only, no
`resume.md` is written, and `commit-artifacts` skips, re-emitting the stop line. `specs-repo-git` §4 step 1 and
`workflows-core:phase-handoff` §2.1, which repeat the notice that set the flag, name this stop line
as that notice. What the run already wrote
stays where it is. The stop line is:

`RESUME_ENVIRONMENT_CHANGED: <each field that differs, recorded and now> — nothing more was written. Restore the recorded environment and re-run '<command> <address>', which resumes from <session file path>.`
<!-- /part -->

<!-- part: env-check -->
## 7. `env-check` — the environment a run started in, compared before it writes

A conversation resumed in another container — `claude --resume`, a continuation — goes on against whatever `$SPECS_PATH` and `$REPOS_PATH` name there, and only the commands §6 serves keep a record to compare it with, at the points each names — `/implement` only when a later invocation resumes its run. So every run prints its environment once, at its start, and `env-check` compares the environment it stands in with that line before the run writes into the specs repository. Prompt-free, as `workflows-core:specs-repo-git`'s two entry points are (its §1 rule 7): a question at the first write would come after the work, and the operator re-runs where the run started instead.

**The line.** `specs-preflight` (`workflows-core:specs-repo-git` §3) prints, on every run and before its first act, what this one Bash call prints, which `scripts/specs-git.py` runs as written — its selftest holds the two equal:

```bash
printf 'Environment: SPECS_PATH=%s (origin %s), REPOS_PATH=%s\n' \
  "$(if [ -n "${SPECS_PATH-}" ]; then realpath -- "$SPECS_PATH" 2>/dev/null || printf '%s' "$SPECS_PATH"; else printf unset; fi)" \
  "$(if [ -n "${SPECS_PATH-}" ]; then git -C "$SPECS_PATH" remote get-url origin 2>/dev/null | python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" redact-url || printf unknown; else printf none; fi)" \
  "${REPOS_PATH-unset}"
```

The conversation carries the line, and the conversation is the one thing a resume takes to another container. **Where the run carries `$SPECS_PATH` from an answer** — the *Set SPECS_PATH* question of `workflows-core:escalation-rules`' *Required path environment variable unset* — rather than from its environment, the call runs with that value exported first, `export SPECS_PATH='<the value>';`, here and at every re-run below, so the line records the path the run writes to.

**Origin's URL is printed redacted.** The line's origin is what `redact-url` prints of `git remote get-url origin`'s output: `scripts/specs-git.py`'s one redaction rule, which strips everything after a `<scheme>://` URL's `://` through the last `@` it holds — so neither a token in origin's URL nor one a `url.<base>.insteadOf` setting injects into what `get-url` prints is ever printed — keeps an `ssh://` URL's plain login name where that is its one `@`, and an scp-like `<user>@<host>:<path>`'s user where that is a plain login name, each an SSH login name, keeps a `file:///` URL and a path whole, and prints `none` where `get-url` printed nothing; where the helper cannot run, the line reads `unknown`, never `none`. `${CLAUDE_PLUGIN_ROOT}` is `workflows-core`'s root, as in every call this file names; `specs-git.py` sets it to its own where it runs the line. **Every value of origin's URL the family prints whole, writes, records or commits takes the same rule** — this line, §6's `specs_origin`, a docs profile's `source_repos[].origin` (`workflows-core`'s `origin-url` skill), a run folder's identity (`scripts/run-folder.py`'s byte-for-byte copy) and `/dev-workflows:implement`'s run-state file (`run-state.py`'s copy) — so any two of them compare equal; a notice handed on, and every line of git's that `specs-git.py` itself quotes (`workflows-core:specs-repo-git` §6), go through the same script's `redact_text`. **Git's own output from a call that reaches a remote is read redacted, or not at all.** Where the server refuses a credential that origin's URL carries in its user part, git prints that credential whole — `fatal: could not read Password for 'https://<token>@<host>': …` — and an older git or a transport helper can print the URL whole on other failures too. So every `fetch`, `pull`, `push`, `ls-remote` and `remote set-head --auto` the family runs by hand keeps git's output inside its own Bash call, which reads it in one of two ways, so that no line of it reaches the run's output, a record or a question unredacted, nor the Bash tool's own output. **Not at all**, open to every call: the call discards git's output, or holds it in a shell variable that only a `case` test reads, and prints its exit status and a fixed reason of its own, so the run quotes `git exited <n>` and never a line of git's; a call that reads only the ref lines `ls-remote` prints on its standard output, which name no URL, discards git's standard error alone, as `workflows-core:phase-handoff` §2.1's probe does. **Redacted**, open only where the call can name a copy of `redact_text`: in a `workflows-core` agent, or a reference that names `${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py`, the call pipes git's output through that script's `redact-url --text`, and in `dev-workflows` through `scripts/run-state.py redact-text`, which holds `redact_text` byte for byte — as `workflows-core:phase-handoff` §2.5's push and `dev-workflows:code-handoff` §2.5's do, the exit status printed on the output's last line, or as `out=$(<the git call> 2>&1); rc=$?; printf '%s\n' "$out" | <the redactor> || printf '<verb> output not shown: the redaction helper could not run\n'; printf '<verb> exit %s\n' "$rc"`, the exit status printed after the redacted output, where the redaction's 65536-character cap cannot hide it. Every line of git's such a run quotes, records or asks with is a line of that redacted output, never one typed from anywhere else, and where the output was not shown, `git exited <n>` stands in its place. Everywhere else not at all is the only way: in `docs-workflows`, `product-workflows` and `security-workflows`, which ship neither script, in `workflows-core:architecture-promotion`, which runs with `/product-workflows:promote-decisions`' scripts directory, and in `workflows-core:specs-repo-git` followed by hand, where its script cannot start (its §6). A command a stop prints for the operator to run is the operator's: no run makes it or reads what it prints. **A command that needs less than the URL never shows it.** One that reads a clone's URL only for its slug (`workflows-core:components` §1), its `<owner>/<repo>` (`docs-workflows`' `docs-profile-schema.md`) or its host and path pipes `git remote get-url origin` into that derivation in the same command, so only the slug, or the host and path, each stripped through the URL's last `@`, reach the run's output, and a URL holding a line break gives nothing; one that only tests that there is an `origin` runs `test -n "$(git -C … remote get-url origin 2>/dev/null)"`, which prints nothing; and `owner-repo` (`workflows-core:phase-handoff` §2.6.1) prints no URL. **What it does not cover:** a `Read` of a file that holds a URL some other way shows it as the file holds it; `workflows-core:feedback-emission` §1.1 strips such a URL's userinfo before any of a transcript is written down. And two repositories whose origin paths end in the same text after an `@` — `https://host-a/acme/repo@v2.git` and `https://host-b/x/y@v2.git` both read `https://v2.git` — give one value, which no comparison here tells apart, since the rule fails closed on an `@` after the first `/`, as an scp-like `git@host-a:t/s@1.git` and `git@host-b:u/x@1.git` both read `1.git`. That cost is accepted: GitHub's and GitLab's repository and owner names take no `@`, and each comparison that reads one value for two still compares `SPECS_PATH`'s real path, so it misses a change of origin only where that path stays the same.

**`env-check`** — run where its callers say, each time afresh:

1. **Find the last `Environment:` line this run printed** — since this command's invocation, never one an earlier run in the same conversation printed. **Where there is none** — a run started before this release, or one whose preflight did not run — pass: there is nothing to compare.
2. **Where §6 pinned the run** (*Go on pinned to the recorded environment*), pass: §6 compares it at the same points, against the values it pins, and the `REPOS_PATH` it exports is its command's resolved value rather than the variable this line records.
3. **Run the line's Bash call again, as a new call** — never answer from the conversation — and compare what it prints with that line, whole; a line reading `unknown` compares as it reads, equal to one that reads `unknown` too, since nothing was read either time, and different from any other. **Where the two differ, compare their redacted forms, never typing the line step 1 found into a command**: an earlier release printed origin's URL whole, which this one prints redacted. Run, in one new Bash call, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" redact-url --env-line-of /<name> --started <stamp>` — `/<name>` and `<stamp>` as the `specs-git` skill's end call names them, `--started` left out where no start call of this run printed JSON — which prints the line the run's start recorded in its state record, its origin redacted and every other character kept, and compare what it prints with the line printed now, whole. Where it prints nothing — the run's start ran by hand, so no record holds the line — or exits non-zero, the two differ.
4. **Equal → pass, silently.** **Different → set `specs_git: misrooted` for the rest of the run** and print, once per run however many times this runs:

   `Environment changed: started in <the values the line recorded>, now <the values printed now> — nothing more is committed, handed off or recorded here, and what this run already wrote stays where it is. Re-run in the container the run started in.`

   `<the values the line recorded>` is the line `redact-url --env-line-of` printed in step 3, without its `Environment: ` label, so the notice names no credential the line step 1 found held; where that call printed nothing, it is the line step 1 found, without its label, with its origin value — the text between ` (origin ` and `), REPOS_PATH=` — written `not shown`.

**The flag does the rest, everywhere it is read** — `workflows-core:specs-repo-git` §3.1 records this as one of its setters: `handoff-to-main` refuses (`workflows-core:phase-handoff` §2.1, which repeats this notice), every emitter of the tail falls to its report-only tier, no `resume.md` is written, and `commit-artifacts` skips, repeating the notice. A new flag would need every one of those consumers taught it; this one is already honoured by all of them, and the case is one it records: the run is no longer in the environment it started in.

**Callers.** `handoff-to-main`, first in its §2.1 gate, and the first step of every write of the tail: `workflows-core:feedback-emission` §2, `workflows-core:followup-emission` §2, `workflows-core:cost-emission` §8, and this reference's §1 before it writes `resume.md`. So a command that never hands off — `/dev-workflows:vuln`, `/docs-workflows:document`, `/security-workflows:scan` — is still checked before its first write of the tail. And, where the record the run's start made stands (`workflows-core:specs-repo-git` §7), that reference's §4 step 1 compares the `SPECS_PATH` half of the run's `Environment:` line itself, at the end, so a run whose tail wrote nothing is still checked before its commit. A deliverable a command writes before its handoff is not covered: it lands where `$SPECS_PATH` names at that moment, and §6 alone checks before that write, for the commands that name its point 2.
<!-- /part -->
