# /docs-profile

Scans a documentation repository and writes or refreshes its machine-readable `.dev-workflows/docs-profile.yml` plus complementary CLAUDE.md guidance, as a reviewable PR.

## Who runs it

`/docs-profile` runs outside the role pipeline — no role, no cost-attribution phase (the shared cost rules give it no attribution row, and name it only as a command that emits no cost entry). [Workflow overview](../workflow.md) draws it outside the documentation spine, as the setup utility `/document` reads the output of. It is also one of the two commands here that emit no cost entry, with [`/docs-serve`](docs-serve.md). It does run the shared model-routing classification, though, and classifies itself `SIGNIFICANT`, since a wrong profile steers every later [`/document`](document.md) run.

## Synopsis

```
/docs-profile [<repo-path>] [--inline] [--enforce-model=<model>]
```

`--inline` is stripped from the arguments before the remaining token is read as the optional docs-repo path (Phase 0). `--inline` is the flag `/document` (keyed mode) passes when it invokes this flow itself, from its own Phase 0 — it skips the branch-name prompt in favour of a deterministic branch name, and, instead of drafting a pull request and reporting, hands `/document` the branch and commit it made, any stash record, and the fixed-port and dev-server command defect lists its own report would carry (below); `/document` drafts the single pull request and shows you those lists. Where a branch of that name is already there, left by an earlier inline run that stopped after profiling, it stops with `DOCS_PROFILE_BOOTSTRAP_BRANCH_EXISTS`, naming the branch, its base and where it forked, rather than switch onto it — at once, before it scans the repository or asks anything; delete or merge that branch, then re-run.

Only one of the three run flags applies to a **standalone** run: `--enforce-model=<model>` (or `WORKFLOWS_ENFORCE_MODEL`) pins both the Phase 2 detection dispatch and the Phase 3 synthesis dispatch to one model, bypassing the Sonnet-detection / Opus-synthesis split described below. `--skip-costs` and `--skip-feedback` do not apply — this command emits no cost entry and dispatches no `impl-maintenance` — so either, given explicitly, is reported ignored rather than acted on. **`--inline` never re-strips these from its own arguments**: `/document` (keyed mode) Phase 0 constructs that run's whole argument list itself (the resolved docs-repo directory and `--inline`), which never carries a run-flag token, so this run instead inherits the flag settings `/document` already resolved at its own Mode detection — its enforced model, where set, reaches this run's Phase 2 detection and Phase 3 synthesis dispatches the same way.

## How it runs

A dotted edge is a stop, a Cancel, or a refresh that writes nothing. The run has no emitter tail: it records no cost entry and dispatches no maintenance agent.

```mermaid
flowchart TD
    p0["Phase 0 — Resolve and validate: the docs repo and its rung, a writable git work tree"]
    p0 -.->|"NOT_A_GIT_WORKTREE, REPO_NOT_WRITEABLE, or DOCS_PROFILE_BOOTSTRAP_BRANCH_EXISTS under --inline"| halt["Stop and report — nothing written"]
    p0 -.->|"standalone: RUN_FLAGS_BAD_MODEL or RUN_FLAGS_MODEL_UNAVAILABLE, or Cancel at the repository question"| halt
    p0 --> d0{"A docs-repo signal in the repo or at its top level?"}
    d0 -.->|"none — Cancel at Profile it anyway?"| halt
    d0 -->|"yes, or Proceed"| p1["Phase 1 — Model routing: SIGNIFICANT"]
    p1 --> p2["Phase 2 — Detect: a read-only general-purpose agent @Sonnet"]
    p2 --> p3["Phase 3 — Synthesize the draft profile: a general-purpose agent @Opus"]
    p3 --> p4["Phase 4 — Confirm and fill gaps, and on a refresh a field-level diff against the existing profile"]
    p4 --> d4{"Anything to write?"}
    d4 -->|"a new profile, or Apply the diff"| p5["Phase 5 — Write as a reviewable PR: branch, profile and CLAUDE.md additions, format, commit, and the PR draft on a standalone run — never pushed"]
    d4 -.->|"Keep existing, write nothing — or the diff lists no change"| mode{"Standalone or --inline?"}
    p5 -.->|"standalone: Cancel at the dirty-tree question or at the question after a failed pull, or a switch git refuses"| halt
    p5 -.->|"--inline: the same Cancel — /document stops, naming any stash and the branch to go back to"| ret
    p5 --> mode
    mode -->|"standalone"| p6["Phase 6 — Final report"]
    mode -->|"--inline, from /document"| ret["Back to /document, which reports — the branch and commit where Phase 5 made one, any stash record, the fixed-port and command-defect lists"]
```

