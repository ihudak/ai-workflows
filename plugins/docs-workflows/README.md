# docs-workflows

Ten slash commands for a product's documentation and release notes: `/docs-init` scaffolds a documentation repository for a project that has none — one that builds, serves, lints and carries a profile — `/docs-audit` enumerates what documentation that product is missing, into a coverage grid and a prioritised backlog, `/docs-write` drafts the page for a unit of that backlog and commits it with the unit's move to `drafted`, [`/docs-capture`](docs/commands/docs-capture.md) records a missing how-to or tutorial unit as a person performed it, from a folder they prepared, and commits its walkthrough with the unit's move to `captured`, `/docs-verify` walks a drafted user page with you or reads an engineering page's claims in the code and commits the page with the unit's move to `verified`, `/document` synthesises product documentation from a resolved PRD's implementation diffs (or makes a one-shot prose edit in direct mode), `/docs-profile` bootstraps and refreshes the machine-readable profile `/document` consumes, `/docs-brand` extracts a logo and a rough colour pair from a product's own code and applies them to the docs site, `/docs-serve` runs a profiled repo's dev server and reports a URL that opens from the host, and `/release-notes` drafts a destination-shaped release-notes entry from the same PRD folder. It depends on the shared `workflows-core` foundation and on `prose-style` for its style-check gate.

> Part of the `shipwright` marketplace — see [Getting started](docs/getting-started.md) for marketplace install + prerequisites.

## What it does

| Role | Commands | What it does |
|------|---------|--------------|
| Dev | [`/document`](docs/commands/document.md) | Document a feature from its PRD and the diffs that shipped it, gated on a style check and an Opus review — or make a one-shot prose edit in direct mode, style-checked only. |
| PM / Dev | [`/release-notes`](docs/commands/release-notes.md) | Draft the one Summary that announces a change, shaped by the destination it resolves to: breaking change, feature update, or fix. |
| Docs | [`/docs-init`](docs/commands/docs-init.md) | Scaffold a docs repository for a project that has none: a product-shaped page skeleton, two builds, Vale, CI gates, and the profile the rest of the plugin reads. |
| Docs | [`/docs-audit`](docs/commands/docs-audit.md) | Enumerate what documentation the product is missing — from its own code and the specs tree — into a coverage grid and a prioritised backlog, gated on an Opus backlog review. |
| Docs | [`/docs-write`](docs/commands/docs-write.md) | Draft one page per backlog unit from its evidence, build it, review it at Opus, and commit it with its navigation and the unit's move to drafted, on a branch. |
| Docs | [`/docs-capture`](docs/commands/docs-capture.md) | Record a missing how-to or tutorial as you performed it, from a folder of screenshots you prepared; commit its walkthrough, its in-repo screenshots and the move to captured, on a branch. |
| Docs | [`/docs-verify`](docs/commands/docs-verify.md) | Walk a drafted user page with you, or read an engineering page's claims in code; apply the answers, review at Opus, commit the move to verified on a branch. Or prepare a walk for outside the session. |
| Anytime — setup | [`/docs-profile`](docs/commands/docs-profile.md), [`/docs-brand`](docs/commands/docs-brand.md), [`/docs-serve`](docs/commands/docs-serve.md) | Write the profile `/document` reads; extract a logo and colours from the code and apply them to the site; or start, stop, or check the dev server — each a reviewable PR where it writes one. |

## Documentation workflow

Seven of those commands stand a portal up, keep it honest about what it is still missing, and fill it. The cold-start trio — `/docs-init`, `/docs-brand`, `/docs-serve` — stands the portal up, `/docs-audit` adds the coverage grid and the backlog, `/docs-capture` records a missing how-to or tutorial as you performed it, from a folder of screenshots you prepared, and commits its walkthrough with the unit's move to `captured`, `/docs-write` drafts a unit's page — a captured unit's from its walkthrough too — and commits it with the unit's move to `drafted`, and `/docs-verify` walks a drafted user page with you, step by step — or, with `--prepare`, commits its walkthrough with a checklist for somebody to walk outside the session, whose answers a later run takes — or reads an engineering page's claims in the code, and commits the page with the unit's move to `verified`. For a user page, `/docs-verify` shows you the steps it composes and asks whether to write them before it writes any, and asks for no screenshot for a slot whose comment the page already follows, on the next line, with an image — a line opening with `![` and ending with `)`. **The rest of the iteration stage is yours**: a drafted page carries a marker saying it has not been checked against the product, and capturing what a page shows where no capture folder came before its draft, verifying by hand a page `/docs-verify` cannot (an explanation page, say, which usually holds rationale no walk observes), and publishing any page are written out step by step in [The documentation route](docs/docs-workflow.md), which is the page to read next.

That page draws the route: its eight steps, which of them a command runs and which you do by hand, and the cadence that keeps a portal current.

