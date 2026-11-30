# dev-workflows documentation

| I want to… | Go to |
|---|---|
| install this, set it up, and make a first run | [Getting started](getting-started.md) |
| understand the whole pipeline first | [Workflow overview](workflow.md) |
| know what my role is responsible for | [Roles and phases](roles-and-phases.md) |
| write a specification, then a design | `/product-workflows:specify` — ships in the companion `product-workflows` plugin — then [`/design`](commands/design.md) |
| build the thing | [`/implement`](commands/implement.md) |
| document it, then announce it | `/docs-workflows:document`, `/docs-workflows:release-notes` — both ship in the companion `docs-workflows` plugin |
| check whether a ticket is really ready | [`/ready`](commands/ready.md) |
| check that what was built matches what was specified | [`/conformance`](commands/conformance.md) |
| fix a CVE or upgrade a dependency | [`/vuln`](commands/vuln.md), [`/upgrade`](commands/upgrade.md) |
| find out whether my test stack is covered | [Test suite detection](reference/test-suite-detection.md) |
| understand what a run cost | [Session cost](reference/session-cost.md) |
| turn a raw idea into a PRD, or work the BRD-to-PRD route | In the sibling `product-workflows` plugin |

Three pages orient you before you touch a command: [Getting started](getting-started.md) installs the plugin and sets your environment variables; [Workflow overview](workflow.md) shows the whole pipeline as one diagram; [Roles and phases](roles-and-phases.md) says what each role owns and hands off. Every other page below documents one command, one shared subsystem, or — for [Agents](reference/agents.md) and [References](reference/references.md) — one whole inventory.

## Commands

- [`/design`](commands/design.md) — take over a merged specification and author a reviewed engineering design, grounded strictly in the mounted code.
- [`/implement`](commands/implement.md) — classify, plan, implement, test, and review a code change end to end.
- [`/ready`](commands/ready.md) — derive the workflow phase from the ARD/spec/design record, the optional *Delivery verified* stage from the PRD's conformance record, and *Release Preparation* from the documentation and release-note drafts, then report what is missing to leave the derived phase; `--claimed` checks a status you declare against it.
- [`/conformance`](commands/conformance.md) — trace every requirement of an Epic (the Dev, before its pull request merges) or a PRD (the PE, once every Epic has merged) against the code, threat mitigations included, and settle each discrepancy: fix the code, amend the document, or accept, never on a threat mitigation or on an ARD Rule an unused or unlanded threat model, or an unreadable threat, may rest on.
- [`/upgrade`](commands/upgrade.md) — plan and execute a library, framework, runtime, or build-tool upgrade.
- [`/vuln`](commands/vuln.md) — research and fix a CVE, one dependency or code change at a time.

The PM/PA/PE commands — `/idea`, `/create-prd`, `/update-prd`, `/create-ard`, `/epics`, `/specify`, `/update-spec`, `/harvest-decisions`, `/promote-decisions`, the six-command BRD-to-PRD route (`/brd-intake`, `/brd-split`, `/prd-ground`, `/brd-interview`, `/brd-package`, `/brd-reconcile`), and the effort proposals `/prd-proposal` and `/brd-proposal` — ship in the companion `product-workflows` plugin, alongside the agents and reference files that support them.

## Reference

- [Agents](reference/agents.md) — the subagent inventory: what each helper agent does and which command calls it.
- [Test suite detection](reference/test-suite-detection.md) — the seventeen marker rows `test-baseliner` scans for, what each one runs, the repository-declared test command it falls back to for a stack the table does not list, and what adding one takes.
- [References](reference/references.md) — the reference-doc inventory under `references/`, grouped by subtree.
- Skills — this plugin ships 0 bundled skills of its own. The `model-routing` skill every pipeline command loads at its classification step ships in `workflows-core`, alongside the classification reference it resolves.
- [Environment](reference/environment.md) — every environment variable the plugin reads, and what it configures.
- [Hooks](reference/hooks.md) — the bundled hooks and what each one does.
- [Commit convention](reference/commit-convention.md) — end your commit subject with `[<key>]`, and what that buys you when the companion plugin's `/docs-workflows:document` and `/docs-workflows:release-notes` look for the diff.
- [Model routing](reference/model-routing.md) — the task-complexity classification and model fallback chain commands apply before acting.
- [Session cost](reference/session-cost.md) — how a run's dollar cost is computed, attributed, and persisted.
- [Session feedback](reference/session-feedback.md) — two different signals about the plugin itself: this plugin's own automatic capture, and the companion plugin's `/workflows-core:feedback`, which logs what you tell it, and `/workflows-core:prompt*`, which captures a bad result, your correction, and the good result that came out of it.
- [Follow-ups](reference/follow-ups.md) — how a command records follow-ups in the specs tree.
- [Resume and checkpoints](reference/resume-and-checkpoints.md) — session hygiene: checkpointing state and resuming a long-running command.
