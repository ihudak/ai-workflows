# Follow-up emission — Shared Reference

Single source of truth for the family's follow-up emitter. A terminal
"Emit follow-up tasks" phase in each of its callers cites this file and executes its steps inline —
the orchestrator owns every prompt. The callers are the commands that load it, which is a recipe
rather than a list, because a list here went stale as callers were added:
`grep -l 'args: "followup-emission")' plugins/*/commands/*.md` — fifteen today (`/implement`, `/ready`, `/conformance`,
`/epics`, `/prd-proposal`, `/brd-proposal`, `/document`, `/release-notes`, `/docs-init`, `/docs-brand`,
`/docs-audit`, `/docs-write`, `/docs-verify`, `/docs-capture`, `/security-workflows:scan`).

**Self-contained, and no longer mirroring anything.** This file used to mirror a companion plugin's
Obsidian task-line and vault conventions, because its output landed in a vault. It writes plain
markdown into `$SPECS_PATH` now, so there is no upstream to keep in sync with and no dependency —
runtime or editorial — on any other plugin.

## 1. The task line

    - [ ] <one imperative line naming the out-of-scope action> — <why it is out of scope>

Plain markdown, in a plain checklist. No effort symbols, no priority glyphs, no tags, no date
markers.

**That is a deliberate simplification, not an omission.** This emitter used to render an
Obsidian-Tasks line — a Fibonacci effort checkbox, priority and date symbols, and `#tags` reused from
a vault's own tag index — because its primary target was a file inside an Obsidian vault. It writes
into the specs repo now, where none of that renders and all of it is noise a reader has to skip.

**Link, never restate.** Where a follow-up refers to something the run already wrote — a
`<KEY>-implementation-gaps.md`, a report section — the line links it rather than summarising it. A summary
in two places is a summary that drifts in one of them.

## 2. Where it lands

**`follow-ups.md` in the folder the run resolved**, appended — or, where the caller names a
folder (§8), that folder: `/dev-workflows:implement`, whose Epic picker can choose an Epic under a
PRD address, names the folder its implementation record goes in, so every run of one unit writes
into one file however the unit was addressed; `/dev-workflows:conformance`, whose PRD run queues
items for several units, names one folder per item, so each lands in the file of the unit its line
asks a run of; and `/security-workflows:scan` names the unit's folder for each finding's line and,
for its line for the product architect (the PA, §6), which asks a run of
`/product-workflows:create-ard` on a PRD, the folder that holds that PRD. One file per PRD or Epic
folder, alongside the artifacts the follow-ups are about.

**Run `env-check` first** (`Skill(skill: "workflows-core:reference", args: "session-hygiene env-check")`, `session-hygiene.md` §7), before this section's first rung: it sets `specs_git: misrooted` where the run no longer stands in the environment its preflight printed.

**No folder resolved, or the run carries `specs_git: misrooted` (`specs-repo-git.md` §3.1, which names every setter) → report-only.** The follow-ups stay in the Final Report and the phase emits a
one-line notice naming its reason: `⚠ No resolved folder — N follow-up(s) kept in this report only.`, or,
under the flag, whether or not a folder resolved, `⚠ SPECS_PATH is misplaced, or the run's environment changed (specs_git: misrooted) — N follow-up(s) kept in this report only.` **NEVER write into
the current working directory**, which may be a code repository.

**That is the whole ladder now, and it used to have four rungs.** The vault was the primary target,
`$SPECS_PATH` the second, a directory beside an import the third, and report-only the last. With no
vault and no import, two rungs described places that no longer exist. A run that resolved a folder and
carries no `specs_git: misrooted` is byte-identical to what it was — it took the `$SPECS_PATH` rung then
too. One that carries the flag is the one change: it now reports where it used to write.

## 3. Verbose notes

Some follow-ups need more than a line — a table, a multi-step context, a paste-ready draft. Those go
in the **same file**, as a section below the checklist, and the task line links the section.

There is no separate notes file. `Journal.md` existed because a vault kept notes apart from tasks;
one markdown file per folder keeps them together, which is where a reader looking at the folder will
find them.

## 4. What no longer produces follow-ups

**The three round-trip chores this emitter mostly carried are gone**, and a reader who remembers them
should not go looking: *paste the PRD into the tracker*, *paste the release note into the tracker*,
and *re-import the increment*. No command performs a round-trip, so none of the three is ever
emitted.

What survives is the **out-of-scope finding** — `/implement` naming work it deliberately did not do,
`/ready` naming a coverage gap. Those outlive the session, which is why they are written down at all.

## 5. Idempotency / dedupe

