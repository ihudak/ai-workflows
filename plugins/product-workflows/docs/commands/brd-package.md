# /brd-package

Turns a **decided** BRD into a package a customer can actually review. It attacks the package before
the customer does, refuses to build anything while a single self-review finding is undisposed, then
renders a self-contained prompt and a de-Obsidianised bundle for a reviewer with **a vanilla agent
and nothing installed** — no plugin, no skills, no MCP server. It writes the self-review, the prompt,
the delivery note, and the dated bundle.

## Who runs it

`/brd-package` runs in the [pm](../roles-and-phases.md#pm--product-management) role,
cost-attribution phase `brd-to-prd` — the phase shared by every command of the BRD-to-PRD route. It
runs once the slice's own `/brd-interview` round has settled — that register, and the `[C]`
questions it held, are what this command gates on and packages.

## Synopsis

```
/brd-package <BRD-KEY> [--depends-on <BRD-KEY>…] [--skip-costs] [--skip-feedback] [--enforce-model=<model>]
```

- **`<BRD-KEY>`** (mandatory) — the slice this run packages. `resolve-address` searches every
  level it bounds (three) — a root, a slice, an idea-route PRD folder or an Epic folder alike — because a root has to resolve before it can be refused by name;
  format-validated only, never checked against a tracker. **Only a slice is packaged**: a resolved
  root stops with `BRD_PACKAGE_ROOT_LEVEL`, naming [`/brd-split`](brd-split.md) as the way to carve one, and an idea-route PRD folder — a `PRD-`
  folder no BRD carved, carrying no `brd-link.md` — stops with `BRD_PACKAGE_NOT_A_SLICE`, naming
  [`/create-ard`](create-ard.md) and [`/specify`](specify.md) as the way that route goes on, once its PRD is on the default branch wherever the specs tree is a git repository — after [`/create-prd`](create-prd.md), its handoff merged, where the folder holds none yet. An `EPIC-` folder stops with `BRD_PACKAGE_EPIC_LEVEL`, naming the slice the Epic sits in where it sits in one — or, where that slice's `brd-link.md` names no `parent:`, the run stops with `BRD_PACKAGE_BRD_LINK_NO_PARENT` on that slice instead.
- **A slice whose `brd-link.md` names its `parent:`.** [`/brd-split`](brd-split.md) writes a `parent:` into every slice's `brd-link.md`; one a hand edit left with none stops the run with `BRD_PACKAGE_BRD_LINK_NO_PARENT` in Phase 0, before anything is read through it. The stop names the file, prints `git log -p` on it to find the commit that carried the line, and says to restore the line and land it — or, where no commit carried it, to write it by hand as the key of the BRD folder the slice sits in, or to report it. A legacy folder with no kind prefix whose `brd-link.md` names no `parent:` beside its ledger or inventory is read as a BRD container instead, as before (the [`coverage-ledger-format`](../reference/references.md) reference states the stop once).
- **`@<path>` in place of the key** — an `@` token naming an existing directory under `$SPECS_PATH/specifications/` is the address: it resolves that folder and nothing else, the run taking the key the folder asserts, and it is how you get past an `ambiguous` stop naming two folders that assert one key. A bare key beside it — never a flag or a flag's value — naming the same folder is dropped as the same address typed twice; any other such bare token stops with `BRD_PACKAGE_TWO_ADDRESSES`.
- **`--depends-on <BRD-KEY>`** (optional, repeatable) — declares a prerequisite BRD. Persisted
  additively to `brd-link.md`, never replacing what is already there. Any key at any level is
  admissible as the value, so a slice depending on a source-owning BRD and a slice depending on a
  sibling express identically; the declarer is always the slice being packaged. Each resolved prerequisite's own files are copied into the bundle and marked *not
  for re-review*, and each one whose decisions are not yet customer-reviewed is named to the
  customer under *what could still move*.

There is **no `--no-docs` flag**, because this command does no documentation grounding at all — see
[What it does not do](#what-it-does-not-do).

All three run flags apply to this command. `--skip-costs` (or `WORKFLOWS_SKIP_COSTS`) skips Phase 11's session-cost entry, still advancing the checkpoint and dropping any deferred cost record a [ceded](../reference/session-cost.md#ceded-runs) `/prompt-brainstorm` or `/prompt-grill-me` run left pending in this session — see [Session cost](../reference/session-cost.md). `--skip-feedback` (or `WORKFLOWS_SKIP_FEEDBACK`) narrows Phase 11's maintenance step to bugs-only, dispatching `defect-reporter` in place of `impl-maintenance` — see [Session feedback](../reference/session-feedback.md). `--enforce-model=<model>` (or `WORKFLOWS_ENFORCE_MODEL`) pins every dispatched agent in this run — `brd-package-reviewer` (overriding its frontmatter Opus pin), `workflows-core:impl-maintenance`, and, under `--skip-feedback`, `defect-reporter` — to one model, and it is also the flag that changes a degrade path: if no Opus resolves, Phase 1 otherwise degrades `brd-package-reviewer` to the best-available model and records it, which does not happen under enforcement since the enforced model is used instead — see [Model routing](../reference/model-routing.md).

## Everything it sends is read outside your organisation

That single fact is what the command is built around. What it keeps for you — its adversarial
self-review, below, and the run's own bookkeeping — never goes in the bundle or the email. The
customer's reviewer has the bundle and whatever repositories they were able to obtain, and nothing
else: no plugin to resolve a path against, nobody to ask what a citation means, and no way to tell a
missing file from a withheld one.
So the rendered prompt, the delivery note and every document in the bundle carry **no path rooted at
the plugin's install directory, no citation of the plugin's reference files, no slash command, no agent or skill name,
and no section-sign reference** of the plugin's own.

**How the command guarantees that** is a property of its phase order, not of its prose. The review
schema is rendered out of its own file from the boundary that file declares, never in full — the
part above the boundary is where that file deliberately keeps its citations. Every part of the
prompt is assembled from a named artifact rather than written fresh. The de-Obsidianising pass
renders a copy and never edits a source. And the plugin-free scan runs last, over the *finished*
text of the prompt, the note and every bundle document — a hit **stops the run and never sanitises**
(inside the customer's own verbatim content, or a locator naming their own files and headings, it
is reported for the operator to rule on instead, as is a model id your customer's requirement,
code, configuration or documents name, where a grounding finding quotes it, and a model id inside a prerequisite's package,
which is never rewritten and so reaches your customer as written either way, is named in the final
report and left), because a citation that reached the
prompt reached it from a sentence that assumed a reader who has this plugin, and deleting four
characters leaves that assumption in place. A model id that records what your tooling ran on is
removed too — by you, in the file it came from, never by the scan in a copy; one your customer's
own material names is theirs, and is never removed.

## How it runs

```mermaid
flowchart TD
    p0["Phase 0 — Resolve inputs and gate the decided BRD"] --> p1["Phase 1 — Classify + model routing"]
    p1 --> p2["Phase 2 — Resolve prerequisites and their packages"]
    p2 --> p3["Phase 3 — The adversarial self-review"]
    p3 --> p4["Phase 4 — The disposition gate"]
    p4 --> p5["Phase 5 — Assign the degradation tier"]
    p5 --> p6["Phase 6 — Render the customer prompt"]
    p6 --> p7["Phase 7 — Render the delivery note"]
    p7 --> p8["Phase 8 — Assemble the bundle"]
    p8 --> p9["Phase 9 — Handoff"]
    p9 --> p10["Phase 10 — Next steps"]
    p10 --> p11["Phase 11 — Session maintenance, feedback & cost"]
```

`brd-package-reviewer` is dispatched on Opus (frontmatter-pinned; no override unless `--enforce-model`/`WORKFLOWS_ENFORCE_MODEL` enforces one) for the adversarial pass, and once more when a `fixed`
disposition changed the package the review was written against. `workflows-core:impl-maintenance` runs in the
terminal phase for session lessons-learned — replaced by `defect-reporter` under `--skip-feedback`/`WORKFLOWS_SKIP_FEEDBACK`. No other subagent is dispatched.

## What it needs

- **`<BRD-KEY>`** — mandatory, unless an `@<path>` address names the folder; absent with no such address, or malformed, stops the run with `BRD_PACKAGE_NEEDS_KEY`.
- **A slice, not a root and not an idea-route PRD folder.** The moment the folder resolves, its
  prefix is tested — `BRD-` is a root, `EPIC-` an Epic folder, `PRD-` a slice or an idea-route PRD folder — never the
  folder's asserted `kind:`. An `EPIC-` folder stops with `BRD_PACKAGE_EPIC_LEVEL` before any gate runs: an Epic holds none of what this command reads, so the stop names `/brd-package <SLICE-KEY>` on the slice above it where there is one — a `PRD-` folder carrying a `brd-link.md`, whatever its `parent:` says, the run stopping with `BRD_PACKAGE_BRD_LINK_NO_PARENT` on that slice instead where it names none — and no command where there is none. A `PRD-` folder carrying no `brd-link.md` was never carved from a BRD
  and stops with `BRD_PACKAGE_NOT_A_SLICE` before any gate runs: it has no register and no customer to package for, so the stop sends it on along the
  idea route — `/create-ard` or `/specify`. A resolved root stops with
  `BRD_PACKAGE_ROOT_LEVEL`, naming `/brd-split <BRD-KEY> "<how to cut it>"` to carve a slice and
  then `/brd-package <SLICE-KEY>` on it; where the root already carries package artifacts,
  the stop names those files and leaves them in place, unread.
- **An existing BRD folder.** No folder for `<BRD-KEY>` — searched at every level
  `resolve-address` bounds (three below `specifications/`) — stops with `BRD_PACKAGE_NOT_FOUND`, which names both ways a folder comes to exist
  rather than asserting one.
- **A specs checkout not behind for the BRD.** Before the torn-write test below and the register
  gate, the run checks the branch the specs checkout stands on. Where it is a plugin branch the default
  branch has moved past under the slice's parent `BRD-` folder — a document there, a sibling
  slice's included, added, changed or removed since that branch was cut, session files aside — the
  run stops, naming the paths and what to run: merge the default branch in, where this run builds
  on that branch — its own `brd/` branch, or an earlier phase's open branch it stacks on — or
  switch to the default branch, where it does not. Where the `brd/` branch this run's handoff would
  reuse is open and has changed something under that folder, it asks first whether to switch to
  that branch and continue there, or stop until its pull request is merged, or closed and the
  branch deleted.
- **No torn write in the folder.** An item stamped with a round whose `interview/round-<N>.md` does
  not exist or does not name it — what a [`/brd-interview`](brd-interview.md) run left when it
  stopped before writing that record — counts for nothing, and the bundle
  carries the register, the question set and the code-defect log whole, so a package built now
  would ship them. The run stops with `BRD_PACKAGE_TORN_WRITES`, naming each; any
  `/brd-interview` run that reaches its handoff removes them, save on a slice that kept no
  requirement of its own, which that command refuses and this stop says so. A round record that
  exists and cannot be read stops the run with `BRD_PACKAGE_ROUND_UNREADABLE` instead, since it
  decides nothing. This test runs after the branch check above, so it reads the checkout the run
  goes on to work on, and before the register gate below, so that gate's remedy — commit the
  register — never lands a torn write first.
- **`/brd-interview`'s register already merged to the specs repo's default branch.**
  `require-on-main` runs against `decisions.md` before any content is read; an unmerged pull
  request stops the run naming the branch/PR state. Where the gate reports the register is on no ref
  at all, the run **splits a state the gate cannot**, as [`/brd-reconcile`](brd-reconcile.md) does for
  a file that is on no branch at all: no `decisions.md` in the folder means no interview has written one
  (`BRD_PACKAGE_NEEDS_INTERVIEW`, run [`/brd-interview`](brd-interview.md)). That run writes it for
  a BRD never interviewed, and for one whose rounds left none —
  resuming a round still open, or on its no-new-round path where every round is closed; for a BRD
  whose every row is delegated it stops instead, since that BRD kept nothing to package. A
  register in the folder means the run that wrote it — the interview, ordinarily, or
  [`/create-prd`](create-prd.md) or [`/brd-reconcile`](brd-reconcile.md) where either created it —
  had its handoff declined (`BRD_PACKAGE_REGISTER_NOT_HANDED_OFF`, land the files that are already
  on disk: the stop prints the git commands that land the register and the round records and, where they are in the folder and not yet landed, the question set and the code-defect log — on a
  new `brd/` branch where none of them that the default branch lacks is committed; where they are committed, on a branch of your
  own or on your local default branch — any of them that branch does not hold committed onto it
  first — by pushing that branch, where `origin` does not already hold every commit of it, and, for
  one of your own, merging it, or, where the default branch is protected, a new `brd/` branch and a
  pull request). The second must
  **not** send the operator back to `/brd-interview`: a bare re-run of that command hands off only
  the files it writes itself — at most the register, re-stamped with its lineage, where it finds nothing new to ask, and where it opens a
  new round, that round's record and not the earlier ones already on disk. A register already on the
  default branch, whose copy in your checkout of the default branch a later round's declined handoff
  changed, stops the run with `BRD_PACKAGE_REGISTER_NOT_HANDED_OFF` too, naming beside it every
  other file that round left unlanded — its round record, and the question set and the code-defect
  log where the round changed or created them — with the commands that add and commit them together and push
  the default branch — after a pull where `origin` holds commits your default branch lacks, and saying so
  where the push would publish other unpushed commits of yours — or, where it is protected, a new
  `brd/` branch and a pull request, so the round
  lands in one stop rather than three or more; it prints the commands that set them aside or discard them
  too, for packaging without that round.
- **The question set and the code-defect log on the default branch too, each where it is in the
  folder.** The bundle ships both whole, and the register being merged says nothing about either: a
  handoff declined and landed in part, or a later interview run that lands the register without a
  question set an earlier run left, merges `decisions.md` alone. Each is gated with
  `require-on-main`, and one in the folder and on no ref stops the run with
  `BRD_PACKAGE_SHIPPED_NOT_HANDED_OFF`, whose commands land those files as
  `BRD_PACKAGE_REGISTER_NOT_HANDED_OFF`'s land the register, in the same two forms. A file absent from the folder is not gated: a slice whose
  rounds held no `[C]` has no question set, and one whose decisions turned on no code defect has no
  log.
- **Every round the register or the held questions name, on the default branch.** The rounds this
  BRD has are the distinct `round` values `decisions.md` records, together with the round of every
  held `[C]` question in **interview/customer-questions.md** — a round of held `[C]` questions puts
  no record in the register — and each one's **interview/round-`<N>`.md** is gated with
  `require-on-main`; any on no ref stop the run together with `BRD_PACKAGE_ROUNDS_NOT_ON_MAIN`,
  whose commands land those records as `BRD_PACKAGE_REGISTER_NOT_HANDED_OFF`'s land the register,
  in the same two forms —
  save a round whose record is on no branch the gate reads and not in the folder either, which only
  a re-decision names — ordinarily one an interrupted `/brd-interview` run left standing: there is
  nothing in the folder to land, so that one stops with `BRD_PACKAGE_ROUND_NOT_RECORDED`, naming
  `/brd-interview` as the run that writes the record, or, where you committed the record on a branch
  of your own, that branch to land. The
  set is derived from those two sources rather than from the **interview/** listing, which is what
  makes a partial merge visible — enumerating the directory finds the rounds that landed and never
  learns a third was owed.
- **No code-defect flag shipped unasked.** Where the folder holds **code-defect-log.md**, any
  [`/brd-reconcile`](brd-reconcile.md) record, of any date, of a slice under the parent or of a
  slice under another parent that this slice's `depends-on:` names — read as it
  is in the folder, not gated on the default branch — may flag one of its entries for a human: the
  reconciliation moved a decision the entry rests on and may not rewrite it. Each flag no interview
  round has answered is listed, and you are asked once: stop with `BRD_PACKAGE_FLAGGED_DEFECTS` and
  run [`/brd-interview`](brd-interview.md), which opens a round for the flags, or ship anyway, with
  the flags named in the final report and nowhere the customer sees. The answer is not remembered;
  the next run asks again while a flag stays unanswered. A reconciliation record that cannot be read
  stops with `BRD_PACKAGE_RECONCILIATION_UNREADABLE`. The round record whose answer clears a flag,
  unlike the reconciliation records, is gated on the default branch: a round that only answered flags
  is named by no register record and no held question, so this gate checks it itself, and one on no
  ref stops with `BRD_PACKAGE_ROUNDS_NOT_ON_MAIN`, whose commands land it as
  `BRD_PACKAGE_REGISTER_NOT_HANDED_OFF`'s land the register, in the same two forms.
- **An interview that happened at all.** A BRD whose **interview/** holds no round record stops
  with `BRD_PACKAGE_NOT_INTERVIEWED`, naming `/brd-interview`, whatever its register holds — an open
  `[AS#n]` that [`/create-prd`](create-prd.md) wrote included — rather than being reported as a
  finished state it never reached.
- **Every interview question settled, or held for the customer.** Any question still *deferred*,
  *needs grounding* or *untagged* stops with `BRD_PACKAGE_ROUND_UNSETTLED` — save a delivery-team
  `[V]` deferred only on questions held for the customer, which is admitted, never sent to the
  customer, and named in the run's final report as waiting on their answers. The stop names
  `/brd-interview <BRD-KEY> --round <N>` for each round holding such a question, since a bare
  `/brd-interview` works the lowest open round, which may hold only questions held for the customer
  and so move nothing — see
  [Gates](#gates) for why *held for the customer* is the one holding state this command admits,
  with a `[V]` whose deferral waits on such questions alone.
- **Something for the customer to decide.** No `[C]` question, no open `[AS#n]` and no `[VD#n]` at
  all stops with `BRD_PACKAGE_NOTHING_TO_REVIEW`: every question the rounds asked was settled from
  verified findings, so there is nothing in them to ask a customer. Whether that leaves the BRD
  decided is [`/brd-interview`](brd-interview.md)'s to say, and the stop does not guess — when that
  command opens a round is its own rule, which the stop cites rather than restates. Where
  `/brd-interview` would open a new round, or names the `--round 1` re-open for open requirement
  defects no round has asked, running it is the fix; a bare run says which, and hands off nothing
  where neither applies. [`/prd-ground <BRD-KEY> --rebaseline`](prd-ground.md) can also make a round askable, where the re-grounding moves a
  decision or raises a question; a status change alone opens no round. Where none of
  that applies, the BRD is decided — a **finished** state rather than a missing step. A package
  carrying `[VD#n]` positions and no `[C]` question is legitimate and is packaged.
- **`$SPECS_PATH`** (required) — if unset, the run stops naming `SPECS_PATH`.
- **No repository, and no `$REPOS_PATH`.** Every commit this package cites was pinned and proven
  clean by `/prd-ground`; the repo→SHA table is read from that run's `baselines.md`, and the three
  pin-verification commands are handed to the customer's reviewer to run rather than re-run here.
- **`python3`** — for one bundled script, standard library only: `scripts/bundle-scan.py`, which runs
  the plugin-free scan in Phases 6, 7 and 8 and the citation-resolution and set-resolution checks in Phase 8, and makes and names the bundle's copies in Phase 8 and lists its files for the handoff. Without it none of the three checks runs, and the run stops
  rather than read no output as a clean scan.

## What it produces

Under the resolved BRD folder — `$SPECS_PATH/specifications/BRD-<BRD-KEY>-<slug>/` for a root
BRD, and the `PRD-<SLICE-KEY>-<slug>/` slice folder inside it for a slice, all stamped with one date taken once:

| Artifact | What it is | In the bundle? |
|---|---|---|
| `self-review-<date>.md` | The adversarial pass: every `[SR#n]` with its class, target, attack and disposition, plus the per-pass account | **no** — see below |
| `customer-review-prompt-<date>.md` | The self-contained prompt the customer pastes, in the fixed eleven-part order, with the review schema inlined | yes |
| `bundle-<date>/` | Plain markdown and images, de-Obsidianised save the customer's own files, which go in byte for byte, plus a manifest and each prerequisite's own files | it *is* the bundle |
| `customer-delivery-note-<date>.md` | The covering letter, under a 200-word ceiling | **no** — it is the email, not a package document |

`brd-link.md` also gains any prerequisite this run declared, merged additively.

**The self-review is not in the bundle, and the reason is the disposition gate.** A `[SR#n]`
disposed `rejected-with-reason` has its reason recorded there, and the prompt never carries it; the
prompt carries the `[SR#n]` content it puts to the customer **filtered** — `accepted-risk` findings
under *where to attack us hardest*, quoted as the reviewer wrote them, which it writes for a customer
to read without this plugin, and `escalated-to-customer` findings under *the decisions the customer
must make*. Shipping the file would defeat that filter and hand the customer an internal
disagreement to referee. The self-review is still committed with the folder, so anyone the specs
repository is shared with can read it — on the repository route, the customer too. What the bundle
*does* hold is an allow-list, not a deny-list: the prompt; the
customer's own source document, every markdown file captured with it, its defect log and — where one
exists — the transcription of each image (the parent's on a slice); the inventory; the coverage
ledger; the three grounding files; the decision register; the code-defect log where the folder holds
one; the `[C]` question set; each prerequisite's own files; the images those reference and every image
the transcription covers — one the latest intake did not capture only where a requirement still
anchors on it; and the manifest, which maps each captured file's path — the form a transcription,
an anchor or a question names it by — to its bundled filename. The customer's own files go in byte
for byte, unrendered. A document reaches the bundle only where a part of the prompt sends the
reviewer to it — everything else in the folder is a working record and stays.

Behind a consent choice, these are committed, pushed, and a pull request opened against the specs
repo's default branch under the shared `brd/<BRD-KEY>-<slug>` branch prefix. The committed bundle
serves both delivery routes, and the run settles which one at the delivery note — which is why the
consent is asked there rather than at the handoff phase that acts on it: the note is one of the
files the handoff commits, so its route cannot wait on the handoff's outcome. Where the specs repo
passes the gate `handoff-to-main` opens with (an existing git repository whose `.git` is writable, on no detached HEAD and no branch whose name it will not write into a command, and a `$SPECS_PATH` the run has not found misplaced), has an `origin` remote to push to — one the handoff's probe could reach, where the run's start could not fetch from it — and
the operator consents, the run asks, recommending that
the customer pull the bundle; where any of the three fails — declining the handoff among them, which
declines only the handoff and ends nothing else — nothing this run does puts the bundle where a
customer can pull it, so it takes the archive route without asking and says so. The note names no
branch, because the branch is settled by the handoff and the bundle reaches the default branch only
when the handoff's pull request merges: on the repository route the run prints, beside the note and
before it offers to send it, the branch and pull request the handoff pushed and says the note is
true once that pull request merges — or, where nothing was pushed, what must happen first, and
where the handoff declared a path and staged nothing for it, that the note is not true for that file
on any outcome; the *Send it* next step waits on the same condition, and names it under its own label in the prompt. The archive command is printed
only on the archive route. **The prompt itself
names no route** — it is handed on to a reader the run cannot see, and a path is correct exactly
once, so only the delivery note names where the bundle is.

## The prompt's eleven parts

Assembled from the package, never hand-written, in a fixed order that is not re-ordered or merged.

| # | Part | Filled from |
|---|---|---|
| 1 | Setup | the tier, the assumed capability set, the route-neutral locating instruction, the OS note, and the one-new-file rule |
| 2 | What each package in the bundle is for | this BRD, plus each prerequisite package, marked *not for re-review*, and any prerequisite of one that this bundle does not hold, named as context not included |
| 3 | Documents to review | the manifest, by its bundled filename, then every other document the bundle admits, by the bundled filename it carries — the names the manifest lists |
| 4 | Code baselines and the verification procedure | `baselines.md`, with the three pin commands written out |
| 5 | The single most important claim to verify first | the finding the most decisions rest on, else the most-relied-on open assumption, else the finding the most held `[C]` questions bear on — or a statement that none rests on one |
| 6 | Review scope | the ledger's dispositions — the rows this slice answers for, each orphan row (a claim the parent withdrew) as another BRD's, `<PARENT-KEY> [BR#n]`, not for review — plus every `in-scope` `[CDF#n]` |
| 7 | The decisions the customer must make | the rules for putting the questions; the `[C]` question set — strategic questions first, then proposals as a table, then the rest; every open `[AS#n]`; every escalated `[SR#n]` |
| 8 | What could still move | prerequisites not yet customer-reviewed, every live `conditional_on` position and open `conditional_on` assumption, every position applied from another BRD's decision, every `conditional` `[CDF#n]` |
| 9 | Where to attack us hardest | every open `[AS#n]`, and every `accepted-risk` `[SR#n]` |
| 10 | The required output file, its exact name, and the inlined schema | the one-new-file rule, the `Package reviewed` line section 1 repeats, and the rendered schema |
| 11 | What this session cannot settle | the ledger, the prerequisites, the review's own limits, and every `out-of-scope` `[CDF#n]` |

**Parts 8 and 9 are the two that are easy to lose and expensive to omit.** A package that names its
own weak points gets a review worth having; one that does not gets a rubber stamp. And a customer
being asked to accept positions and assumptions built on a prerequisite nobody has reviewed yet is
entitled to know which those are, by identifier. Part 8's positions include the customer's own live
decisions (`[CD#n]`) that rest on such a prerequisite: they are listed beside the delivery team's
`[VD#n]` so the customer knows they could move, and the review is asked for no row or mark on them.

**Every open `[AS#n]` appears in both part 7 and part 9, deliberately.** Part 7 asks the customer to
decide it — an assumption corrected while it is still an assumption is the cheapest correction in the
whole loop. Part 9 invites them to attack it. Removing either copy as redundant always loses the
attack.

**Part 7 opens with the rules for putting the questions, and puts the strategic questions first.**
The customer's agent has nothing installed, so the rules your own sittings follow reach it as plain
text: part 7 opens with the customer block of the `question-budget` reference (shipped in
`workflows-core`), copied word for word — sittings of at most 25 questions, strategic questions
first, each answer to a question applied forward to the questions it decides and recorded in the
review's decision log as applied from the question whose answer it follows — never an answer to an
assumption or a finding, whose bearing is asked about — the applied answers shown at the end of
each sitting, and proposed answers to the questions that are not strategic, and confirmed
requirement readings, put as tables. Then come the
held `[C]` questions, each headed `Question <round>/<position>`, the address the review's decision
log cites, under three sub-headings: the strategic questions, each with why it is asked, the
questions its answer settles and the answer your team proposes; then the questions carrying a
proposed answer, as one table to confirm or correct; then the rest. A question's proposal is read
from its round's record, so one your answer made for a question an earlier package already carried
— whose entry is never edited — reaches the customer in the next package. A proposal is shown only
while the decision it follows reads decided and the interview has not withdrawn it: one whose
decision was reopened, superseded or withdrawn since, or cannot be read, is left out, and one the
interview marked `Proposal withdrawn` — because one of your answers re-decided its decision and
proposed nothing again — is not shown either. Nor is one following a sibling's or a prerequisite's
decision that was ever reopened: that slice's own interview may have re-decided it in place, which
writes nothing into this slice, so the package leaves the proposal out whenever that decision
carries a `Reopened` paragraph, even where your team proposed it again since. The question is then put without it, or, on a
strategic question, with the answer its plan recommended; the final report names each, and where
the bundled question set still shows the proposal, the prompt says it is withdrawn, and that the
prompt governs wherever the two differ.

**Part 8 also names every position applied from another BRD's decision** — a sibling slice's or a
prerequisite's — because it moves if that decision moves. The customer is told so and asked for no
mark on it.

## Gates

- **Phase 0 — the root refusal, tested the moment the folder resolves.** A resolved `BRD-` root
  stops with `BRD_PACKAGE_ROOT_LEVEL` before any other gate runs: packaging happens at the slice and
  nowhere else. A resolved `EPIC-` folder stops with `BRD_PACKAGE_EPIC_LEVEL` at the same moment. An idea-route PRD folder stops next, with `BRD_PACKAGE_NOT_A_SLICE`, before any
  other gate runs.
- **Phase 0 — the register merged, the rounds settled, something to review.** All three run before
  anything else is read. The rounds gate admits exactly one holding state, *held for the customer*,
  and refuses the other three — save a `[V]` deferred only on questions held for the customer,
  whose round record names them on a `- **Blocked-on:**` line under its deferral. That reading is
  forced: a round holding a `[C]` stays open **until the
  answer comes back through the package**, or the question stops applying, and the package is what this command builds, so requiring
  every round to be closed would deadlock the route — and a `[V]` waiting only on those answers
  would deadlock it the same way, so it is admitted too, goes to the customer in no form, and is
  named in the final report; [`/brd-interview`](brd-interview.md) puts it again once the answers are
  recorded. Two other ways out of a held `[C]` open no way around that. The interview's re-tag of it to `[V]`, where one of
  your answers shows it was yours to decide all along, before any package carries it, corrects a
  mis-tag and never closes a genuine customer question; and [`/brd-reconcile --contract`](brd-reconcile.md#an-answer-already-given-in-a-contract-document) closes only a question the customer has already answered in a contract document, so a question no such document answers still waits on the package. A `[V]`
  deferred on a question since re-tagged waits on you for that one, not the customer: it is admitted
  only while every question its line names is still held for the customer. The other three holding states each name work that is still the delivery team's.
- **Phase 0 — a dated bundle is never rewritten.** A `bundle-<date>/` that already exists stops the
  run with `BRD_PACKAGE_BUNDLE_EXISTS`. Rewriting it destroys the only evidence of what the reviewer
  of that date was looking at, and the command cannot tell whether the existing directory was already
  sent — the operator can. A same-dated self-review, prompt or delivery note beside no bundle of that
  date is left by a run that stopped before its bundle was moved into place where the self-review is on no ref and no
  directory in the folder holds a prompt whose `Package reviewed:` line names this key and date — a
  committed self-review means the bundle was built and moved, such a prompt that it was built and
  renamed in place, and either stops the run with `BRD_PACKAGE_BUNDLE_EXISTS`. Phase 8 builds the
  bundle in a temporary directory outside the specs repository and moves it to `bundle-<date>/` only
  once its last check passes, so a build that stops leaves no directory for this gate to refuse. The next run that day overwrites a stopped
  run's files whole, never reads its self-review as a prior review, and says the disposition walk
  starts again.
- **Phase 0 — the customer block.** Part 7 opens with the `question-budget` reference's customer
  block, read in Phase 0 from between its two markers and from nowhere else in that reference, and
  the run stops there, before the self-review, with `BRD_PACKAGE_CUSTOMER_BLOCK_MISSING` where the
  reference no longer carries both — most likely a `workflows-core` older than this plugin needs:
  update it, restart, and re-run. Rules written from memory would put the customer's questions by
  rules nothing verified. The prompt's plugin-free scan reads the copied block as it reads the rest.
- **Phase 0 and Phase 6 — a proposal whose decision no longer stands.** Phase 0 reads the decision
  each proposal follows — in this slice's register, or in a sibling's or prerequisite's, resolved
  by its key there, so a key naming more than one folder, or a folder named outside the allowed
  characters, stops the run before the self-review, while one naming no folder only leaves that
  decision unread — and Phase 6 shows a proposal only where that decision reads decided and no
  withdrawal line follows it, and, for a sibling's or prerequisite's decision, only where it
  carries no `Reopened` paragraph. One left out is not a stop: the question is put without it, and
  the final report names it with the status its decision reads, the `Reopened` paragraph, why that
  decision could not be read, or its withdrawal.
- **Phase 4 — the disposition gate.** No bundle is built while any `[SR#n]` is undisposed. The gate
  is keyed on **every finding carrying a non-`undisposed` value**, and on nothing else: the reviewer
  agent returns no severity and no PASS/BLOCK verdict by design, so the disposition is the only gate
  there is. The four values are `fixed`, `accepted-risk`, `escalated-to-customer` and
  `rejected-with-reason`, and each question's options draw only on those four values — the question asked where `fixed` cannot apply offers
  *Agreed* (`accepted-risk` with a `fixed-by:` marker, below) in place of `fixed`, and either drops
  *Escalated* where the customer's authority does not settle the finding. The harness always
  supplies a free-text option, so the picker cannot decline one — what protects the closed vocabulary
  is what the run *does* with the answer: a free-text reply is normalised into a value this finding
  was offered, or the finding is re-asked. It is never written through, because a fifth disposition
  is one nothing downstream can read, or a value this finding was not offered is one it cannot take.
- **Phase 4 — what `fixed` may name.** Only what this command itself writes: the prompt, the
  delivery note, the self-review, the bundle's rendered copies and an `[SR#n]`'s own record. Never a
  register record, a held `[C]` entry, a ledger disposition or a verified finding — those belong to
  other commands. The gate checks this before it asks: where a finding names anything else, the gate
  asks without it, and offers *Agreed — repaired outside this package* first instead. That option
  records `accepted-risk` with a `fixed-by:` marker — naming the command that fixes it, or, where no
  command writes that artifact at all, the person who must write it by hand. *Escalated to the
  customer* is checked the same way and left out, with a line saying why, where the code or a
  delivery-side trade-off settles the finding rather than the customer. The marker is written either way: part 9
  renders the customer's *we agree, this is ours to repair* sentence from its presence, so a finding
  left unmarked reads on the page as a risk the team weighed and accepted. Two of the five exist when the gate
  runs; the other three are written by later phases, so a correction against one of those is
  recorded against the finding at the gate and carried out when that phase writes the artifact.
- **Phase 4 — a `fixed` correction re-opens the review, exactly once, whatever artifact it named.**
  A correction can change what the customer is shown — the prompt, the delivery note and the bundle's rendered copies — and one made under one finding can break a
  position another left standing — so the reviewer runs again, with this run's self-review, the
  corrections recorded in it, in `prior_reviews`. Once, not until clean: an unbounded loop trades
  the customer's review for the delivery team's.
- **Phase 4 — a finding escalated again says which earlier one it is.** Every package numbers its
  findings from `[SR#1]` again, so on a re-package a finding taking `escalated-to-customer` that
  matches one an earlier package escalated — the same class, and a target that is the same single
  record id, compared as whole values and never read out of prose — is shown to the operator beside
  the earlier finding's words, and only where they
  confirm the two are one finding does it get a
  `- **Re-escalates:** self-review-<date>.md [SR#k]` line in this run's self-review, naming the most
  recent earlier match. [`/brd-reconcile`](brd-reconcile.md) follows that line, so the customer's new
  answer is judged against the answer they gave before. No match on those fields, two in one file, or an
  operator who does not confirm writes no line, and the answer is frozen fresh.
- **Phase 5 — the tier is assigned from what was shippable.** Full, Partial or Documents only, never
  promoted, never chosen by the reviewer, and never quietly Full because the repositories were
  *probably* at the right commit. A tier is not a quality grade: a documents-only review that states
  its tier can be weighed correctly, and a full-tier review that states nothing cannot be weighed at
  all. Its free-text answer is normalised the same way the `[SR#n]` picker's is, for the same reason:
  a fourth tier is one neither the prompt nor a returned review's section 1 could state, so a reply
  landing on none of the three re-asks rather than inventing one.
- **Phase 6 — the render boundary.** The schema is rendered from section 2 onward, and the run stops
  with `BRD_PACKAGE_SCHEMA_BOUNDARY` if that file no longer declares where its boundary falls. The
  rendered headings are renumbered under the part they are rendered into (`10.1`–`10.5`), so the
  copy neither visibly begins at 2 nor restarts at 1; that is safe because the schema refers to its own sections by name and never by number, which
  the render verifies by requiring the extracted body to contain no section sign at all. It verifies, too,
  that the body holds no identifier with a number in it, and stops with
  `BRD_PACKAGE_SCHEMA_EXAMPLE_ID` on one: the schema writes every example as a placeholder,
  `[BR#n]`, because the prompt is a bundle document and the citation-resolution check would resolve
  an example number against this package's own records — to a requirement or finding nobody meant,
  or to nothing.
- **Phase 8 — the copies, made by the script.** Every file the bundle carries byte for byte — the
  customer's captured files, the frames its documents reference and each prerequisite's own files —
  is listed, named and copied by `scripts/bundle-scan.py place`, and Phase 6 reads the same names
  from it before writing the prompt, so no file's name is ever typed into a shell command: a name
  holding a space, `$(`, a backtick, a quote or a leading `-` is copied, staged and committed as it
  stands. Every copy and every name is decided before anything is copied, so the names the prompt
  carries are the ones the bundle gets. Among the captured files, a name that is not a printable
  value — one holding a control character such as a line feed — a symbolic link, an entry that is
  neither a file nor a folder (a FIFO, a socket), a file that cannot be read and a folder that cannot
  be listed or entered stop the run with `BRD_PACKAGE_NAME_REFUSED`, naming each by its position in
  its folder, since the manifest could not name it — or naming the folder, where `brd/source-external/`
  is itself a symbolic link or a folder cannot be entered — and saying how to remove it by hand,
  with git commands that match each folder as the literal path it is: nothing
  under the capture is ever removed by a command, `/brd-intake`'s re-runs included. Names that differ
  only in case or Unicode normalisation are told apart as two, as a filesystem that folds them would
  open them as one.
- **Phases 6, 7 and 8 — the plugin-free scan.** Run over the finished prompt, the finished note and
  every bundle document, by `scripts/bundle-scan.py tokens`, so every run finds the same tokens: it
  reports each hit with its file, line and the span its position places it in — a captured file, an
  inventory or ledger `text` cell, an inventory row's anchor, a captured path and the heading path
  after it, a captured file's bundled name — and whether it sits in a prerequisite's file, and the run
  rules on the spans position cannot place, such as a transcription's quoted text. A hit stops the run with `BRD_PACKAGE_PROMPT_LEAK`, naming the token, where
  it landed — a part of the prompt, the note, or a bundle document and its line — and the artifact it
  came from. The scan stops on a model id too, which needs no plugin to read but, where it records
  what your tooling ran on, tells your customer which tooling produced the package: a grounding file
  an earlier `/prd-ground` run wrote can carry its tier line, and the stop's repair for such a model
  id is to remove that line or clause from the file it names by hand, commit the edit to the specs
  repository's default branch, and re-run. A model your customer's own requirement, code,
  configuration or documents name is theirs, and the stop never asks you to remove it: the scan cannot
  tell it from yours by the token, so where a grounding finding quotes it — in its claim, or beside
  the requirement or the path it comes from — it is put to you to rule on with the customer's other
  content below, and anywhere else the stop asks you to quote it beside that record, or to name the
  model by it. Two exceptions. A
  model id inside a prerequisite's package copied in is not a stop: that package is never
  rewritten, so its text reaches your customer as written whether or not it already has, and the
  run names each such hit in its final report — the bundled filename and line, *… which is never
  rewritten — left as packaged* — and packages on, never asking you to rule on it, even where it sits
  in the customer's own content or naming; every
  other class stops there as anywhere. And a hit inside the customer's own verbatim
  content (their captured files, and the parts of the transcription, the inventory, the coverage
  ledger and the register that quote them) or a locator naming their own files, headings and links,
  in the positions where the bundle-packaging rules recognise one — and a model id in their naming a
  grounding finding quotes, and, wherever it sits, a route that bears one of this family's one-word
  command names, such as a `/ready` route their code serves, or a `references/` path the scanner
  cannot tell from this family's own: one after a folder of yours, such as
  `src/main/resources/references/Billing.java`; one heading a file that is neither markdown nor,
  exactly, one of this family's reference files, such as `references/api.json`; or, in a finding's
  evidence path, one naming none of this family's reference files or directories exactly, such as
  `references/api-spec.md` — does not stop the run by itself;
  those rules define these sets once. In that content a section-sign reference or a decision id is the customer's own and the only fix would falsify it, so the
  hit is reported, grouped by file and token with a count, and put to the operator on one question per pass —
  ship it as the customer's own (recommended), or hold the package, which stops with
  `BRD_PACKAGE_CUSTOMER_CONTENT_HELD` and hands nothing off — a model id the report shows there that
  records what your own tooling ran on is yours, and so is such a name or path that a sentence of the
  package wrote: hold the package over it, and remove it by hand from the file it came from before the
  re-run. A command of this family's written as one — namespaced, hyphenated like `/brd-split`, or a
  one-word one a sentence of the package uses as a command, *run /specify next* — a `references/`
  path naming one of this family's reference files or directories exactly with nothing before it, or
  after one of this family's plugin folders or a version folder under one, as an installed copy lays
  them out; a bare `references/<name>.md`, an extension-less
  `references/<name>` or `references/` alone outside a finding's evidence path; and a path into one of this family's plugins still stop the run;
  any other leading-slash name, such as a `/health` route, is no hit at all; a hit an earlier ruling in the run
  covered is not asked about again, and the report opens its list of them with a
  `Customer content:` line — or, where the bundle-packaging rules say so, it is no hit at all. The identifiers
  the package's own registers, logs and grounding files mint are **not** in the scan's classes and
  are meant to travel — the classes are enumerated once, in a table in the bundle-packaging rules,
  rather than restated here. They are how the returned review cites the package without minting
  identifiers of its own; whether each one actually lands is what the citation-resolution check
  below verifies.
- **Phase 7 — the delivery note's 200-word ceiling.** A ceiling, not a target. Over it, the note is
  shortened and re-rendered; the two facts that are never trimmed are which file is the prompt and
  which file comes back.
- **Phase 7 — the review comes back the way the bundle went out.** On the repository route the note
  asks the customer to commit their review beside the bundle, under the exact name the prompt gives
  it, on a branch of their own with a pull request — changing nothing else, since a change they want
  made to the package goes in the review's section 12 — or to send it back where they cannot push.
  Once you merge that pull request, [`/brd-reconcile`](brd-reconcile.md) finds the review without a
  path; on the archive route you pass the path of the file that came back. The prompt itself names
  no route, since it is handed on to whoever does the review, so the note is where this is said.
- **Phase 8 — the citation-resolution check**, by `scripts/bundle-scan.py citations`, so every run checks the same way: it reads each package's identifier files by their own layouts and reports every hit by kind, a hit in your customer's own words put to your ruling as the plugin-free scan's are. Run over every document in the assembled bundle,
  after the plugin-free scan, because both of its inputs — the identifier corpus and the set of
  bundle filenames — are facts about the bundle only once it is assembled. Three relations: every
  identifier reference resolves inside its own partition's corpus for its class, unless it carries
  another BRD's key at the point of use — one naming its own partition, such as a slice's
  `resolved-by` in that slice's own bundle, is resolved there like an unqualified id; a class-4
  `[DG#n]`'s `cites` resolves within the same partition and names the same requirement as the citing
  finding's own claim; and a bare `<name>.md` token names a document that is actually in the bundle
  — scoped to the tokens that claim to be bundle references, meaning the token carries the
  `<BRD-KEY>-` prefix every bundle document's filename carries or exactly matches the working
  filename of a document the allow-list admits or excludes by name. That scoping is the relation:
  unscoped, it would refuse a bundle over a correct `docs/api.md:12` sitting in a grounding
  finding's `evidence` list. It never tests a repository locator in that list, nor, outside it, a
  `<name>.md:<line>` whose name carries no key — a grounding note's `CLAUDE.md:79`, or a working
  filename with a line number — while one whose name carries a key is a bundle filename and is
  tested like any other; nor the manifest's
  quotation of a customer's target as written, which sits beside the bundled filename it maps to,
  nor a captured file's own link to another captured file. Besides a prerequisite's copied package,
  below, its exemptions are the ones the bundle-packaging rules list: `[SR#n]` is exempt entirely, because the self-review file it would resolve against is
  excluded from the bundle by rule and the prompt carries its content filtered;
  and a hit inside the customer's own verbatim content or a locator naming their files and headings
  — a `[BR#n]` or a filename visible in their screenshot among them, or one they wrote into an
  answer or a reason the register quotes — is reported and put to the operator rather than stopping
  the run by itself, for the same reason the plugin-free scan treats it that way, and only the
  operator's *hold* stops it. A reference that resolves to nothing stops with
  `BRD_PACKAGE_DEAD_CITATION`. A requirement this slice does not claim, cited bare in a question, a held
  entry or a register record, is such a reference — the package carries
  this slice's inventory alone, and the interview, the PRD's
  assumptions, the reconciliation and this command's prompt write such a row `<PARENT-KEY> [BR#n]` —
  so where the stop names one, qualify that id by hand in that form, with this slice's `parent:` as
  the key, and change nothing else in the sentence. One that resolves to the wrong requirement stops
  with `BRD_PACKAGE_CITATION_MISMATCH`; a corpus file holding record-shaped content that yields no
  ids stops with `BRD_PACKAGE_CORPUS_UNREADABLE` alone, each reference into it counted as unchecked
  rather than dead — a corpus holding no record-shaped content at all is legitimately empty and
  passes. A prerequisite's package copied in is the exception, once the check has held the copy
  whole against the bundle it came from, a file there missing from the copy or changed stopping the
  run as a copy defect, which re-running repairs: that package is never rewritten and so reaches
  your customer as written either way, so a reference inside one of its documents that resolves to
  nothing or to the wrong requirement, and a corpus file of its holding record-shaped content that
  yields no ids, are each named in the final report as left as packaged, and the run goes on. A
  reference there that resolves to nothing inside your customer's own words goes to your ruling like
  any other. A copied document that
  names a file of a package this bundle does not carry, or that prerequisite's own prompt or
  manifest, is named in the manifest under a `## Not included` heading of its own; the manifest has
  then changed after the plugin-free scan and this check read it, so both run again over it.
- **Phase 8 — the set-resolution check**, by `scripts/bundle-scan.py sets`, so every run checks the same way. Run last, and the three passes hunt different failures: a
  token the reviewer cannot resolve or, a model id, has no use for, a token they resolve to the wrong thing, and a **set restated
  wrongly** — every identifier resolving, every filename real, and the set they compose not being
  the one its source holds. Three relations, all comparing membership rather than counts, because
  two sets of the same size with different members read as correct: a part that enumerates
  identified records names exactly what its filter selects; the manifest and the bundle name the
  same review documents; and the delivery note's repositories and pins are the bundle's baselines'.
  **Each is narrower than its obvious form, and every narrowing was measured against assembled
  packages or says why it was reasoned instead** — the review-scope part renders prose rather than identifiers, save its `in-scope`
  defect entries, which it names by id and the check tests, and the requirements it names as another
  BRD's, which the check leaves to review; a part writes `[AS#1]`–`[AS#4]` as a
  range rather than naming each; a manifest writes filenames with or without the extension and names
  images only sometimes; and a delivery note abbreviates its commits, against a baselines document
  that records one entry per repository *per run* and so may hold the same commit twice; and a commit
  the note names is a run of 7 to 40 hexadecimal characters standing as a word of its own, never a
  date that prefixes no baseline commit or one inside a filename such as `bundle-<date>/`, since a date
  is hexadecimal too — nor a word of hex letters alone, such as `defaced`, a narrowing reasoned from
  the date's case rather than measured. The obvious
  form of each relation fires on a correct bundle. The script finds each restatement by a form the
  command renders, never by reading prose: the prompt's six lists under fixed sub-headings, each
  record an item opening with its id, with an id inside an item's text read as a mention rather than
  a member; the manifest's `## Documents` tables; and one clause per repository in the note, which
  lets it pair each repository with its own commit and so catch a swapped pair. A prompt or manifest
  missing one of those forms stops the run. A mismatch stops with `BRD_PACKAGE_SET_MISMATCH`; an
  empty source side with `BRD_PACKAGE_SET_UNREADABLE`; and a note's commit abbreviated so far that
  it prefixes two different baseline commits with `BRD_PACKAGE_SET_AMBIGUOUS`.

A run that stops — at any gate or check above, on a refusal under *What it needs*, or on an answer that ends the run, such as an aborted disposition walk — still writes the session-cost entry and ends with the terminal commit of the specs repository and its `Specs repo:` line, with no session maintenance, feedback or resume pointer. What it wrote before the stop, the self-review and the dispositions among it, stays in the folder uncommitted: only the handoff commits the package. Cancelling the handoff at the delivery note is not a stop: the run goes on and the note takes the archive route. Where `SPECS_PATH` is unset or misplaced, the cost entry stays in the run's printed output and nothing is committed.

## What it does not do

- **No documentation grounding, and no `--no-docs` flag.** [`/brd-intake`](brd-intake.md) and `/prd-ground` already
  ground this BRD against the shipped product documentation when `$DOCS_PATH` resolves. This command
  establishes no claim of its own at all — it renders what other commands recorded — so a
  documentation page could only introduce an ungrounded sentence into a bundle whose whole value is
  that every sentence in it is traceable. There is nothing to switch off, so no flag exists to switch
  it.
- **It sends nothing anywhere.** The bundle is written and, behind consent, committed; the delivery
  note is printed for pasting. Delivery is the operator's.
- **It writes no `[CD#n]`, and it ingests no returned review.**
  [`/brd-reconcile`](brd-reconcile.md) is what turns a returned answer into a confirmed customer
  decision, so the round holding each `[C]` this package carries stays open until that run records
  it, or finds its question has stopped applying — or records, with `--contract`, an answer the customer already gave in a contract document; once a package has carried a question, no later
  interview answer re-tags it.
- **It changes no ledger disposition.** The final report's ledger line reports where allocation
  stands; allocation itself is `/brd-split`'s walk. Two other runs may move a row afterwards, and
  neither is this one: [`/brd-reconcile`](brd-reconcile.md) freezes a customer decision that settles
  it differently, or puts back a row a withdrawal it recorded rejected, once no answer that
  withdrawal rested on still stands, and a [`/brd-split`](brd-split.md) **re-cut** on the parent re-points a row this
  BRD's own walk sent to `deferred-to: <itself>` onto a sibling that will build it — writing
  `covered-by` on this BRD's row for it. Being interviewed disqualifies a re-cut's *receiver* and
  never its *donor*, so a BRD that has reached this command is an ordinary donor.

## Example

Package a slice of a synthetic customer BRD once its interview round has settled, declaring one prerequisite:

```
/product-workflows:brd-package ACME-001-02 --depends-on ACME-001-01
```

The run gates on `decisions.md` being merged and on every question carrying a terminal disposition or
being held for the customer, dispatches the adversarial reviewer, walks each `[SR#n]` to a
disposition, asks which tier the customer can be given, renders the prompt, asks whether to branch,
commit, push and open a pull request — and, on a yes where the specs repo can take the commit and
has a remote to push to, how the customer gets the bundle — renders the note, assembles
`bundle-<date>/` with the prerequisite's own documents copied in — never its prompt, its manifest or a package it carried in itself — and marked *not for re-review* in the manifest and the prompt, and hands
it off as answered. The next-step phase prints the delivery note in full and, directly after it and
before its offer, the delivery route and why — the archive command with an absolute path on the
archive route, or a line saying none was produced because the customer pulls the committed bundle,
with the branch and pull request the note waits on — and the report names both rather than
repeating them, then prints the repo→SHA table and the ledger line.

## What it offers next

Phase 10 first prints the delivery note in full and, right after it, the delivery route. Then it asks, with no option recommended — whether to send is your judgement — and runs nothing itself:

- **Send it** → send the delivery note. On the archive route, now, with the archive attached. On the repository route, once the condition the delivery-route item printed holds, since the customer pulls the default branch: where the handoff pushed a branch, once its pull request merges — or now, with the branch named beside the note, for a customer who will check that branch out; where it pushed nothing, only after what the item says must happen first. Either way the note stays untrue for any path the handoff declared and staged nothing for, which no merge puts in the bundle.
- **Reconcile the review once it comes back** → [`/brd-reconcile <BRD-KEY>`](brd-reconcile.md), after this run's work is on the default branch; the offer says what has to happen first, worded for how the handoff ended. On the archive route you give it `@<review-file>`; on the repository route it finds the review committed beside the bundle once you merge the customer's pull request, or takes `@<review-file>` where they sent a file back instead.
- **Package another BRD or slice**, or **Stop here**.

[`/create-prd`](create-prd.md), [`/create-ard`](create-ard.md) and [`/specify`](specify.md) are not offered: the customer questions this package carries are still open, and the slice advances from `/brd-reconcile`'s own offer once the answers are frozen.

## See also

- [The BRD-to-PRD route](../brd-workflow.md) — the route's own diagram and parameter table, and where this command sits on it.
- [Workflow overview](../workflow.md) — the whole plugin on one diagram, the BRD route beside the idea route.
- [Roles and phases](../roles-and-phases.md) — what the `pm` role owns and hands off.
- [Model routing](../reference/model-routing.md) — the classification rules this command applies.
- [References](../reference/references.md) — the plugin's own formats this command applies: bundle packaging (the authority for plugin-free construction, the de-Obsidianising pass, the three degradation tiers, the delivery note's ceiling, the citation-resolution and set-resolution checks, and where the bundle lands), the customer review schema (the twelve sections the returned review carries, and the file whose body this command inlines from section 2 onward), the decision register format (the `[VD#n]` / `[CD#n]` / `[AS#n]` record, `conditional_on`, and the rule that every open assumption reaches the customer), interview tagging (the `[C]` tag, and the rule that a customer question reaches the customer only through this package) and the coverage ledger format (the dispositions the review-scope part reads, and the ledger line the final report ends with).
- The `grounding-format` reference (shipped in `workflows-core`, listed on its References page) — the finding record and the pin-verification commands the prompt hands the customer to re-run.
- [Agents](../reference/agents.md) — `brd-package-reviewer`'s and `impl-maintenance`'s full
  contracts.
- [Session cost](../reference/session-cost.md), [Session feedback](../reference/session-feedback.md),
  and [Resume and checkpoints](../reference/resume-and-checkpoints.md) — the terminal bookkeeping
  every run emits.