`/document`, `/release-notes` and `/docs-profile` sit outside that route: the first two work against a delta once a feature has shipped, and the third describes a documentation repository this plugin did not scaffold. [Workflow overview](docs/workflow.md) draws all ten together.

Fifteen agents and twenty-four reference pages carry the docs-repo discovery, diff summarising, doc planning, doc writing and doc review that `/document` and `/release-notes` draw from, and whose locating, writing, style-checking and review agents `/docs-write` dispatches for each backlog unit's page, the last three for `/docs-verify` too; the `docs-scaffold-reviewer` that `/docs-init` and `/docs-brand` share reviews a scaffold diff, never a page, and the three `/docs-audit` dispatches — `docs-auditor`, `ia-planner` and `docs-audit-reviewer` — enumerate surfaces, plan the backlog and then review it; `claim-reader` reads an engineering page's claims, for `/docs-verify`, in an export of the code; `walkthrough-composer`, for `/docs-verify` too, composes the walkthrough a person follows to check a user page's claims, or extends one that misses some, and, for `/docs-capture`, composes the walkthrough a person's account of a process says; `skeleton-planner`, for `/docs-capture`, derives a process's steps from an export of the code; and `capture-reader`, for `/docs-capture` too, reads the run's copies of a capture folder's numbered screenshots, to draft one line per image for you to approve as `notes.md` or to check one you wrote. `/docs-profile` and `/docs-serve` dispatch none of these fifteen agents: each works through the reference pages it needs directly — the docs-repo resolution rules and the profile schema for both, plus the render-verification, toolchain-preflight and scaffold-tree pages for `/docs-serve` — and `/docs-profile`'s repository scan runs on general-purpose subagents of its own. Those twenty-four markdown pages plus two bundled data files — `default-owners.txt` and `docs-profile.default.yml`, which the commands, the skill and a hook read as data rather than open as prose — are the **twenty-six files** under `references/`; that is the whole of the difference between the page count and the file count, and [References](docs/reference/references.md) does the arithmetic file by file. Alongside them ship the `docs-frontmatter` skill `/docs-profile` points a repository at, and two advisory hooks — one injecting specs context on a `/document` or `/release-notes` prompt, one reminding about a docs page's changelog and owners frontmatter.

## Documentation

| Page | What's there |
|------|--------------|
| [Documentation index](docs/README.md) | The full "I want to…" lookup table, plus the command, agent, and reference inventories. |
| [Getting started](docs/getting-started.md) | Install, environment variables, your first `/docs-profile` and `/document` runs. |
| [Workflow overview](docs/workflow.md) | The ten commands as one diagram, and the two modes of `/document`. |
| [The documentation route](docs/docs-workflow.md) | The ordered procedure from an empty repository to a populated portal, with every manual step written out. |
| [Roles and phases](docs/roles-and-phases.md) | Which role runs each command, what it hands over, and what each cost phase means. |
| [Coverage model](docs/reference/docs-coverage-model.md) | What counts as a documentation surface, and how an audit finds each kind. |
| [Documentation backlog](docs/reference/docs-backlog.md) | The file an audit writes and you keep: what each block holds and the states a page moves through. |
| [Evidence and walkthroughs](docs/reference/docs-evidence.md) | What a page's claims may rest on for each audience, and how to walk a claim. |
| [Documentation visibility](docs/reference/docs-visibility.md) | How a scaffolded portal keeps internal pages out of the public build, and the CI checks that prove it. |
| [Agents](docs/reference/agents.md) | The subagent inventory the commands dispatch internally. |
| [References](docs/reference/references.md) | The reference-doc inventory under `references/`, and the one bundled skill. |
| [Environment](docs/reference/environment.md) | Every environment variable the plugin reads. |
| [Hooks](docs/reference/hooks.md) | The two bundled hooks, what each injects or reminds about, and why neither blocks Claude. |
| [Session cost](docs/reference/session-cost.md) | Which commands emit a cost entry, what they charge to, and where it lands. |
| [Session feedback](docs/reference/session-feedback.md) | Which commands emit automatic feedback, where it lands, and what `--skip-feedback` keeps. |
| [Resume and checkpoints](docs/reference/resume-and-checkpoints.md) | The resume pointer two commands write, and the state `/docs-serve` keeps. |
| [Model routing](docs/reference/model-routing.md) | How each command classifies, which steps run on Opus, and `--enforce-model`. |

## Recommended environment

Mount every repository, your docs clone and your specs repo under one `/workspace`, matching this plugin's defaults, with [`ihudak/ai-containers`](https://github.com/ihudak/ai-containers). Outside a container the commands still work — set `$REPOS_PATH`, `$DOCS_PATH` and `$SPECS_PATH` yourself; see [Environment](docs/reference/environment.md).

## License

MIT — see [LICENSE](LICENSE).