Pipelines re-run. Before inserting, READ the existing tasks in the target
section and SKIP any whose stable key already appears. **Stable key** = the
finding's identity: `key` + (file path | gap-id | signal-type | other repository + unit). The other repository is compared in §6's ``repository `<name>` `` form — the name between the backticks after `repository `, exactly, any `(not given)` after it ignored — so `api` matches neither `api-gateway` nor a `src/api/` path; and the unit is compared as the whole address inside the line's `` `/dev-workflows:implement …` `` span, exactly, so `/dev-workflows:implement ACME-90-01` matches neither `/dev-workflows:implement ACME-90-01-02` nor an `ACME-90-01` named elsewhere on the line. **For that identity a match is change by change**: a run from that repository can implement exactly what its open tasks list — on an Epic whose target is another repository, `/dev-workflows:implement`'s companion run (§6) — so a match on repository and unit skips only the changes a line for that pair already names, in any words, whether the line is open or ticked (a ticked line's change is done). The rest go on a new line for the pair, worded as §6 says, so no change this run found there is lost, and a ticked line blocks nothing it does not name. Report a
match as `SKIP — already exists`; for the other-repository identity a match is a line set naming every change this run found there, and a partial one is previewed as the new line with `SKIP — already exists: <the changes a line names>` beside it; never
re-insert.

**Withdrawing a follow-up.** One caller edits a line this emitter wrote: `/dev-workflows:conformance`, when a `fix-code` decision whose follow-up an earlier run of it emitted — an Epic run's, or on a re-run a PRD run's own — no longer stands (that command's record format, `dev-workflows:conformance-format`): the PE's PRD run overrules a Dev's, or, on any run, its requirement is withdrawn or no longer in its document — wherever the checkout's copy holds the line. A line the checkout's copy does not hold yet — one a Dev's record still on an unmerged `conformance/` branch queued, or one a session branch (`specs-repo-git.md` §8) still carries — cannot be edited from here: the run names it in its report, and a later PRD run ticks it once the checkout holds it (that command's Phase 5). It is not left to be built meanwhile: a PRD run records every line it rules must not be built — an overrule's, a withdrawn or orphaned requirement's — verbatim on its own record's entry as `withdraws:` (`dev-workflows:conformance-format` §3), and `/dev-workflows:implement`'s read-back skips an open task whose line equals one, reading the PRD folder's record in the worktree and at the default branch (that command's Phase 1). The edit ticks the line and appends why, never deleting it: `- [x] <the line as written> — withdrawn: <PRD-KEY>/[DD#n]` for an overrule, and `- [x] <the line as written> — withdrawn: <KEY>/[DD#n] (requirement withdrawn)` or `(orphaned)` otherwise. A ticked line counts as done, so a later `/implement` of the unit does not read it back as open. The suffix does not change which task the line is: `/dev-workflows:implement`'s read-back compares a line's changes without it, so a copy at the default branch still unticked and this ticked one are one task, ticked in one. No other caller edits a line, and this emitter itself never does.

**Re-queuing a confirmed fix.** One caller writes a line §5 would skip: `/dev-workflows:conformance`'s PRD run, when the PE confirms a `fix-code` decision whose follow-up is no longer open — ticked, never written because the Epic run's preview cancelled it, or equal to a `withdraws:` value of the PRD run's own record, which `/dev-workflows:implement` skips — or is open only where the PRD run cannot see it, on a session branch (`specs-repo-git.md` §8), and the two lines then stand side by side once that branch merges. A line a `conformance/` branch carrying that Epic's record holds open is not re-queued, since it arrives with that branch; that command's Phase 5 lists every case. The re-queued line ends `— confirmed: <PRD-KEY>/[DD#n]`, and §5's match against a line naming the same change does not apply to it: the PE's confirmation is a new request for that change, not a restatement of the old one. A line already carrying that same `— confirmed:` suffix is still a match, so a re-run does not write it twice.

**A security finding's line.** `/security-workflows:scan` writes one line per finding it queues for a fix, and each carries that finding's `[SEC#n]` (`workflows-core:security-register-format` §3). A line carrying a `[SEC#n]` token is matched only against an **open** line that carries the same `[SEC#n]` for the same repository and unit, each compared as the other-repository identity above compares it — never against a ticked line, and never against a line without that token, in whatever words it names the change. The register decides when a finding needs a fix, so a line for it is a new request each time: the ticked line of an earlier fix does not stand for a finding reopened after that fix landed, and a line another caller wrote for the same change, in its own words, does not stand for the finding either. An open line with the same `[SEC#n]` still matches, so a re-run does not write it twice. A line without the token is matched as before, against every line the other-repository identity reaches, a `[SEC#n]` line included.

**A decision for the PA.** `/security-workflows:scan` writes one line for the PA (§6) per weakness class of a risk the run accepted, where that class's accepted risks recur in a register and no team decision prevents it, on a run that passes `scripts/weakness-classes.py` a PRD key — without one, that script gives the same follow-up as a sentence for the run's report, and no line is written (`workflows-core:security-register-format` §7.4): a class that recurs unprevented, but holds no risk the run accepted, raises none. The line carries no `[SEC#n]`, and is matched by its own identity, never as a line without the token above: three values, each compared exactly as the run holds it — the PRD key, as the whole address inside the line's `` `/product-workflows:create-ard <KEY>` `` span, so `ACME-17` matches neither `ACME-17-01` nor an `ACME-17` named elsewhere on the line; its CWE, as the link text `[CWE-<n>]`, so `[CWE-89]` matches no `[CWE-890]`; and its register, as `(security/<slug>/register.md)`, so `security/api/register.md` matches no `security/api-gateway/register.md`. It matches only an **open** line carrying all three, so a ticked line never stands for it: once the PA has ticked one, a later run that records an accepted risk of the class raises it again while no team decision prevents the class. An open line with the same three still matches, so a re-run does not write it twice.

## 6. Qualifying predicate — what becomes a follow-up

Emit a task ONLY for signals whose action lands OUTSIDE the current change or
requires a MANUAL human step:

- A change another code repository needs (`/dev-workflows:implement` changes code only in the repository it branches, and records one for a run from there, which reads it back: that run's Phase 1 prints the open task and takes its changes into its description, and on an Epic whose `target:` is another repository implements only them, as a companion run); its stable-key identity is the other repository and the unit the task addresses, both named in its task line — the repository written ``repository `<name>` ``, the form §5 compares, once and for the other repository alone (no other repository is written in that form on the line), and the unit as the run it asks for, `` `/dev-workflows:implement <KEY>` `` with the unit's key — the Epic's, or the PRD's for a broad PRD-level slice. **`<name>` is the repository's `<repo-slug>`** (`workflows-core:components` §1) — the last path segment of its `origin` URL, what follows its last `/`, `:` or `@` once any trailing `/` and then a trailing `.git` are stripped, so `git@github.com:team-a/api.git`, `https://user@github.com/team-a/api/`, `git@server:api.git` and a fork's `git@github.com:me/api.git` are all `api`. For one the run was never given, it is the `<repo-slug>` of that repository's component in the run's known set (`workflows-core:components` §3 — the ARD's `components:`, or the Epics' `target:` values) or on its design's `Target span:` line, and, where neither names one, the name the run gives it where it found the change, one name per repository across the run; either way `(not given)` follows the form, outside the identity. For one with no `origin`, which has no `<repo-slug>`, it is its absolute top-level path. **The key holds only as far as the name does.** Wherever two runs name one repository differently — a name the run gave it that is not its `<repo-slug>`, the path of one with no `origin` (on another machine, or in a run not given it), a clone whose `origin` ends in another name (a fork or the repository renamed, a mirror, the same name in another case) — a re-run can add the task again; and two repositories whose `origin` URLs end in the same name share one key, so each one's lines are read back by the other's runs too, and a change a line already names is not listed again (within one run, `/implement` lists both on one line), as their component ids already conflate them. The task's action is one run from that repository. On a unit with no target, or one whose target is that repository, the run there plans the unit's changes itself, and the changes a task lists are what this run saw, never the whole of that work; on an Epic whose target is another repository, the run there implements exactly the changes its open tasks list, so a task lists every change this run found there. A line for a repository the run was not given reads:

      - [ ] Run `/dev-workflows:implement ACME-90-01-02` from repository `server` (not given): add the `/orders` endpoint — this run changes code only in the repository it branched

- Files/pages owned by others (the owner was surfaced and the edit is theirs to make).
- Implementation gaps (PRD vs source; the `<KEY>-implementation-gaps.md`
  draft) → the task links the draft; verbose context → a note (§3).
- Manual publish steps: screenshots to upload (CDN), "publish the release notes",
  "create these Epics in your tracker manually", open-the-PR-by-hand.
- SPEC-VS-PRD ("update the PRD to match the spec").
- A decision another role must record — here `/security-workflows:scan`'s line for the product
  architect (the PA): a weakness class of a risk the run accepted, whose accepted risks recur in its
  register and that no team decision prevents, for the PA to record as an `[AD#N]` with `/product-workflows:create-ard`. The
  scan writes it into the file of the folder that holds the PRD (§2, §8), exactly as
  `scripts/weakness-classes.py` printed it (`workflows-core:security-register-format` §7.4), and
  its identity is §5's *A decision for the PA*.

DO NOT emit tasks for in-scope items the report/draft already tracks: deferred review BLOCKERs (save one whose fix lies in another code repository, which the first bullet takes), skipped tests, in-draft `<!-- TODO -->` markers. Those belong
to the current task and are already carried in the Final Report.

**If no signal qualifies after this filter, the phase is a no-op:** resolve no
target, show no preview, write nothing, and end silently —
the run is byte-identical to one where this phase did not exist.

## 7. Interaction model — batch preview at end-of-run

NO mid-run interruption. After the Final Report
is composed, present the qualifying follow-ups as a batch preview GROUPED BY
TARGET FILE, its rows numbered 1 to N across every group, then act on one confirmation:

    choices: ["approve-all", "Select some (you'll be prompted for the row numbers)", "cancel"]

**The question's own text names every previewed row** — its number and its task line's action, the
text before the line's ` — ` reason — so *approve-all* and *Select some* are answered over rows the
dialog shows whether or not the preview was printed (`${CLAUDE_PLUGIN_ROOT}/references/epic-picker.md`'s
*The cap*). That keeps a long preview proportionate: one short line per row in the question, the
full rows in the preview.

- **approve-all** → insert every previewed row.
- **Select some** → ask at once, in plain text, for the row numbers to insert
  (`workflows-core:escalation-rules` §0, *A selection carries no text*); insert
  those rows, and ask again where an answer names no previewed row. A free-text
  answer to the array that already names row numbers is taken as that subset.
  A typed number is resolved against the numbers the question listed, never
  parsed out of other text.
- **cancel** → write nothing; the follow-ups remain in the Final Report only.

Each preview row shows: its number, the source signal, the target file → section, and the
rendered task line. Nothing is written without one confirmation.

## 8. Caller contract (what a wiring command passes in)

The calling phase provides:

- `follow_up_items` — the qualifying signals it already aggregated in its Final
  Report follow-up sections.
- `key` — the run's resolved key, or `null`.
- `unit_folder` — optional: the folder of the unit the run worked on, where the caller names one;
  §2 writes there in place of the resolved folder, and the caller passes that folder's key as `key`,
  so §5's stable key is the same for every run of the unit however it was addressed. A caller whose
  items belong to different units — `/dev-workflows:conformance`'s PRD run, whose items are each an
  Epic's or the PRD's, and `/security-workflows:scan`'s run that holds a line for the PA (§6), which
  is the PRD's while each finding's line is the unit's — names `unit_folder` and its `key` on each
  item instead, on every item of the call and never beside a call-level `unit_folder`: §2 writes
  each item into its own folder's file, and §5 dedupes it against that file under that key.

The phase applies §6 (filter) → §2 (resolve target) → §1–§3 (render + place) →
§5 (dedupe) → §7 (confirm), then writes. It is ADDITIVE: the follow-ups always
also remain in the Final Report, the phase NEVER commits, and it NEVER writes
into a docs/code repo or the current working directory, where it is not the specs repository. Follow-ups written
into `$SPECS_PATH` are committed later, once, by the run's terminal
`commit-artifacts` step (`${CLAUDE_PLUGIN_ROOT}/references/specs-repo-git.md`
§4).

**Guarded, on a run that keeps a run folder.** Where the calling run carries `run_folder: <path>`
and has finished — the tail before `close-run`, never a stop's — and §6 leaves at least one item,
everything after §6 is effect `tail-followups`
(`Skill(skill: "workflows-core:reference", args: "run-folder run-effect")`). Its outcome is recorded
as fact `tail-followups`, before `done`, for the line the caller's report prints about the write:
`<N> follow-up(s) written to <file>` for each file it wrote into, joined by `; `; or `none written`,
followed by §2's report-only notice where §2 gave one, or by `— the preview was cancelled` where §7's
answer was *cancel*. `done` — skip it, and take the fact's value as the phase's outcome; the
follow-ups stay in the Final Report, as on every run. `none` —
`effect <folder> tail-followups start`, then §2 through the write, then
`fact <folder> tail-followups --set '<the outcome>'` and `effect <folder> tail-followups done`.
`started` — an earlier session began it and never recorded its end: run it again from §2, where §5
skips each line that session wrote, so none is written twice, and the outcome counts what this run
wrote; then the fact and `done`, as on `none`. §7's question is not recorded: a run that finds the
effect `started` asks it again. Without a run folder, and on a stop, the phase runs as above,
unguarded.