## What it needs

- **A docs repository** — resolved by the same signal-positive ladder `/docs-workflows:docs-serve`, [`/docs-workflows:docs-brand`](docs-brand.md), [`/docs-workflows:docs-audit`](docs-audit.md), [`/docs-workflows:docs-write`](docs-write.md), [`/docs-workflows:docs-capture`](docs-capture.md) and [`/docs-workflows:docs-verify`](docs-verify.md) use: the given path, else the working directory when it carries a docs signal, else `$DOCS_PATH` when it carries one, else a search under `$REPOS_PATH` — which counts only a directory holding a `.git` of its own — else a question — each conditional rung tested against a docs-repo signal; the first rung takes an explicit path as given, with no signal test. It must additionally be a writeable git work tree; not a work tree, or not writeable, stops with a named error. The profile is read and written at that work tree's top level — its one home, where every path it records is rooted and every command it records runs — even where the resolved path is a site below it. A resolved target that still carries zero signals — reachable only through that first, untested rung, or through the resolver's own generic question — is not refused: this command asks its own, narrower question, specifically whether to profile it anyway, since a repo the resolver would never have found on its own is exactly the case `/docs-profile` still needs to serve.
- Nothing from `$SPECS_PATH` — the scan and the write both happen inside the target repo itself, and this command runs no specs-preflight and no `commit-artifacts` step.
- **`$GIT_USER_INITIALS`** (optional) — used in standalone mode's branch-naming ladder, both to fill an identity placeholder in a convention the repo already documents, and as the fallback prefix when the repo documents no convention at all.

## What it produces

A two-stage read: a Sonnet-tier detection pass (mechanical repo scanning — package scripts, templating tokens, content/snippet roots, branch-naming and internal-link conventions, image policy, prerequisites, announcement pages), then an Opus-tier synthesis that turns the detection report into a draft `docs-profile.yml` conforming to the profile schema (listed on the [References](../reference/references.md) page). After you fill any gap the synthesis flagged, it writes `<repo-root>/.dev-workflows/docs-profile.yml` plus minimal CLAUDE.md additions on a new branch, as one commit, then drafts a copy-paste-ready PR title and body. **It never pushes, and never opens the PR itself** — you push the branch and open the PR yourself. An existing profile is refreshed, never silently overwritten: a field-level diff is shown and confirmed before any change is applied. Declining it with **Keep existing, write nothing** ends the run there, with no branch, no stash and no commit, and a report saying the profile was kept; run inline from `/document`, it hands the existing profile back instead, and `/document` proceeds with it. A refresh whose diff lists no change ends the same way without asking, and reports the profile up to date. A refresh proposes a change only where the scan detected a value — or where the existing value is one the schema no longer accepts, below — and it never deletes a field because the scan found nothing for it. Every field it detected nothing for is kept as it stands and listed as kept — on a profile [`/docs-init`](docs-init.md) wrote, that includes `builds[]`, `generator` and the dev servers, and the `images` block where the scan finds no image policy — so a refresh never degrades a profile its scan cannot fully read. **`documentation_paths` is yours**: it names documentation the profile's other fields do not locate — navigation data, data files a site generator renders, code samples — so that the commit scan of `/document` and [`/release-notes`](release-notes.md) takes a commit touching only those paths as documentation, never as built work. Nothing this command detects says where those paths are, and it guesses at none, so it never writes the field; set it by hand, and a refresh keeps it as you wrote it. Where a [`/document`](document.md) run's own commit touches a path outside the documentation the scan knows, that run names the path and this field. The image policy is a detected field like any other, proposed through the diff; and a profile written before `images.policy` became a three-value enum, whose policy is still a free-text sentence, has it listed in the diff as non-conforming and replaced — asked for where the scan found none — never carried forward into a file that has to conform.

