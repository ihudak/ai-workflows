# Getting started

This page takes you from zero to your first successful run — install the plugin, set the environment variables it reads, and run [`/document`](commands/document.md) end to end. If the project you want to document has no documentation repository at all, start with [Your first run on a project with no docs](#your-first-run-on-a-project-with-no-docs) instead, and follow [The documentation route](docs-workflow.md) from there. Once you have done this once, [Workflow overview](workflow.md) shows how the ten commands fit together, and [Roles and phases](roles-and-phases.md) says which role runs each of them.

## Install

### 1. Add this marketplace to Claude Code (once)

```bash
claude plugin marketplace add ihudak/ai-workflows
```

### 2. Install the plugin

```bash
claude plugin install docs-workflows@shipwright
```

Two other plugins arrive with it, because they are **declared dependencies** rather than suggestions. `workflows-core` carries the shared reference corpus every command here loads at runtime — an unsatisfied dependency disables the plugin instead of letting it half-run, which is the intended behaviour: there is no degraded mode to fall back to. `prose-style` is the complementary semantic prose pass the style check runs alongside a repo's own linter, and the fallback linter when a repository configures none.

**What you do not need.** The two companion pipeline plugins, `product-workflows` and `dev-workflows`, are not dependencies in either direction. `/document` and [`/release-notes`](commands/release-notes.md) read a folder in a specs tree; whether the plugin that authored that folder is installed on *your* machine makes no difference. Install `product-workflows` if you also author ideas, PRDs, ARDs, specifications and Epics, and `dev-workflows` if you also design and implement.

**What you also need, and it is not a plugin.** Claude Code itself — no other agent runs these plugins — with a session started on Opus 5.5 or later, on macOS, Linux or WSL2 rather than native Windows, and `git`, `bash` 5 and `python3` 3.11 on your `PATH`, plus `jq` for the status line and `/workflows-core:diagnose-session`; the repo-root [Prerequisites](https://github.com/ihudak/ai-workflows#prerequisites) give each one's minimum version and the reason for it. A prose linter helps but is not required — `vale`, a repo lint script, `markdownlint` or `remark` are all detected if present, and `prose-style` covers the run when none of them is. Because `prose-style` arrives as a declared dependency, a repository with no linter of its own is still style-checked rather than waved through; what a missing `vale` costs you is its lexical pass — the one your CI runs on your pull request, where your CI runs Vale — which is why, before it writes anything, `/document` checks that every tool the repository's profile, configuration and documented prerequisites call for is installed, and names `vale` there when it is missing. **[`/docs-init`](commands/docs-init.md) is the exception, and needs `vale` outright** — together with `git`, `python3` and `pip` (or `uv`), and `mkdocs` — because the repository it scaffolds lints with Vale both in its own verification phase and in its CI workflow; its preflight reports any of them missing before a single file is written. **[`/docs-serve`](commands/docs-serve.md) needs `curl` and `bash`**, and off Linux `lsof` and `ps` too, both of which macOS ships; on Linux it reads which process holds a port from `/proc`, so a Linux container that ships neither `lsof` nor `ps` — even one that drops root before you could install them — runs it as it is, given `curl` and `bash`.

## Update

```bash
claude plugin marketplace update shipwright
claude plugin update docs-workflows@shipwright
claude plugin update workflows-core@shipwright
claude plugin update prose-style@shipwright
```

**Both kinds of step are needed, and the `plugin update` lines are the ones that change what runs.** `marketplace update` refreshes the catalogue — what the marketplace advertises — while an already-installed plugin stays at the version you installed. `claude plugin update` upgrades it, and **requires restarting Claude Code to apply.** The interactive `/plugins` interface does the same with a picker. The first line alone is not enough, and the symptom is quiet — `claude plugins list` keeps reporting the old version while the catalogue advertises the new one. **Update `workflows-core` with it**: every command here loads the shared references, and the loader that serves them, from that plugin at runtime, and recent releases of the two are made to be installed together — a newer `docs-workflows` beside an older `workflows-core` asks its loader for parts of a reference it cannot serve, or follows a rule that loader's copy does not carry. **Update `prose-style` with it too**: `prose-style` 0.4.0 or later is what applies the specs repository's house-style rules to `/release-notes`' draft, and beside an older one that command records its style check `DEGRADED` and says to update `prose-style`.

## What you set on your machine

This plugin reads four environment variables. None is required for a direct-mode `/document` edit, for [`/docs-profile`](commands/docs-profile.md), or for `/docs-init`; a keyed run wants the first. The rest are optional, and each behaves differently when it is missing. `REPOS_PATH` falls back to `/workspace`; where no entry of it exists, a keyed `/document`, and `/release-notes` with diff grounding on, ask you to set it, go on without the repositories, or cancel. `DOCS_PATH` falls back to `/workspace/docs`. `GIT_USER_INITIALS` fills the name-or-initials part of a branch name where a repository's convention has one, and the whole branch prefix where the repository documents no convention at all; unset, with neither `git config user.initials` nor the repository's existing branch names to supply an identifier, a run that creates a branch asks you for a prefix or your initials before it creates it; and where your specs repository's default branch takes no push from the plugin, so its session files go to a branch named after you, a run with no identifier commits none of them, its `Specs repo:` line naming the variable to set. [Environment](reference/environment.md) has the exact resolution order and failure behaviour for each.

### `SPECS_PATH`

The shared, team-visible repository holding the Product Requirements Document folder a keyed run reads, and the one place a run commits its own session bookkeeping. Set it to the root of your dedicated specs clone, the directory that holds `specifications/`, never to `specifications/` itself: a keyed run against the latter stops and names the value to set instead ([Environment](reference/environment.md)). Without it, neither `/document` nor `/release-notes` has anything to resolve a key against, and each stops on a key address, naming the variable and offering to set it or cancel; given an `@<path>` address instead, `/release-notes` runs on and falls back to attributing its cost to the PM's early phase.

### `REPOS_PATH`

Where your code clones live — one directory, or a colon-separated list of them. It defaults to `/workspace`, so most readers never set it. A keyed `/document` run resolves each repository its implementation record and commit scan name to a local clone under here, matched by `git remote get-url origin` slug and **never by directory name**, so a clone renamed on disk is still found as long as its `origin` remote is intact.

### `DOCS_PATH`

Where your product documentation's clone lives, defaulting to `/workspace/docs`. `/document` prefers it as a docs-repo discovery hint when your current working directory carries no documentation signals — in a container the docs clone is usually mounted right here, which makes this the common fast path — and `/docs-init` scaffolds a new documentation repository here when nothing is there yet. `/release-notes` reads the same variable for optional grounding against what is already published, and **as a grounding root it is read-only**, as it is where `/release-notes`, with diff grounding on, takes the same root as the documentation root of its commit scan, `--no-docs` or not: those are the uses in which nothing writes into it. Writing into the docs repository it points at is a different role, not a contradiction.

### `GIT_USER_INITIALS`

Your branch identifier, used by every run that creates a branch in a documentation repository — `/document` in keyed mode, `/docs-profile`, `/docs-init`, a standalone [`/docs-brand`](commands/docs-brand.md), and [`/docs-write`](commands/docs-write.md), [`/docs-capture`](commands/docs-capture.md) and [`/docs-verify`](commands/docs-verify.md) where each cuts one. Branch naming is repo-rule-first: each reads the target repo's own documented convention and follows it as written, and this variable fills a name-or-initials segment where the convention asks for one. Where a repository documents no convention — one `/docs-init` has just created, for one — the fallback prefix and this variable are the whole of it.

### Claude Code's skill-listing budget

**Set this once, in `~/.claude/settings.json`, whichever plugins you install.** Claude Code shows the model one list of every installed plugin's skills and model-invocable commands, and gives that list 1% of the context window — 8,000 characters in a 200K-token session, and in every subagent on a 200K model. Past that it shortens every description in the list, and the model can no longer tell which skill fits a task. This marketplace's commands are nearly all typed-only and take no room in the list — the few another command runs for you, such as `/prd-ground`, do — and its skills do too, and so does every other plugin, Claude Code's own skills and your personal ones: every plugin of the `shipwright` marketplace, installed together, takes about 4,300 characters. Add this top-level key to the settings file:

```json
"skillListingBudgetFraction": 0.025
```

That gives 20,000 characters at 200K and 100,000 at 1M; a session pays only for what is listed, never for the budget, and the change applies from the next session. **Check that it is enough**: start one session with `claude --debug`, then search `~/.claude/debug/latest` for `Skill listing over budget: <N> skills, <X> chars > <Y> budget`. If that line is there, the list still overflows: set the fraction to at least X ÷ 800,000 (for X = 32,000, `0.04`), or turn off skills you do not use with `/skills`. The `SLASH_COMMAND_TOOL_CHAR_BUDGET` environment variable sets a fixed number of characters instead, and overrides the setting.

## Install the status line

**Worth doing before your first real run.** The command that installs it ships in the companion `workflows-core` plugin rather than this one, so its form is qualified:

```
/workflows-core:statusline
```

It puts a multi-line status line at the bottom of your terminal — session identity, git state, context usage, running cost, tokens and rate limits — so you can watch a long command spend while it runs. Given `jq`, it also enables the **status-line cross-check**: the eight commands of this plugin that write a cost entry gain it, so each cost entry then carries Claude Code's own figure for the run beside the one computed from the bundled price table, and a gap between the two over a window with no compaction says the price table needs refreshing. Skip it and you still get a cost report, with nothing to check it against; even with it, a session's first cost phase has no baseline yet and leaves the second figure out. See [Session cost](reference/session-cost.md) for what an entry holds; the companion plugin's Session cost page describes the cross-check in full. The command is idempotent, backs up anything it would overwrite, and changes no command's behaviour.

Claude Code ships its own built-in `/statusline` command, so typing the bare form reaches that instead of the companion plugin's — always use the qualified `/workflows-core:statusline`.

## Where to run it

Run the plugin in an AI container — strongly recommended: a command run there can reach only what you mount into it and the network you allow.

The plugin runs commands a docs repository declares, with your permissions: `/docs-serve` starts the dev server its profile names and, with `--build`, its build; `/document` runs the prose linter the repository configures; `/docs-write` and `/docs-verify` run the profile's build and lint commands, each shown to you verbatim before it runs, and the repository's own linter. Its agents treat what they read in a repository — its `CLAUDE.md` included — as data that never adds a task or changes a verdict, and report text that tries to steer them, but a declared command is a value that rule lets through on purpose: serving or linting the docs is the task. On your own host, point the plugin only at repositories you would build yourself.

## Your first run on a project with no docs

If there is no documentation repository yet, `/docs-init` makes one:

```
/docs-workflows:docs-init /workspace/docs
```

**Type the command.** A typed-only command (`disable-model-invocation: true`) stays out of the list of skills the model picks from, which keeps that list inside Claude Code's budget, so asking in prose does not start it. Every command in this plugin is typed-only except `/docs-profile` and `/docs-brand`, which `/document` and `/docs-init` run for you through the Skill tool and which must therefore stay where the model can reach them.

`/docs-init` resolves the target (and refuses outright if that directory already looks like a documentation repository — pointing you at `/docs-profile` instead, which is the command for one that already exists), offers to `git init` an empty or absent directory outside every git work tree (a target below a work tree's top level, existing or not, stops the run), confirms which code repositories the portal will document, branches, then writes the page skeleton, both build configs, `.vale.ini` with a project vocabulary seeded with the product name and the few technical words the scaffold's own pages use (so the scaffold passes its own lint gate, locally and in CI alike), a CI workflow carrying the visibility gates, and `.dev-workflows/docs-profile.yml`. It runs `/docs-brand --inline` to pick up a logo and colours from the product's own code, verifies that both builds and the linter actually work, gates the whole diff on an Opus review, and leaves it on a branch with a drafted pull request. It never pushes and never merges.

Then `/docs-workflows:docs-serve` serves the result and reports a URL you can open in your browser — it opens nothing itself — and [`/docs-workflows:docs-audit`](commands/docs-audit.md) then finds what the portal is still missing and writes a prioritised backlog of it. From there, [The documentation route](docs-workflow.md) is the procedure that turns that backlog into pages — [`/docs-write`](commands/docs-write.md) drafts each unit's page, `/docs-capture` records a how-to or a tutorial as you performed it, from a folder you prepared, before its page is drafted, `/docs-verify` verifies a drafted one, walking a user page with you or reading an engineering page's claims in the code, and the route says which of its other steps a command runs and which you do by hand. Skip straight to the next section if your documentation repository already exists.

## Your first run

Start with `/docs-profile`, once per documentation repository:

```
/docs-workflows:docs-profile ~/repos/your-docs
```

It scans the repository, proposes a `.dev-workflows/docs-profile.yml` and complementary `CLAUDE.md` guidance, and leaves both on a branch with a drafted pull-request message. It never pushes or auto-merges. Skip this step and `/document` still runs — it falls back to a bundled default profile, or offers to profile the repository inline.

Then document a feature from its PRD:

```
/docs-workflows:document ACME-77
```

Here is what to expect. The run resolves the docs repository and its profile, reads the resolved PRD folder, resolves the repositories its implementation record and commit scan name to local clones, summarises their diffs in parallel, finds where each page belongs, plans the documentation, writes it, runs the style check, and gates the result on an Opus review before finishing on a branch with a copy-paste pull-request draft — unless you chose no branch at the plan, which leaves the pages uncommitted. Where nothing shows the feature built — no `/implement` block in its implementation record, and no commit the commit scan finds for its key — the run asks, once the docs repository is resolved, whether to stop and implement it first or document from the PRD alone ([the nothing-built question](commands/document.md#the-nothing-built-question)). For a one-off typo fix, pass a file or a description instead of a key — `/docs-workflows:document @note.md` — and the run takes the much shorter direct-mode path.

From here, [Workflow overview](workflow.md) shows where `/release-notes` fits, and the [documentation index](README.md) links every command page and inventory.
