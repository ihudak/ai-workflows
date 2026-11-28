# DOC-D-G1 sub-project 3: `/docs-capture`

Date: 2026-11-28. Status: **revision 1, draft — for review**. This is the design-questions step P-D1 gives sub-project 3 (P:34). Nothing in it is built until the maintainer approves it.

The parent is `docs/superpowers/specs/2026-11-17-doc-d-g1-docs-iteration-design.md` (revision 3, approved 2026-11-17), and it is the authority. It gives `/docs-capture` its contract (P-D12) and the status `captured` its two edges (P-D6), and leaves this sub-project its *What is left to the builder* line (P:194): the gate for a captured walkthrough, staging for `object-store` and `cdn` with no PRD folder, the image-fitness question, and screenshot metadata. Sub-project 2's design, `docs/superpowers/specs/2026-11-17-doc-d-g1-sp2-docs-verify-design.md` (revision 3, approved), is the model for this one's form, and what it shipped binds this one. A departure from an approved decision is named, and goes to the maintainer as a question.

Base: `main` at `a7a093a8c` (`docs-workflows` 1.47.0, `workflows-core` 1.101.6; sub-project 2 complete through its batch 4, PR #228). `file:line` citations are at that commit. Anything not grounded in a citation is marked *assumption*. The four questions at the end are the maintainer's; each `S3-D<n>` is the author's.

**Abbreviations**, under `plugins/docs-workflows/` unless named:

| | Path or meaning |
|---|---|
| **P**, **P-D1** to **P-D17** | the parent design, and its decisions |
| **S2**, **S2-D1** to **S2-D15** | sub-project 2's design, and its decisions |
| **FAM** | the family design, `git show c5ca8a09^:docs/superpowers/specs/2026-08-29-docs-workflow-family-design.md`, as the parent cites it (P:5) |
| **DW**, **DV**, **AUD** | `commands/docs-write.md`, `commands/docs-verify.md`, `commands/docs-audit.md` |
| **WC**, **CR** | `agents/walkthrough-composer.md`, `agents/claim-reader.md` |
| **BL** | `scripts/backlog-lines.py` |
| **BR**, **UB** | `references/docs-iteration/backlog-run.md`, `references/docs-iteration/unit-brief.md` |
| **EC**, **BF**, **CM** | `references/docs-audit/evidence-contract.md`, `backlog-format.md`, `coverage-model.md` |
| **FG**, **PS** | `references/docs-profiles/frontmatter-guidelines.md`, `docs-profile-schema.md` |
| **FH**, **GL** | `references/finish-and-handoff.md`, `references/gate-ledger.md` |
| **ROUTE** | `docs/docs-workflow.md` |
| **CS**, **MR** | `plugins/workflows-core/agents/code-scanner.md`, `plugins/workflows-core/references/model-routing/classification.md` |
| **SRG**, **PH** | `plugins/workflows-core/references/specs-repo-git.md`, `phase-handoff.md` |
| **WCG**, **BKR**, **DWR** | `.claude/rules/workflows-core-git.md`, `docs-workflows-backlog.md`, `docs-workflows.md` |
| **TF** | `docs/superpowers/to-fix.md` |
| **the account** | what a capture holds of the process as the person performed it: a folder's `capture.md` or `notes.md`, or the file an interactive run writes as each answer comes (S3-D4) |

## Intent

A `how-to` or a `tutorial` encodes a sequence a person performs, "which no amount of code reading yields" (FAM:794, its D22). Today route step 5 records that sequence by hand (ROUTE:137-177) and ends: "*Later: `/docs-capture` is planned to drive the capture and fill the slots a walkthrough names. No such command exists yet.*" (ROUTE:179).

This document designs `/docs-capture` to P-D12's contract (P:139):

- one `missing` unit of type `how-to` or `tutorial` per run;
- a skeleton derived from the product's code, which the person corrects by performing the process, in the session or from a folder they prepared;
- the skeleton and the capture reconciled, the difference reported and never resolved;
- the walkthrough and its `in-repo` images committed with the unit's move to `captured` (P:83, P:104), from which `/docs-write` then drafts the page (P:85).

## What ships today

**The contract.** P-D12 (P:137-139) sets the signature, the two modes, the skeleton, the reconciliation, the image rules by reference to P-D9, what is never automated, and the refusal of video. P-D6 (P:81-88) gives `missing → captured` to `/docs-capture`, in the commit holding "the walkthrough, its `in-repo` images", and `captured → drafted` to `/docs-write`, "prose from the walkthrough"; `schema_version` stays 1. P-D7 puts `captured` among `--next`'s statuses (P:93) and keeps `tutorial` and `how-to` out of `--batch` (P:95). P-D8 places the move in the commit holding "the walkthrough, its `in-repo` images and `units[].walkthrough`" (P:104). P-D9 binds every command that places an image to one set of rules and one fitness question per run (P:113). P-D11 says capture's results "carry no stamp and never count" (P:132). P-D13 holds a capture folder to "an existing directory, no symlink leaving it; image destinations named from the slot, never a source file name" (P:148). P-D15 gives this sub-project the teaching of `captured` to `/docs-audit` and `docs-audit-reviewer` (P:168), and P-D17 the copies of the lifecycle in BF, CM and FG (P:176).

**What sub-project 1 and 2 left for this command.**
- `/docs-write` refuses `captured` by name: "This release drafts from that state alone; any other value — `captured` among them — refuses the unit" (DW:97). Its `--next` candidates are `missing` units alone (DW:114).
- The walkthrough's shape, its home, and the verbs that write it ship: EC §4 (EC:67-117), BL's `walk-check`, `walk-stamp`, `walk-record`, `walk-new`, `walk-append` and `id-class` (BL:12-17, :147-218). `walk-new` writes "no captures:" (BL:194), and a `captures:` entry's keys are `slot`, `after_step` and `shows` alone (EC:114).
- `walkthrough-composer` composes from a page and reads nothing else: its "one caller is `/docs-workflows:docs-verify`" (WC:7), and it never proposes a `captures` entry (WC:104).
- The image classes and programs — `URL` under a prefix, the image extensions, the profile's `images` block, the walk's class test, and the image program's `take`, `state` and `place` — are DV's (DV:58-61, :63-100, :102-205), with the placement tests at DV:771 and DV:893.
- The held walkthrough — each read and write bracketed by the file's blob, its `not-hashed`, `not-held` and `no-blob` markers — is DV's (DV:215-236).
- The export of a source repository's commit, for an agent that holds no shell, is BL's `export` (BL:111-145), run by DV with a canary (DV:459-487).
- EC §5 already promises: "`/docs-capture`, once it ships, writes no stamp and keeps its results out of any walkthrough whose stamp would count them, so they never count." (EC:147). EC:7 and EC:119 name it as a later writer.
- BF §3 lists five statuses and follows the five "because nothing in this increment writes or reads a sixth" (BF:102-104).

**What nothing does yet:** derive a process skeleton from code; read a capture folder; compose a walkthrough from what a person did; write a walkthrough's `captures:`; place an image before a page exists; draft a page whose images are already committed.

**Three lessons sub-project 2 left, which this design answers up front** (TF:270, :307-321):
- **COMPOSED-STEPS-CONSENT** — the composer's steps are shown, not offered (DV:597). Q1.
- **STEP-RETARGET** — a step whose control was renamed keeps its old target (TF:312-316). A capture writes each step with the name the person found (S3-D9), so a captured walkthrough starts current; the gap stays open for `/docs-verify`.
- **UNWALKABLE-CLAIMS** — a claim no five-verb step expresses (TF:307-311). An account line no step expresses is reported and written nowhere (S3-D5); the hole stays as Q1 of sub-project 2 accepted it.

## Goals, non-goals, anti-goals

**Goals.**

1. `/docs-capture <unit-id> [<capture-dir>]|--next` takes one `missing` `how-to` or `tutorial` unit to `captured`, in one commit holding its walkthrough, its `in-repo` images and its backlog move.
2. The person corrects a skeleton derived from code; nobody describes a process from memory (FAM:796).
3. The skeleton and the capture are reconciled, and every difference is shown and reported, never resolved.
4. `/docs-write` drafts a `captured` unit from its walkthrough and places its images by reference.
5. `/docs-verify` walks a captured-then-drafted page as it walks any user page.
6. Three GIT-G1 truth edits, and no new GIT-G1 behaviour.

**Non-goals.**

- `stale → captured` (FAM:1026; BF:104), and every other `stale` edge: the drift track's (P-D6, P:88).
- A browser driver (EC:151), and any recording of the screen.
- Video, in any form (P-D12).
- `--batch` for a capture, which needs a person at each unit.
- An asynchronous form beside the folder mode: the folder is the asynchronous capture (FAM:803).
- A `--role` flag (FAM:820): the role is asked (S3-D4).
- Engineering units; `release` units (P-D14).
- An image optimiser, redaction or crop.
- STEP-RETARGET's retargeting verb, and UNWALKABLE-CLAIMS' method.
- A `schema_version` bump; any change to `/document`; a pull request opened by the plugin.

**Anti-goals.**

- A step written into a walkthrough that the person did not perform.
- A step whose label or route comes from the code without the person having confirmed it on the screen (EC:159).
- An image an agent has looked at, or one committed before the fitness question.
- A difference between the skeleton and the capture settled by the run.
- A capture's result that `/docs-verify` takes as an answer (P-D11).
- A value from the backlog, the profile, the folder, the account or an agent's return reaching a path, a ref or a command before its class test (P-D13).
- A walkthrough, a backlog or an image written by any program but its one writer (BKR:28).

## Decisions

### S3-D1. The command, its modes and its phases

Signature: `/docs-capture <unit-id> [<capture-dir>] | --next [--docs-repo <path>] [--skip-costs] [--skip-feedback] [--enforce-model=<model>]`.

**The mode is the arguments'.**

| Arguments | Mode | What the person prepares |
|---|---|---|
| `<unit-id>` | **interactive** | nothing: the run walks the skeleton with them, one question per step |
| `<unit-id> <capture-dir>` | **folder** | a folder outside the docs repository: the process performed once, screenshots taken, and what was done written down (S3-D4) |
| `--next` | **interactive**, the next candidate | nothing |

`--next` with a capture directory stops with `DOCS_CAPTURE_SELECTOR`: a folder is prepared for one unit, which `--next` does not know before it chooses. FAM:956's "`/docs-capture --next`" is the precedent for the selector.

**The phases, in run order.**

- **0. Resolve.** On DW's Phase 0 (DW:30-89), with these changes: no `--batch`; the second positional token is the capture directory, held as S3-D14 says before any read; no toolchain preflight and no ledger, since the run executes no profile command (S3-D17); the profile read for its content roots, its `images` block (held as DV:262 holds it), `branch_naming` and `commit_convention`; no page-level marker read, since the run writes no page.
- **1. Select** (S3-D2).
- **2. Sources and the folder.** BR §5 for the unit's evidence (S3-D3); in folder mode, the folder program and the image copies (S3-D4, S3-D8).
- **3. Consent** (S3-D17), then the role and, for an internal unit with images under several content roots, the content root (S3-D4, S3-D8).
- **4. Branch.** FH §6.2, then a re-check on DW's pattern (DW:174-180): the entry, its surface rows, its sources, the walkthrough's absence at the fixed-id path, and the profile's content roots and `images` block, all as the consent showed them.
- **5. Skeleton** (S3-D3).
- **6. Capture.** Interactive: the walk (S3-D4). Folder: the account Phase 2 read.
- **7. Compose and confirm** (S3-D5 to S3-D8): the composer, the reconciliation, the steps question, each URL, and the fitness question.
- **8. Write** (S3-D9): the images placed, the walkthrough written, the backlog moved.
- **9. Commit** (S3-D11). **10. Finish**: FH §6.5 and §6.6. **11. Report**, then the tail: feedback, follow-ups, cost, the resume pointer, and `commit-artifacts` last.

**Nothing is written into the documentation repository before Phase 8**, and Phase 8 runs only after the steps question and the fitness question have been answered to go on. A run that ends before Phase 8 has written nothing there; an interactive run's account stands in its walk directory (S3-D4, Q2).

**Ending early.** Five ends take no tail, as DV:22's do: an unknown flag, a bad selector (a malformed capture-directory token among them), a run-flag stop, *Cancel* at the ladder, and a target in no work tree. Each comes before the target is resolved, and the last keeps SRG:133's "Three runs' command bodies lead to that last case" true by the command's own statement, as P-D3 has DW and DV state it. Every later stop takes the stop route.

**Shared by citation.** The command reads BR whole before Phase 0 (BR:9) and cites its sections, with `<RUN>` `DOCS_CAPTURE`, `<run>` `dc-docs-capture`, the scan phase Phase 5, the consent Phase 3's, and the reach set empty, since no writing agent runs. What BR does not yet hold and this command needs moves there first (S3-D16).

### S3-D2. Selection

**The unit tests**, in order. Under `<unit-id>` a failure stops the run with its line; under `--next` it passes the unit over, that line its reason (DW:95).

1. **Its status is `missing`** (P-D6, P:88). `captured` refuses with `/docs-write <id>` as the next step; `drafted`, with `/docs-verify <id>`.
2. **`blocked_by` is empty** (DW:98).
3. **No page carries its id**: BR §6's page-tag read, as DW:99 runs it. A page carrying the id is one `/docs-audit --refresh` moves the unit by.
4. **Its surface resolves, and is not a release** (DW:100).
5. **Its type is `how-to` or `tutorial`** (P-D12; FAM:794), its audience `user` (BF:40) and its visibility legal (DW:101). A `tutorial` resolves its `journey` (BF:78); the capture never adds, drops or reorders a journey surface (S3-D15).
6. **Its walkthrough is unset, and its fixed-id path free.** The entry has a `walkthrough:` line and it is `null`, `~` or empty; `id-class --id '<id>'` prints `walkthrough: true` (BL:216); nothing stands at `.dev-workflows/walkthroughs/<id>.yml`, and the directory is a real directory or absent, by DV:336's tests; and `check-ignore` exits 1 on that path (DV:336). A unit that already names a walkthrough is refused: `/docs-write` drafts from it as it stands, and the line says so, with the way to capture instead (remove it and set `walkthrough: null`). Rejected: extending a hand-written walkthrough, which would put a capture's steps beside steps nobody performed, against the first anti-goal.
7. **Its sources resolve**: BR §5 steps 1, 2, 4 and 5. An artifact entry is named in the consent and the report as not read — a capture reads no specs document — and refuses nothing, since BR §5 step 3's refusal exists to protect a read this run never makes.
8. **Interactive mode has a skeleton to walk**: at least one code entry survives test 7. Otherwise `DOCS_CAPTURE_NO_SKELETON`, naming the folder mode. Folder mode runs without one, and its reconciliation says so (S3-D6).

**`<unit-id>`.** Then the base read, as DW:107-112 makes it, its stop `DOCS_CAPTURE_BASE_MOVED`.

**`--next`.** The candidates are `missing` units of type `how-to` or `tutorial`, `blocked_by` empty, surface a row or `null` with evidence or a journey, not `release`, id in `UNIT_ID`, in priority and then file order (DW:114). Each takes tests 1 to 6. Then the unmerged-branch read is **`backlog-lines.py moved --own-moves`**, as DV:352 makes it: a ref names a candidate only where that ref itself changed its status (S2-D2). Then each remaining candidate takes tests 7 and 8 until one passes. No candidate is `DOCS_CAPTURE_NO_CANDIDATE`.

### S3-D3. The skeleton

**What it is.** The route sequence, the form fields and their validation messages, and which role reaches which screen (FAM:796), as steps in EC §4's five verbs (EC:93). It is shown and corrected; **it is never written into the repository**.

**How it is read.** After the branch, in this order:

1. **One `code-scanner` per clone** the unit's code entries resolve to, as DW Phase 4 dispatches them (DW:188-210) — the fixed refresh policy, `<top>`'s own settings, every status handled as there — so that `prep.scanned_ref`, resolved to a commit, is that repository's **today**.
2. **The export** of each clone's today, the whole tree, by BL's `export --whole` (BL:111-145), under one export root, with the canary DV:476-487 makes — both moved to BR (S3-D16).
3. **`skeleton-planner`**, below.

**The agent is `skeleton-planner`, new, in `docs-workflows`, on the §2 Opus chain** — MR:575's synthesis/planner row, which its name places it in. It decides the order of a process a person will be asked to perform. One dispatch per run.

Its contract:

- **Tools: `["Read", "Grep", "Glob"]`**, under the export root alone, as CR holds them (CR:4; S2-D5's note of 2026-11-18). It runs no command and writes nothing; the canary tests its reads, as DV's reader's are tested.
- **Inputs:** the unit's `id`, `title`, `type`, `audience` and `roles`; the role the person performs as (S3-D4); the surfaces — the unit's, or each journey surface in order — each with its `id`, `kind`, `title` and evidence paths; per clone `{repo, export path, manifest path}`; the scanners' returns, as hints; the canary's token and count.
- **Method:** steps in the five verbs, each `target` and `expect` within the classes `walk-new` holds (BL:185-197), at most 200; each step with its `source`, `{repo, path, lines}` in the export; `preconditions`; and `unreached` — each screen or route the surfaces' evidence holds that no step passes, with its source and why (another role reaches it; a branch of the flow; an error state). For a tutorial, each step carries the journey surface it belongs to, in journey order.
- **Its return is held** before anything shows or uses it, on DV's pattern for the composer (DV:608-695): each step to `walk-new`'s classes; each source to the export's manifest, a known set, mapped back to the repository path; each surface tag to the unit's journey. A return that fails is **unusable**: interactive mode stops with `DOCS_CAPTURE_NO_SKELETON`, its reason the agent's; folder mode goes on, and the reconciliation says the skeleton is unusable.
- It carries the family's untrusted-content block, as WC:110-145 does.

**Rejected:**
- **`walkthrough-composer` reading code.** Its `tools: ["Read"]` and its rule that it never reads code (WC:4, :9, :96) are what keep a user claim off code (EC:159). A composer that read code would lose the one property its caller relies on.
- **`claim-reader` in a second mode.** It grades claims a unit's move rests on (MR:575); composing a sequence inside a grader mixes the two jobs.
- **`code-scanner`'s return alone.** It classifies themes and returns evidence paths (CS:82-86), never a label, a field or an order.
- **Sonnet.** The skeleton is a draft the person corrects step by step, so a wrong step costs a `differs`. It is also the sequence the person is asked to walk, and MR's §9.1 principle puts synthesis on Opus. One dispatch per run, beside minutes of a person's time.

### S3-D4. The capture: interactive and folder

**The role and the environment, both modes.** Where the unit's `roles` hold one role, it is the walkthrough's. Where they hold more, one question at Phase 3, its options the roles in the unit's order, the overflow rule of `workflows-core:next-phase-offer` where more than four. A free-text answer naming one of them, whole, is that role; any other is asked again. The `environment` is asked once, in plain text, one line, as DV:700 asks it. The person names both; no agent does (WC:107).

**Interactive.** After the skeleton:

1. **Before the first step**, the run tells the person the role, the environment and the skeleton's preconditions, as DV:715 does before a walk.
2. **One question per skeleton step**, in order. Its text gives the step's number, its action, target and expect, and its source in the code, each written as BR §2 writes a free-text value read from data. It says what each answer records, and **the renamed-control rule** (DV:715; EC:130): a control or a route found under another name is `differs`, what you did and saw being its name now and what followed; one not found at all is `not done`, save where the step's `expect` says it is hidden or absent, where not finding it is `confirmed`.
   ```
   choices: ["confirmed", "differs (you'll be prompted for what you did and saw)", "not done (you'll be prompted for why)", "Stop — keep the account for a later run"]
   ```
   `differs` and `not done` ask for their text, plain, one line, required, and re-asked where empty or multi-line (DV:719's answer test). A free-text answer naming one of the four is that one; any other is asked again.
3. **After the last step**, until the first option is chosen:
   ```
   choices: ["That was the whole process", "There was more (you'll be prompted for what you did)"]
   ```
4. **The account, as each answer comes.** The run keeps `<walk dir>/capture.md`, written with the Write tool after each answer, in the folder mode's preferred form: item `<k>` for each step performed — a `confirmed` step as the line its question showed, a `differs` step as the person's words, each *There was more* as the person's words. A `not done` step and its reason go to `<walk dir>/skipped.json`, for the reconciliation. Each `confirmed` step is also kept as the skeleton gave it, in `<walk dir>/confirmed.json`, for the composer to return unchanged (S3-D5).
5. **Stop** ends the run by the stop route with nothing written to the documentation repository. The report names `<walk dir>`, keeps it, and gives the command that resumes from it, `/docs-capture <id> '<walk dir>'` — a folder run on the account the walk wrote (Q2).
6. **No image.** An interactive run takes no screenshot: the folder mode carries images (FAM:818). A stopped walk's directory takes them, referenced from its `capture.md`, before its folder run. The consent and the report say so.

**Folder.** The capture directory is read once, at Phase 2, by **the folder program**, the command's own:

- **The directory** is held as S3-D14 says: a real directory by `lstat`, not a link, outside `<top>`. Its entries are listed once, never recursed into; each is a regular file by `lstat`, or counted and never followed — a link, a directory, another kind. A name outside the folder-name class is counted and never printed.
- **The preferred form: `capture.md`** — numbered steps with images referenced inline, "unambiguous about order and alignment" (FAM:805-812). A regular file of at most 1 MiB, strict UTF-8. The program prints its items — each numbered list item's number, first line and last line — and, per item, each image reference `![<alt>](<name>)` whose `<name>` equals a listed file's name, whole, a known set, and ends in an image extension. A reference holding `/`, `..`, a query, a fragment or a scheme is refused and counted, never followed — save under `object-store` and `cdn`, where a reference may be a URL, held to the `URL` class under its prefix (S3-D8). A listed image no item references is reported, and not taken.
- **The fallback form** (batch 4): no `capture.md`; images named `<nn>-<name>.<ext>`, `<nn>` one to three digits, read in numeric order, two images with one number refused; an optional `notes.md` of free prose, at most 1 MiB. The composer proposes which image follows which step, and the person confirms it (S3-D7): "proposes an alignment of notes to images and asks you to confirm it rather than assuming one" (FAM:814).
- **Neither form** stops with `DOCS_CAPTURE_NO_ACCOUNT`, which names the convention and the page that documents it, since "a convention nobody can look up is not one" (FAM:805).
- **The account's copy.** `capture.md` or `notes.md` is copied into `<walk dir>` and held by its blob, as DV:599 holds the page's copy; the composer reads the copy.
- **The images' copies** are taken at Phase 2, as each is named, by the image program's `take` (DV:102), streamed and bounded by `images.max_bytes` under `in-repo`: so the image placed is the one the folder held when the run read it, whatever happens to the folder later. Under `object-store` and `cdn` nothing is copied: the person uploads (S3-D8).

**A folder inside `<top>` is refused.** Its screenshots are not yet judged (S3-D8), and inside the repository they are untracked changes that §6.2's clean-tree check names, whose *Stash* would hide the very files the run reads (FH:164). Keeping the folder outside also keeps it out of every `git add` a person runs there.

### S3-D5. The composer's `capture` mode

**`walkthrough-composer` gains a third mode, `capture`**, beside `compose` and `extend`, which do not change. In it, the account is what the agent reads in place of a page.

- **Tools: `["Read"]`, unchanged.** It reads its handoff, the account's copy and EC. **It never reads code, and never an image**: its *Hard rules* gain that it reads no path the account or the handoff names — an image's least of all.
- **Inputs:** `mode: capture`; `account_path`; `form`, `list` or `notes`; the unit; the role, given, never proposed; the images — in the `list` form each name with the item that references it, in the `notes` form each name with its number; and, from an interactive run, `confirmed`, each item whose step the person confirmed, with that step.
- **Method.** WC's Method steps 2 to 5 (WC:46-62), read with "the account" for "the page": each thing the account says the person did or saw is a claim, and each step states one; a `target` names only a control, a label or a route the account names (WC:54); a line no step of the five verbs expresses is `uncoverable`, with the reason (WC:57-62). **A `confirmed` item is returned as the step it was given, unchanged.** It proposes `preconditions` from what the account says held before the first step, `[]` where it says nothing. It proposes **`captures`**: per image, `{image, after_step, shows}` — in the `list` form after the last step that covers the item referencing it; in the `notes` form after the step the notes place it, the proposal the person confirms; `shows` in the person's own words, the reference's alt text or the item's line, never from the image.
- **Return:** `status`; `preconditions`; `steps`; `coverage`, per account line its quote and line, then its steps or `uncoverable: <why>`; `captures`; `notes`.
- **Held** before anything shows or writes it: the return test of DV:608-695 for the steps; each `quote` standing on its `line` of the account's copy (DV:610's claim test); each `confirmed` item's step equal, as JSON, to the one handed over; each capture's `image` a name the run handed over, its `after_step` a step the return holds — in the `list` form one of the steps covering that image's item — and its `shows` one line of at most 500 characters. A return that fails is unusable: the run ends with nothing written, the report quoting its `notes`.

**Rejected:**
- **A new agent.** It would carry a second copy of WC's vocabulary rules, its hard rules and the definition of when a step states a claim, which BL's self-test pins between WC and UB (`states_definition_pinned`, BKR:33) — two copies of one rule, which drift.
- **The skeleton as the walkthrough, with the answers as results** (Q2's second alternative, S3-D9).
- **`doc-writer`**, a page writer, for a YAML composition.

**WC's changes**, each named: its description (WC:3) and opening (WC:7) name `/docs-capture`; *Inputs* and *Entry validation* gain the mode; Method steps 2 and 6 gain the account and the given role; *Output* gains `captures`; and the hard rule "NEVER … propose a `captures` entry" (WC:104) holds in `compose` and `extend` alone. `/docs-verify`'s fixtures re-run on the two old modes are the check that they read as before.

### S3-D6. The reconciliation

**A program, not an agent, computes the difference.** Given the skeleton's held return and the composer's, each as a JSON file the run writes, it aligns the two step lists by their longest common subsequence on `(action, target)`, each label case-folded and its whitespace collapsed, and prints indices only:

- the pairs matched;
- the pairs matched whose `expect` differs;
- each skeleton step the capture holds no match for, with its source in the code;
- each captured step the skeleton holds no match for;
- from an interactive run, each step answered `not done`, with its reason from `skipped.json`;
- for a tutorial, each journey surface no captured step matches a skeleton step of: "the capture did not pass `<surface>`".

**It is shown, reported and never resolved.** The run shows it before the steps question (S3-D7) and writes it into the report and the pull-request draft. Nothing in it changes a step, a capture or the backlog, and no option is recommended because of it: "you may have skipped a step, or the code may carry a path you never use. Either is worth knowing, and neither is an error" (FAM:816).

**Why the walkthrough holds the capture's version, and that this is not a resolution.** A user claim is settled by observation, and reading the code that renders it "is not the same act as looking at it" (EC:23, :26). So the walkthrough records what the person did, and the code's reading stands beside it in the reconciliation. Which of the two the product should do is the person's to decide; the run decides neither. Where the code's reading resurfaces when `/docs-write` drafts the page, the claim is marked (S3-D12), and `/docs-verify`'s walk observes it.

Where there is no skeleton (S3-D2 test 8; S3-D3's unusable return), the reconciliation says so, and why.

### S3-D7. The steps question, and the gate on a captured walkthrough

**One question, after everything is shown and before anything is written.** Its text gives, each value as BR §2 writes a free-text value read from data:

- the walkthrough to be written — its role, environment and preconditions, each step by its number with its action, target and expect, and each capture by its slot, with the step it follows, its `shows`, and its image's name in the folder or its URL;
- each account line no step expresses, with why, which the walkthrough will not hold;
- the reconciliation (S3-D6).

```
choices: ["Write this walkthrough (Recommended)", "Cancel — nothing is written"]
```

In the fallback form, where the alignment is the composer's proposal (S3-D4), confirming it is the person's (P-D12), so no option is recommended:

```
choices: ["Write this walkthrough and this alignment", "Cancel — nothing is written"]
```

*Cancel* takes the stop route; an interactive run's walk directory is kept, as on *Stop*. A free-text answer naming one of the two is that one; any other is asked again. This is Q1's question for this command; Q1 also asks whether `/docs-verify` takes its counterpart.

**The gate on a captured walkthrough** — the item P:194 leaves this sub-project — **is the person who performed the process, reading every step before it is written, with the programs that hold both returns.** No reviewer agent grades the walkthrough. This is the gate `/docs-verify`'s composed walkthrough has (S2-D11), and the walkthrough holds no prose to grade. The page drafted from it then takes `doc-reviewer` at Opus (UB §4.3), and `/docs-verify`'s walk (S3-D13). Rejected: an Opus reviewer of the walkthrough, which would grade, after the fact, what the one person who saw the screens has just read.

### S3-D8. Images

**One set of rules for every command that places an image** (P-D9, P:113): `images.policy` — `in-repo` under `images.root`, or under the internal tree for an internal unit, one path per slot, within `images.max_bytes`; `object-store` and `cdn` commit nothing — and one fitness question per run over every image, by its path or its URL. The classes and programs are DV's (DV:58-61, :63-100, :102-205), moved to BR so that all three commands cite one copy (S3-D16).

**Slot names come from the step, never a file** (P:148): `step-<n>` for the image after step `<n>`, and `step-<n>-<k>` for the `<k>`-th after it, `<k>` from 2. Each is in `UNIT_ID`.

**Under `in-repo`** each image's copy (S3-D4) is placed at Phase 8, by DV:893's rules: `<images.root>/<unit-id>/<slot>.<extension>` for a public unit, and `<content root>/internal/assets/<unit-id>/<slot>.<extension>` for an internal one. Before each placement, the tests DV:771 makes — the image program's `state`, the tracked test where a file stands, no file of another extension at the slot, and `check-ignore` exiting 1 — and then `place`, which follows no link on the way. DV:771's first test, the walk's class test's `ref`, needs a page, which a capture has none of: here the placement path is held to `IMAGE_PATH` (S3-D9) in its place, and the reference is `/docs-write`'s to build (S3-D12). **An internal unit's content root**: the run's one content root, or, where the run has several, the one the person names at Phase 3 (S3-D1). `/docs-write` then holds the page to it (S3-D12), since an image under one content root cannot be linked from a page under another.

**Under `object-store` and `cdn`**, the person uploads and supplies the URL (PS:137-138). After the steps question, the run asks, once per image whose reference names a file, for the URL of that file once uploaded: plain text, one line, held to the `URL` class under `images.public_prefix`, or `images.internal_prefix` for an internal unit under `object-store` (DV:58, :63-100), and refused, never printed, and asked again where it fails. Under `cdn`, an internal unit's question says that the prefix is public whatever the page's visibility (DV:763). A reference already written as a URL in `capture.md` is held the same way. **Staging** — the item P:194 leaves this sub-project — **is the capture folder itself**: a persistent directory the operator owns, as DWR:75 allows for `/document`'s screenshots, never `/tmp` and never the docs repository. The run copies nothing for these policies.

**A profile with no `images` block** and a folder holding images stops before the consent with `DOCS_CAPTURE_NO_IMAGE_POLICY`: dropping the images in silence would lose them, since the unit cannot be captured again (S3-D2 test 1).

**The fitness question** (P-D12), once, after the steps question and each URL, and before any write, over every image by its path in the folder or its URL; it says that nothing in this run looks at an image, and, for an internal unit under `cdn`, that each URL is public. No option is recommended, as DV:775-777:

```
choices: ["They show nothing that must not be published", "Cancel — nothing is written"]
```

**Image metadata** — the item P:194 leaves this sub-project — is one new key on a capture entry, `image`: the placement path relative to `<top>` under `in-repo`, or the URL under the other two (S3-D9). Nothing else is recorded: no size, no hash, no source file name, no time.

**Video is refused by its extension.** A name outside the six image extensions (DV:59) is no image, reported and not taken. An animated GIF is an image, and the fitness question covers it.

### S3-D9. The walkthrough a capture writes

**Where.** `.dev-workflows/walkthroughs/<unit-id>.yml`: the fixed id DV:55 gives a walkthrough a unit does not name, so the walkthrough's id is the unit's id (S3-D2 test 6).

**What.** The `walkthrough:` block — `id`, `unit`, the role, the environment; `preconditions`; `steps`, the composer's, in its order; and `captures`, each `{slot, after_step, shows, image}`. **No `stamp:` and no `result:`.** A capture's steps are the process as performed, not answers to a walk, so there is no result to record; EC:147's sentence becomes "writes no stamp and no result", and P-D11's "never count" then holds by construction, since a walk has nothing to take and nothing to clear.

**Rejected: the skeleton's steps with the person's answers as results** (Q2's second alternative). Two of the shipped behaviours make that walkthrough wrong for every later walk. A step answered `not done` would be walked again by `/docs-verify`, which clears every result at its stamp (DV:709), answered `blocked`, and fail the move test every time (DV:773). A `differs` step would keep the skeleton's target, STEP-RETARGET's stale step from its first commit (TF:312-316).

**BL's verbs.** No new verb.

- **`walk-new`** takes an optional `captures` list in its `--from` JSON: each entry's `slot` in `UNIT_ID`, its `after_step` one of the steps it writes, its `shows` in its string class, and its `image` in **`IMAGE_PATH`** — `PAGE_PATH`'s rule with an image extension for `.md` — or in the `URL` class. It writes them after `steps:`, each a one-line flow mapping of double-quoted values. Without `captures` its output is byte for byte today's, which `/docs-verify` relies on, and the self-test pins both. BL:194's "no captures:" becomes "captures: only where `--from` holds them".
- **`walk-check`** prints each slot's `image` where it is in its class, and `null` otherwise, counting those in `images_outside_class`.
- **`id-class`** serves as it stands (S3-D2 test 6). `walk-stamp`, `walk-record` and `walk-append` are not used.
- **EC §4's shape** takes `image` among a capture entry's keys (EC:114), its reason still `capture`. EC §4, BL and its `--selftest` change in one commit (BKR:28). The self-test gains a captured example, read from EC §4, as `walk_ec_example_in_shape` reads today's (BL:5229).

**Held.** `walk-new` runs in the bracket DV:217 gives it, its last line the walkthrough's blob. One `walk-check` read follows, in DV:216's bracket, and its `steps` and `slots` must equal what was handed over. The walkthrough is held again immediately before §6.3's `add`. The brackets move to BR (S3-D16). `walk-new` writes every line ending in `\n` (BL:194), so no line-ending setting changes what the commit stores: S2-D9's CRLF case, which a prepare's hold after its commit answers, does not arise, and no checklist names the commit.

### S3-D10. The status `captured`

**BF §3** gains it, with its writer, by BF:104's own reasoning: the sixth value its paragraph foresaw, from `missing` and leading to `drafted`, and a value a reader once treated as a later spec's. Its rows:

| From | To | What moves it | Which command writes it |
|---|---|---|---|
| `missing` | `captured` | a person performed the process and its walkthrough was recorded | **`/docs-capture`, in the commit that holds the walkthrough and its `in-repo` images** |
| `captured` | `drafted` | a page is written from the walkthrough | **`/docs-write`, in the commit that writes the page** |

`stale → captured` stays with the drift track (P:88). BF:102's "one of five values", BF:104's paragraph and BF:116's "Four values … three commands" are each rewritten against what ships. **`schema_version` stays 1** (P:88). An older release reads `captured` as an unrecognised status (BF:104; P-D16, P:172).

**Coverage.** A `captured` unit counts in its cell's denominator and never in its numerator (BF:151; P:88).

**`/docs-audit --refresh`** reads a `captured` unit as it reads a `missing` one where a page carries its id: a page with a marker lands it on `drafted`, and one with none on `published` (AUD:226; BF:118-121). That is the case where a `/docs-write` commit's backlog move a merge lost, and every backlog run's page carries the page-level marker until it is verified (EC:63), so it lands on `drafted`. A `captured` unit no page carries stays `captured`, its walkthrough preserved (BF:88). AUD:231's unrecognised-status bullet no longer reaches it. `docs-audit-reviewer` knows the value (its :38 and :111). **CM:92 and FG:110**, the lifecycle's two copies, gain it; so do ROUTE's steps and the `docs-backlog.md` reference page's state diagram, its labels quoted for the mermaid gate.

### S3-D11. Commits and the handoff

**FH §6.3 gains a verb, `capture`.** The subject is `docs: capture <unit-id> (<type>, <audience>)`. The body is `Unit: <unit-id>` and `Walkthrough: <unit-id>` — **no `Page:` line**, since a captured unit has no page; FH:178's "two lines, `Unit:` and `Page:`" gains the capture form. The paths are the walkthrough, each `in-repo` image placed, and `.dev-workflows/docs-backlog.yml`, each through §6.3's ignore test (FH:176). The edit before it is `backlog-lines.py edit --id '<id>' --from missing --status captured --walkthrough '<id>'` (BL:86-110): `--from` refuses an entry another writer moved meanwhile, and `--walkthrough` names the walkthrough in the commit that holds it, as DV:1010 does.

**FH §6.4.** The run's **created paths** are the walkthrough and each image placed where nothing stood; its **edited paths** the backlog, and each image placed over a tracked file, copied first (BR §9). Unlike `/docs-verify`'s, this command's walkthrough is a created path: a capture that does not commit moves it under `unfinished/<unit-id>/` with its images, and restores the backlog. FH:183's "A user unit's walkthrough is never among a unit's created or edited paths" is narrowed to `/docs-verify`'s.

**No record commit on an unfinished capture** (Q2). An interactive run's account stands in its walk directory, from which a folder run resumes. Nothing of an unfinished capture enters a commit, because the screenshots are not judged until the fitness question, which comes last: a record commit would put unjudged images in history, which a push publishes and only a rewrite removes (FAM:564).

**§6.5**, the push offer, once, where the run made its commit. **§6.6** gains, for `/docs-capture`: the mode; the walkthrough, by its id, and each step written, by its number; each capture, by its slot, with its placement path — saying so where it replaced a tracked file — or its URL; each account line no step expresses; the reconciliation; and `/docs-write <unit-id>` as the next step. **§6.1 and §6.2 keep their text**; the slug is `docs-capture-<id>` (`workflows-core:branch-naming` §1.3), its prefix fallback `docs/` (§2.4).

### S3-D12. `/docs-write` takes a captured unit

**Selection.**
- **Unit test 1** takes `missing` or `captured` (DW:97; P:88), its line naming both.
- **Unit test 7** (DW:103): a `captured` unit must name its walkthrough, else `DOCS_WRITE_WALKTHROUGH` with a reason of its own. The walkthrough passes BR §7's admission and is read by `walk-check` (BKR:28): in shape, its `id` and `unit` the unit's, at least one step. Each capture's `image` is in class: under `in-repo`, a regular, tracked and clean file at the placement path S3-D8 gives for the unit's visibility; otherwise a `URL` under the prefix its policy names. A failure refuses the unit, naming the slot.
- **`--next`** takes `missing` and `captured` candidates, in priority and then file order (DW:114; P:93). **`--batch`** is unchanged: it excludes `how-to` and `tutorial` (DW:114; P:95), so it never takes a `captured` unit.
- **The unmerged-branch read** passes `--own-moves`, and Phase 9's edit `--from` (Q4). Without the flag, a `captured` candidate is passed over wherever any other unmerged branch cut before the capture holds it as `missing`, since `moved` names a unit wherever a ref's status differs from the working one (BL:66-68) — S2-D2's C1 trap, reached by ordinary use.

**Placement and consent.** Phase 2 places the page as today. **A captured internal unit's page lies under the content root its images were placed under** (S3-D8), or the unit stops, naming that root. The consent names each image by its placement path or URL. Then **the fitness question**, once, over every image, as S3-D8 gives it: `/docs-write` places a captured unit's images (P:113), so it asks, and *Cancel* takes the stop route with nothing written. Phase 3's re-check holds the walkthrough's `walk-check` answer and each image's blob to what the consent showed.

**Where the walkthrough's prose and images enter the page: Phase 5, through `doc-writer`**, where a walkthrough's slot comments enter it today (UB:145). The unit brief gains:
- **`captured: true`**, a top-level field the orchestrator writes for a `captured` unit alone;
- **`captured_images`**, one `{slot, ref, shows}` per capture with an image, `ref` built by BR's `ref` program from the page path and the placement path (DV:61, :93-97), or the URL; `shows` as the walkthrough gives it, read with the Read tool, as data. It is `[]` for a `missing` unit.

**UB's sections, each named** (BKR:29 has UB read whole on any change):
- **§2**, the two fields. Its `walkthrough` field says a captured unit's is the process a person performed.
- **§3.3 step 5**: after each slot comment a `captured_images` entry names, the image line as §3.4 step 5 writes one (UB:179), and still no file copied or staged.
- **§3.3 step 7**: under `captured: true`, what a person sees and does rests on the walkthrough. Where a scanner return names the same control, route or result otherwise, the writer writes the walkthrough's version and marks it `[NEEDS CLARIFICATION: <the code reads …>]`. The code's reading is shown, not followed, and the page goes to `/docs-verify` marked.
- **§4.3, Factual correctness** (UB:230): under `captured: true`, a claim the walkthrough states that a scanner return contradicts is no finding where it is marked so, and a BLOCKER where it is not.
- **§4.3, Screenshots** (UB:236): under `captured: true`, each `captured_images` entry's image stands once, on the line directly after its slot comment; any other image is a finding.

UB §1's list is unchanged: these are sections it already names.

**Phase 9**: `edit --status drafted`, with Q4's `--from`. The page and its references commit; the images are already in the tree from the capture commit.

**The page-level marker** a captured page carries is Q3's.

### S3-D13. `/docs-verify` on a captured-then-drafted page

**It feeds the walk as any named walkthrough does.** Phase 1 test 6 admits it, named (DV:333-337). Its stamp state is `none` and it holds no result, so nothing counts and nothing is cleared (DV:365). The composer runs in `extend` (DV:601), and covers with the capture's own steps the claims the page took from them, appending only for what the capture did not show. The walk writes its stamp at its start (DV:709), as for any walkthrough. P-D11's rule, that capture's results never count, holds because the capture wrote none (S3-D9).

**A slot already filled is not asked about.** The slot program (DV:751-761) also reads the line after the slot's comment: where it is an image reference, the slot is **filled**, asked nothing, and reported as filled at capture. Asked, the walk's image would be written on the line directly after the comment (UB:179), above the capture's, and the page would show two. The prepare's checklist (DV:801) names such a slot among those the run asks nothing for, and why.

**The composed-steps question** is Q1's.

### S3-D14. Untrusted input

The command takes BR §2's rules by citation, and adds these:

- **The capture-directory token** holds no whitespace, as no token does, does not open with `-`, and holds no control or bidirectional character. The path it names must be, by `lstat`, a directory and no link, and its resolved path one the containment test against `<top>` prints `outside` for (S3-D4).
- **The folder's names** are held to a folder-name class, `^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$`, before any is printed or used; each entry is read by `lstat`, never followed. An image reference resolves against the listing, a known set, and is never opened as a path (S3-D4).
- **The account's text** — `capture.md`, `notes.md`, a typed `differs`, a typed *more* — is data. It reaches the composer through a file and the Read tool, and a question, the report and the draft as BR §2 writes a free-text value read from data. It reaches no shell: each typed answer is written by the Write tool, and the folder program reads its files by a path held to its class (DV:30).
- **The images** reach no agent and no shell. Their bytes are streamed by `take`, bounded by `images.max_bytes` (DV:102); their names never become destinations (S3-D8); each typed URL reaches a program through a JSON file the Write tool writes (DV:63).
- **The two returns** are held before anything shows them (S3-D3, S3-D5). A steered composer can still write steps the account does not say: the person reads each one in the steps question, the residual S2-D11 names for `/docs-verify`.
- **The alignment** in the fallback form is the composer's proposal, confirmed by the person, with no option recommended (S3-D7).
- **Who sees what**, one unit each:
  - `code-scanner`: one repository, the unit's titles and type, its evidence paths, as in DW;
  - `skeleton-planner`: its handoff and the export root;
  - `walkthrough-composer`: its handoff, the account's copy and EC — never code, never an image;
  - no other agent runs.

### S3-D15. What is never automated, and how each is kept by hand

| P-D12's item | How it is kept |
|---|---|
| performing the process | the person performs it; the run asks or reads what they wrote, and drives no browser (EC:151) |
| taking a screenshot | the person takes it; the run copies the file they name, and makes none |
| uploading one | under `object-store` and `cdn` the person uploads and types the URL; the run commits nothing for it (S3-D8) |
| choosing a tutorial's journey | the unit's `journey`, picked in the backlog by a person (CM:56-62; BF:84), stands; the skeleton follows it, the capture never adds, drops or reorders a surface, and the reconciliation reports a surface the capture did not pass (S3-D6) |
| confirming a notes-to-images alignment | the composer proposes, and the person confirms at a question with no option recommended (S3-D7) |
| resolving a discrepancy | the reconciliation is a program's report; the walkthrough holds what the person did, the code's reading stands beside it, and no step, capture or status records a winner (S3-D6) |
| judging that an image shows nothing it must not | the fitness question, once per run, over every image by path or URL, no option recommended; no agent reads an image, and each `shows` is the person's words (S3-D8) |
| video | refused by its extension (S3-D8) |

### S3-D16. Shared by citation: what moves into BR

P-D4 rules out a second prose copy, and S2's Q2 extracted the parameter-free blocks into BR rather than have one command cite another's phases. Three blocks this command needs are DV's today, so batch 1 moves them, each cited by DV with its behaviour and stop codes unchanged:

- **BR §11, Images**: the `URL` class, the image extensions, the profile's `images` block and an image's reference (DV:58-61); the walk's class test (DV:63-100); the image program (DV:102-205); the placement tests (DV:771, :893).
- **BR §12, The walkthrough, held**: the read and write brackets and their markers, `not-hashed`, `not-held` and `no-blob` (DV:215-219), with `<RUN>_WALK_WRITE` as their stop. DV's routes into its stop (DV:220-236) stay in DV.
- **BR §13, The export and its canary** (DV:459-487), with the reader a parameter.

**What stays literal in each command body** is S2-D1's table (S2:202-212): the core-references preamble, the load-by-part paragraph, **Load the question rules.**, the run-flags strip, the model-routing call and the `impl-maintenance` dispatch, `emit-cost`, `args: "specs-repo-git commit-artifacts`, and `scan-refresh`.

### S3-D17. Stop codes, the consent and the report

**Stop codes** are `DOCS_CAPTURE_*`, on DW's and DV's families: `UNKNOWN_FLAG`, `SELECTOR`, `NOT_A_REPOSITORY`, `NOT_WRITEABLE`, `NO_PROFILE`, `PROFILE_IMAGES`, `NO_BACKLOG`, `UNCOMMITTED`, `BACKLOG_UNREADABLE`, `BACKLOG_SHAPE`, `UNKNOWN_SCHEMA`, `DUPLICATE_ID`, `NO_UNIT`, `STATUS`, `BLOCKED`, `PAGE_TAGGED`, `SURFACE`, `RELEASE_UNIT`, `TYPE`, `WALKTHROUGH`, `EVIDENCE`, `BASE_MOVED`, `NO_BASE`, `NO_CANDIDATE`, `UNIT_CHANGED`, `PROFILE_CHANGED`, `SCRATCH`, `WALK_WRITE` and `BACKLOG_EDIT`, each as its namesake in DW or DV; and this command's own: `NO_SKELETON` (S3-D2, S3-D3), `FOLDER` (the directory refused, S3-D4, S3-D14), `NO_ACCOUNT` (S3-D4) and `NO_IMAGE_POLICY` (S3-D8).

**The consent**, once, before any scan. Its text gives:

- the unit — id, title, type, audience, visibility — and its journey, for a tutorial;
- the mode — in folder mode, the folder by its resolved path, its form, its items and its images by name, the images it will not take and why;
- each clone, by path, flagged where only this answer admits it, and that each is scanned at its default branch and exported whole, into a scratch directory the run removes;
- each artifact entry, not read;
- the two Opus dispatches, `skeleton-planner` and `walkthrough-composer`;
- the `images` values as Phase 0 held them;
- that nothing is written before the steps question and the fitness question;
- that no build, lint or style check runs, since no page is written;
- in interactive mode, that it takes no image, and that *Stop* keeps the account for a folder run;
- the branch, and each unreadable ref, as DW:150 gives them.

```
choices: ["Capture it (Recommended)", "Cancel"]
```

*Cancel* takes the stop route with nothing written.

**The report**: `## Docs-capture Report`, its sections Classification, Model Routing, Target, Selection, Sources, **Skeleton** (its steps, each with its source; `unreached`), **Capture** (the mode, the account's items, the images taken and those not), **Walkthrough** (its path, each step and capture written, each account line no step expresses), **Reconciliation** (S3-D6), **Images** (each placed path or URL, and the fitness answer), Git state, Pull-request draft, Untrusted-content notices, and Next step — `/docs-write <unit-id>` where the run committed; on *Stop*, the resume command (S3-D4). There is no *Verification gates* section: the run keeps no ledger, and says so.

### S3-D18. Model routing

**MODERATE** per run: one walkthrough and its images, its blast radius one branch, unmerged.

- `skeleton-planner` and `walkthrough-composer` run on the §2 Opus chain: two Opus dispatches per run.
- `code-scanner` and `impl-maintenance` run on §2.1.
- Under `--enforce-model`, each carries the enforced id (MR §10).

MR:575's row gains `skeleton-planner` by name, as it names `claim-reader`, so no reader of the row's *Reader* line sends it to §2.1.

### S3-D19. No regression; versions and coupling

**Deliberate changes, each named:**

- **`/docs-write`**: S3-D12 — unit test 1 and 7, `--next`'s candidates, Q4's flag and edit, the fitness question, the placement test, the brief's two fields. A `missing` unit's run is otherwise unchanged.
- **`/docs-verify`**: the BR extraction (batch 1); the filled slot (S3-D13); Q1's question.
- **`walkthrough-composer`**: S3-D5's mode; `compose` and `extend` unchanged.
- **BL**: `walk-new`'s `captures`, `walk-check`'s `image`; without `captures`, `walk-new`'s output is byte for byte today's.
- **`/docs-audit`, `docs-audit-reviewer`**: `captured` (S3-D10).
- **`/document`, `doc-location-finder`, `docs-style-checker`, `doc-fixer`, `doc-planner`, `claim-reader`**: none.

**Versions (S3-D20).** Under S2's Q4 precedent, each batch is a `docs-workflows` minor, and batch 2 also a `workflows-core` minor, the batch that registers the command there.

**Coupling (batch 2).** A newer `docs-workflows` beside an older `workflows-core`:
- leaves the cost entry pending forever (`cost-emission` §8 does not name the command);
- leaves the namespace map without it;
- leaves `branch-naming` without its slug.

Update both together; the reverse names a command not installed, and is harmless. **The backlog across releases**: `schema_version` 1 throughout; an older `/docs-write` refuses a `captured` unit by name (DW:97). A walkthrough a capture wrote, read by a release before batch 1's, is out of shape at its first `image` key (`capture`, EC:115), so that release's `/docs-verify` refuses its unit, naming the line. Batch 1 ships the shape a release before batch 2 writes it.

### S3-D20. Batches and releases

**One plan in four batches**, each usable and released on its own.

1. **Groundwork.** BR §11 to §13 (S3-D16), `/docs-verify`'s behaviour and stop codes identical; BL's `captures` and `image`, EC §4's key, and the self-test's pins; `/docs-verify`'s filled slot (S3-D13); and, under Q1's recommendation, `/docs-verify`'s composed-steps question, which closes COMPOSED-STEPS-CONSENT.

   *Usable:* `/docs-verify` asks before it writes a composer's steps, and asks nothing for a slot a page already fills; the same `/docs-write`; the verbs batch 2 calls.
2. **The spine: folder mode, `capture.md`.**
   - `captured`, in BF, CM, FG, `/docs-audit` and `docs-audit-reviewer`;
   - `/docs-capture <unit-id> <capture-dir>`: selection, consent and branch;
   - the scans, the export and `skeleton-planner`;
   - the composer's `capture` mode, the reconciliation and the steps question;
   - images under all three policies, and the fitness question;
   - the walkthrough's write, the backlog's move and the `capture` commit (FH §6.3, §6.4, §6.6);
   - `/docs-write` taking a `captured` unit, with Q4;
   - every registration (*Files touched*), the three GIT-G1 edits, the docs and the counts.

   *Usable:* a unit captured from a folder, drafted by `/docs-write` from its walkthrough with its images, and walked by `/docs-verify`.
3. **Interactive mode and `--next`**: the role and environment questions, the walk of the skeleton, the account as each answer comes, *Stop*, and the resume by folder mode (Q2).

   *Usable:* a capture with nothing prepared.
4. **The fallback form**: numbered images and `notes.md`, the composer's proposed alignment, and the question that confirms it.

   *Usable:* a folder without a `capture.md`.

Versions, an *assumption* re-derived at each landing: `docs-workflows` 1.48.0, 1.49.0, 1.50.0 and 1.51.0; `workflows-core` 1.102.0 with batch 2.

## The GIT-G1 edits

All three are truth edits: each sentence becomes false the moment `/docs-capture` ships, and none adds behaviour. They fall under the maintainer's standing OK for DOC-D-G1, plainly false GIT-G1 sentences fixed and named in the pull request. Each is re-derived at batch 2's landing, one command at a time.

1. **WCG:26.**
   - Before: "Consumed by the thirty-seven commands that write into `$SPECS_PATH` — every one of the family's forty except … returns the same thirty-seven: … seven of `docs-workflows`'s nine, …"
   - After: "thirty-eight … the family's forty-one … the same thirty-eight: … eight of `docs-workflows`'s ten, …"
   - The recipe holds because the command body writes `args: "specs-repo-git commit-artifacts` literally (S3-D16).
2. **WCG:32.**
   - Before: "twenty of the thirty-seven callers resolve or run inside an **implementation** repository"; "ten of the thirty-seven also resolve for docs grounding"; "Twenty is all thirty-seven minus the seventeen".
   - After: "twenty-one of the thirty-eight"; "ten of the thirty-eight"; "Twenty-one is all thirty-eight minus the seventeen".
   - The command dispatches `code-scanner` over a clone and exports it, WCG:32's criterion. The "joined" sentence stays, a non-exclusive list.
3. **SRG:330.**
   - Before: "… `/docs-audit`, `/docs-write`, `/docs-verify`, the four logging commands and `/diagnose-session` — runs on …"
   - After: "… `/docs-audit`, `/docs-write`, `/docs-verify`, `/docs-capture`, the four logging commands …"
   - The sentence ends "Those three classes are every caller of this entry point".

**Not joined.** No `require-on-main` caller, register row, `branch-check` caller, handoff producer or branch prefix in `$SPECS_PATH` (P-D2). **PH:648** stands: its exceptions are the backlog runs that read an ARD, and a capture reads none (S3-D2 test 7).

**Left as they stand:** SRG:133, which the command keeps true (S3-D1); SRG:777-787, a no-tail list that claims no completeness; PH:459, the `release-notes.md` register row, whose readers a capture does not join; the `specs-git` skill. WCG grows by about fifteen characters, from 19,531 (`LC_ALL=C.UTF-8 wc -m`). The stash count is `workflows-core`'s, not GIT-G1's.

## Files touched

**New, in `docs-workflows`:**

- `commands/docs-capture.md`;
- `agents/skeleton-planner.md`;
- `docs/commands/docs-capture.md`, which documents the folder convention (S3-D4), and the agent's docs entries.

**Edited, in `docs-workflows`:**

- DV (BR's citations, S3-D13, Q1), DW (S3-D12), WC (S3-D5), BL (S3-D9);
- BR (§11 to §13), UB (§2, §3.3 steps 5 and 7, §4.3's two rows), EC (:7, :114, :119, :147), BF (§3, :102, :104, :116), CM:92, FG:110, FH (§6, the `capture` verb), AUD (the reconciliation, S3-D10), `agents/docs-audit-reviewer.md`;
- ROUTE (its diagram, step 5, :179, :265-266), `docs/workflow.md`, `roles-and-phases.md`, `README.md`, `docs/commands/docs-write.md`, `docs/commands/docs-verify.md`, `docs/reference/agents.md`, `docs-backlog.md`, `docs-evidence.md`, `references.md`, `model-routing.md`;
- `CHANGELOG.md`, `plugin.json`, and the marketplace description, replaced within its budget.

**Edited, in `workflows-core`:**

- `cost-emission` (§7's row; §8's rung, :606 and :621); `feedback-emission` §2 (:129);
- `branch-naming` (:7, §2.4 :125, §3 :169, `docs-capture-<id>`); `next-phase-offer`'s not-pipeline paragraph (:510) and its generated part;
- `escalation-rules` and its parts: "Eight stash choices" (:377) becomes nine, and the *Repo missing*, *Dirty tree* and *Refresh blocked* sentences that name the backlog runs (:367, :379, :385, :419, :463, :466);
- `read-only-repos` (:5); `followup-emission` (:9); `components` (:14); `code-scanner`'s caller line (CS:9);
- `model-routing/classification` §9.2 (:575);
- `specs-repo-git` :330 (GIT-G1 edit 3);
- `scripts/command-namespaces.json`, `docs/family-map.md` (a node and its edges), the docs pages that list the backlog runs, `CHANGELOG.md` and `plugin.json`.

**The instruction tier:**

- `CLAUDE.md`:37's counts — ten commands, fourteen subagents, by `ls`, re-derived; its table row for BKR names the new map file (below); and the `docs-grounding.md` row's "26 command files … fifteen that resolve none" (CLAUDE.md:102), each count re-derived. `CLAUDE.md` is 35,918 characters of its 36,000 warning (`LC_ALL=C.UTF-8 wc -m`): the row's addition, about 35 characters, fits, and is measured at landing.
- **BKR is 19,820 characters of its 20,000 warning**, so it cannot take a fourth map line. The three backlog runs' map lines and their four agents' caller lines move to a new **`.claude/rules/docs-workflows-backlog-map.md`**, sharing DWR's `paths:`, and BKR keeps the invariants, gaining `/docs-capture`'s: a unit moves to `captured` only in the commit holding its walkthrough and images; the walkthrough is written by `walk-new` alone; no agent reads an image. DWR's :13 and :31, which say where those lines live, name the new file.
- DWR (:19's agents, :27's pages); `docs-grounding.md` (`paths:` and the reason a backlog run resolves no grounding); `workflows-core.md` (:52's `code-scanner` callers, the run-flags recipe count); `workflows-core-model-routing.md` (:30, "eight of `docs-workflows`'s nine" becoming nine of ten); WCG (:26, :32); `plugin-updates-coupling.md`, a bullet.

**`docs/superpowers/`:** TF, the feature-gaps review, `to-test-on-real-project.md`.

**The sweep.** It runs by subject over refinement 4's scope, counted before and after (`.claude/rules/claim-sweep.md`). The subjects:

- who writes `captured`, and which edges have a writer;
- who composes or writes a walkthrough, and who writes `captures:`;
- who places an image, and who asks the fitness question;
- what `/docs-write` drafts from, and which statuses it takes;
- what stays manual on the route;
- which command dispatches each agent;
- which commands consume each shared reference, BR above all;
- the counts.

The exclusivity probe adds "once it ships", "Spec 2's", "a later spec", "the five", "a sixth", "no such command", "by hand", "one caller" and "never proposes".

## Risks

- **A wrong skeleton.** A route the code shows but the product hides is walked and answered `not done`, and costs the person a question. The reconciliation names it.
- **A steered composer.** It can write steps the account does not say. The person reads each in the steps question (S2-D11's residual).
- **Images committed before a page references them.** A captured unit never drafted leaves its images in the content tree. *Assumption*: no build the scaffold writes fails on an image no page references; measured at batch 2.
- **An image in git cannot be deleted** without rewriting history (FAM:564). The fitness question is a person's look, not a scan, and an SVG can carry script (S2's *Risks*).
- **A captured page's marker** names code and specifications as its source (Q3).
- **Public images and several content roots.** `<images.root>` may lie under another content root than the page's, as for `/docs-verify` (DV:893); this design inherits that case and does not widen it.
- **The walk directory lives in the session's scratch**, which a reboot or a cleanup can clear, taking an interactive account with it. The report says to copy it out before ending the session (Q2).
- **The interactive walk's length**: one question per skeleton step. The folder mode is the route for a long process.
- **Batch 1 edits a shipped command.** DV's fixtures and the self-test are the check.
- **`/docs-write`'s read changes for `missing` units too** (Q4).

## The to-fix, roadmap and feature-gaps updates

**TF:**

- **COMPOSED-STEPS-CONSENT** closes under Q1's recommendation (batch 1).
- **DW-EDIT-FROM** closes under Q4's recommendation (batch 2).
- **STEP-RETARGET** and **UNWALKABLE-CLAIMS** stay open, their entries naming `/docs-capture` among their owners: a capture writes each step with its current name, and an account line no step expresses is reported.
- New: **CAPTURE-STALE** — a captured unit whose process changes before it is drafted has no way back to `missing` but a hand edit, until the drift track's `stale → captured`.
- Each batch adds what its review leaves.

**The feature-gaps review.** The DOC-D-G1 heading and row gain sub-project 3's design, then each batch's versions.

**`to-test-on-real-project.md`** gains three checks: a folder capture drafted and verified (batch 2); an interactive capture stopped, then resumed from its folder (batch 3); a fallback folder whose alignment is corrected by a cancel and a `capture.md` (batch 4).

**Roadmap.** No roadmap file carries this family.

## What is left to the builder

- **Wording:** the `DOCS_CAPTURE_*` lines; the question texts around the fixed arrays; the rendering of a confirmed step as an account line.
- **The agents:** `skeleton-planner`'s schemas and its return test; the composer's `capture`-mode handoff, and how its Method reads an account's line that holds two actions.
- **BL:** the JSON of `captures`; `IMAGE_PATH`'s exact pattern; EC §4's paragraph; the self-test's captured example.
- **The folder program:** the grammar of a `capture.md` item and of a reference; the folder-name class's length; what an image referenced by an item no step covers follows.
- **The reconciliation:** its label normalisation, and its output for a tutorial.
- **BR:** §11 to §13's layout and parameters.

**Fixtures, as traced runs.**
- *Selection:* a `captured` unit refused, a unit naming a walkthrough refused, a walkthrough already at the fixed-id path, a `--next` beside an open draft branch cut before the capture (Q4), an engineering unit refused.
- *Folder:* a `capture.md` with three items and two images, to `captured`; a reference naming no listed file; a link in the folder; a folder inside `<top>`; an image above `max_bytes`; a `.mp4`; a profile with no `images` block.
- *Images:* `object-store` URLs typed, one outside its prefix; an internal unit under two content roots; an image over a tracked file; the fitness *Cancel*, nothing written.
- *Ends:* the steps question's *Cancel*; a composer return naming a label the account does not; a refused commit, the walkthrough under `unfinished/`.
- *Interactive:* a `differs` by renamed control; a `not done`; *There was more*; *Stop*, then the folder run on its directory.
- *Downstream:* `/docs-write` on the captured unit, a scanner return naming a control otherwise, marked; `/docs-verify` on the drafted page, the capture's slot not asked; `/docs-audit --refresh` with the draft's move lost, landing on `drafted`.
- *Fallback:* an alignment proposed and confirmed.

## Questions for the maintainer

1. **A question before composed steps are written (COMPOSED-STEPS-CONSENT).** A composer's steps are shown, not offered, in `/docs-verify` (DV:597; TF:317-321), and the same agent writes this command's walkthrough.

   **Recommended: one rule for both commands.** `/docs-capture` asks S3-D7's steps question before any write. `/docs-verify` gains TF:319's question after *The walk* step 3's showing — `["Write these steps and walk (Recommended)", "Cancel"]`, naming the prepare under `--prepare` — in batch 1, which closes the to-fix entry. The cost: one more question in each run that writes steps, and a change to S2-D3, which gave none.

   **Alternatives:**
   - The question in `/docs-capture` alone. The cost: two commands writing one agent's steps under two rules, and the to-fix entry stays open.
   - No question in either, as S2-D3 has it. The cost: here the walkthrough is the page's source, so a steered composer's step reaches a drafted page with no decision behind it.
2. **Where the account and the reconciliation live, and what an unfinished capture keeps.**

   **Recommended:**
   - The account stands in the run's walk directory, written as each answer comes.
   - The reconciliation is in the report and the printed pull-request draft.
   - Only the walkthrough, its images and the backlog's move are committed.
   - An unfinished capture commits nothing: its walk directory is kept and named, and `/docs-capture <id> '<walk dir>'` resumes it as a folder run.

   This keeps unjudged screenshots out of history (S3-D11) and the walkthrough the process as performed (S3-D9). The cost: an account lost with the session's scratch, and a difference that lives in no file of the repository once the pull request is merged.

   **Alternatives:**
   - A committed capture record, `.dev-workflows/captures/<id>.md`, holding the account and the reconciliation, with a `record` commit for an unfinished capture. It is durable across sessions and machines and reviewable in the pull request. The cost: a new tracked artifact outside EC §4's frozen format, with its own FH paths and ignore rules, and the person's raw words in history.
   - The skeleton's steps written with the answers as results, using the shipped `walk-record`. No new composer mode. The cost: a walkthrough `/docs-verify` can never verify where a step was not done, stale where one differed (S3-D9), and nothing for a folder capture.
3. **The page-level marker on a page drafted from a capture.** Every backlog run's page opens with "this page was drafted from the product's code and specifications and has not been checked against the product itself" (EC:63), held byte for byte by BR §10's programs, DV's marker program and BL's self-test (BKR:28). A captured page was drafted from a person's recorded walk as well as from code.

   **Recommended: keep the one marker, its words as they stand.** What the marker asserts is that the page's claims have not been verified, and a captured page's have not: the capture's walk is not verification (P-D11), and the prose `doc-writer` wrote from it has not been checked. The page is still drafted from code too (S3-D12). The cost: on a captured page the marker leaves out the capture, so a reader learns less than happened.

   **Alternatives:**
   - A second marker for a captured page, naming the recorded walk. The cost: each program that reads the marker — BR §10's two and DV's marker program — accepts two, the self-test pins both, and `/docs-verify` tells which a page should carry.
   - One marker, reworded for every page from now on. The cost: every page already drafted carries the old words, so each program accepts both forms, as the second marker's do.
4. **`/docs-write`'s unmerged-branch read and its edit.** Without `--own-moves`, a `captured` candidate is passed over wherever another unmerged branch cut before the capture holds it as `missing` (S3-D12). DW-EDIT-FROM (TF) recorded both flags for `/docs-write` "until a run meets it", and this command makes that ordinary.

   **Recommended:** `--own-moves` on the read, for every candidate, and `--from <the status Phase 0 read>` on Phase 9's edit, closing DW-EDIT-FROM. Since `docs-workflows` 1.44.3, `moved` names the base where it moved a unit (TF, DW-EDIT-FROM's *What would fix it*), so the flag drops only a pass-over the base already gives. The cost: a change to how `/docs-write` chooses a `missing` unit, where the base cannot be read; that case is already disclosed in the consent (DW:150).

   **Alternative:** `--own-moves` for `captured` candidates alone — a second `moved` call — and no `--from`. `/docs-write` is unchanged for `missing` units. The cost: two reads with two rules over one backlog, and DW-EDIT-FROM stays open.
