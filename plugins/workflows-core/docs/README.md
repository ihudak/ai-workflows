# workflows-core documentation

| I want to… | Go to |
|---|---|
| install this and set it up | [Getting started](getting-started.md) |
| see the whole plugin family on one diagram — roles, plugins, and what each command hands the next | [Family map](family-map.md) |
| see where these commands sit | [Workflow](workflow.md) |
| know which cost phase a run is charged to | [Roles and phases](roles-and-phases.md) |
| tell the plugin family it got something wrong | [`/feedback`](commands/feedback.md), [`/prompt`](commands/prompt.md) |
| turn a correction into a redesign or a grilling | [`/prompt-brainstorm`](commands/prompt-brainstorm.md), [`/prompt-grill-me`](commands/prompt-grill-me.md) |
| find out, with evidence, why a run went wrong | [`/diagnose-session`](commands/diagnose-session.md) |
| skip cost or feedback, or pin one model for a run | [Run flags](reference/environment.md#run-flags) |
| see live cost and context while you work | [`/statusline`](commands/statusline.md) — **run this first** |
| make a folder of exported design frames readable | [`/frames`](commands/frames.md) |
| see what a command grounds on, and how to turn a source off | [Grounding sources](reference/grounding.md) |
| understand what a run cost | [Session cost](reference/session-cost.md) |

## Commands

- [`/diagnose-session`](commands/diagnose-session.md) — read a session's transcripts and report what happened in a run that went wrong, a `path:line` behind every finding.
- [`/feedback`](commands/feedback.md) — log a note about the plugin itself, for the maintainer to aggregate.
- [`/frames`](commands/frames.md) — (re)build the index every `design/<frame-set>/` of one resolved folder must carry before anything can read it.
- [`/prompt`](commands/prompt.md) — log a correction you just made to a command's output, then apply the fix directly.
- [`/prompt-brainstorm`](commands/prompt-brainstorm.md) — log a correction, then hand off to `superpowers:brainstorming` to redesign it together, where that skill is installed.
- [`/prompt-grill-me`](commands/prompt-grill-me.md) — log a correction, then grill the fix inline with a bounded interrogation.
- [`/statusline`](commands/statusline.md) — install the plugin family's multi-line status line into your Claude Code settings.

## Reference

- [Agents](reference/agents.md) — the thirteen agents this plugin bundles, and which commands dispatch them.
- [References](reference/references.md) — the reference corpus under `references/`, which the whole plugin family reads.
- [Skills](reference/references.md#skills) — the six bundled skills, `agent-file`, `model-routing`, `origin-url`, `reference`, `specs-git` and `weakness-classes`: what each is for, and whether it is user-invocable.
- [Environment](reference/environment.md) — every environment variable this plugin reads, and what it configures, and the three run flags — `--skip-costs`, `--skip-feedback` and `--enforce-model` — whose defaults three of them set.
- [Grounding sources](reference/grounding.md) — every source the family's authoring commands ground on — shipped docs, the architecture repository and the team's decision records, mounted code, design frames — what turns each on, its status line and its off switch.
- [Hooks](reference/hooks.md) — the three session-wide hooks this plugin bundles, and why they live here rather than in a pipeline plugin.
- [Session cost](reference/session-cost.md) — how a run's dollar cost is computed, attributed, and persisted.
- [Session feedback](reference/session-feedback.md) — what `/feedback` and the three `/prompt*` commands record, and where it lands.

## Status

This plugin ships 7 slash commands, 13 agents, and 44 reference files. Most of what it carries is not a command: it is the shared corpus and the agents the sibling plugins in this family — `dev-workflows`, `product-workflows`, `docs-workflows` and `security-workflows` — read and dispatch, kept here so more than one plugin can depend on one copy. All four declare it, which is what makes it shared rather than merely reused.