A dev server's `command` gets the `{port}` token only where the detected command already names that server's port as a literal number, which the token then replaces. The token is how [`/docs-serve`](docs-serve.md) serves on a port other than the configured one. Where the port lives inside a script instead, as in `pnpm cloud:start`, the command is written as detected, and the report lists it as **fixed-port**: `/docs-serve` cannot fall forward from a collision on it, and `--port` cannot move it. This command never invents a flag or an argument-forwarding form to pass the port through. Whether a tool accepts one depends on the tool, and the schema's field rule shows how to add the token by hand where it does. A token you add by hand survives a refresh, whether it stands in place of a port the command already names or in arguments you forward after the detected command, as in `pnpm docs:start -- --port {port}` where the scan finds `pnpm docs:start`: the refresh treats either as the command it detected, keeps yours, and lists it in the diff as kept. A command you rewrote in any other way is compared as written, so the diff proposes the detected form in its place — shown, never applied unconfirmed.

The report also lists the dev-server commands that break the schema's field rules in the ways it checks — one that binds only the loopback; one that detaches its server, `astro dev` without `ASTRO_DEV_BACKGROUND` set and `astro preview` without `ASTRO_PREVIEW_BACKGROUND` among them, since Astro 7 detaches its dev server wherever it detects an agent, and Astro 7.2 its preview server; and a VitePress or Astro command that moves off a busy port instead of failing, as VitePress does without `--strictPort` and Astro does without `vite.server.strictPort` in its configuration, its command line having no such flag — each with the rule it breaks and how to fix it. VitePress and Astro are the two tools whose pinning it checks: whether a command running another tool moves off a busy port, and what would pin it, is that tool's own behaviour, which the command has no verified form to judge, so the report neither lists nor clears such a command. It fixes none of them itself: which flag or setting a tool takes is the tool's business, so the command stays as detected and you edit it, or the tool's configuration, by hand.

## Gates

No reviewer agent, and no Opus review gate in the code-review sense — every checkpoint here is a user confirmation rather than an automated review: whether to proceed at all when no docs-repo signal is detected (Phase 0), each field the synthesis flagged as unconfirmed plus a field-level diff before overwriting an existing profile (Phase 4), and the branch name and a dirty working tree before anything is written (Phase 5). Nothing downstream re-reviews the profile once written.

**A Cancel at the dirty-tree question writes nothing and commits nothing.** Where the pull that brings the default branch up to date fails and this run rewrote an existing profile without the user part, the run first compares that profile with the remote's copy: where a teammate committed the same rewrite, git refused the pull only because the file is changed in your checkout, so the run stages it and pulls once more, and where that pull succeeds it goes on, asking nothing; where the remote changed the profile otherwise, the question below says the rewritten profile may be what stopped the pull, and recommends none of its choices. Where the pull fails, the run asks what to do, giving the pull's exit status as the reason — never git's own message, which can quote the remote's URL with a credential in it: the dirty-tree question's choices where something in your checkout is uncommitted, and otherwise only to go on from the default branch as it stands or to cancel, since there is nothing to stash. Where your local default branch holds commits the remote's copy, as last fetched, does not — whether the two have diverged or the pull failed before it could fetch — the question says how many, since the profile's branch and its pull request would carry them, and recommends none of its choices. By then the run has already switched the repository to that branch: a Cancel there leaves it on the default branch, and the run names the branch you were on, where that is another one, and the command that switches back — or, where the name of the branch you were on holds characters the plugin will not write into a command, its commit and a `switch --detach` to it, never the name. Where git refuses the switch to the default branch itself — an uncommitted file it would overwrite, say — nothing has moved, and the run stops as that first Cancel does, quoting git's message, which names the files in the way. A stash you chose is never applied, and is named with the commands that restore it. A standalone run says all of this in its report; run inline, it hands it back to [`/document`](document.md), which stops with `PROFILE_REQUIRED` and says it there.

## Example

```
/docs-workflows:docs-profile ~/repos/example-docs
```

Detects its content roots, drafts `spaces[]` and `dev_servers` from the Sonnet-tier scan, synthesises the full profile on Opus, asks about any field the synthesis flagged as unconfirmed, writes `.dev-workflows/docs-profile.yml` plus CLAUDE.md additions on a new branch, commits, and prints the branch name and a drafted PR title/body for you to push.

## See also

- [`/document`](document.md) — keyed mode's Phase 0 consumes this profile, and can invoke this command inline (`--inline`) when none exists yet.
- The model-routing `classification` reference (shipped in `workflows-core`, listed on its References page) — the `SIGNIFICANT` classification and the Sonnet-detection / Opus-synthesis model split this command applies.
- [Workflow overview](../workflow.md) — where this command sits among the setup utilities.
