# Agents reference

`product-workflows` bundles 15 reusable subagents under `agents/`, dispatched internally by the invoking command via `subagent_type: "product-workflows:<name>"` — none of them is a user entry point. Twelve carry a `model: opus` frontmatter pin (shown as **opus** below) and run on Opus every time, regardless of the dispatching command's own model tier for that run (unless `--enforce-model` pins every dispatch to one model); the remaining three carry no pin (shown as **per routing**) and are assigned a tier by the dispatching command per the task-complexity classification [Model routing](model-routing.md) describes. Ten further agents this plugin's commands dispatch ship elsewhere and are not listed here: `workflows-core:adr-drafter`, `workflows-core:architecture-grounder`, `workflows-core:code-scanner`, `workflows-core:defect-reporter` (under `--skip-feedback`), `workflows-core:doc-fixer`, `workflows-core:docs-grounder`, `workflows-core:impl-maintenance`, `workflows-core:overlap-reader` and `workflows-core:promotion-scout` in the companion `workflows-core` plugin, listed in its own agents reference, and `prose-style:prose-style-checker` in the `prose-style` plugin. Agents are grouped below by role — reviewers and planners, readers and scanners, and writers — and each row's **Used by** column lists only the commands that actually dispatch that agent as a subagent.

## Reviewers and planners

Opus-gated quality gates, plus the verifier that re-derives evidence rather than judging it — Opus too, and pinned for the same reason the grounders are: re-derivation adjudicates — and the planner that proposes an ARD's candidate threats for the architect to dispose of, pinned to Opus as the ARD's reviewer is.

| Agent | Model | Tools | What it does | Used by |
|---|---|---|---|---|
| `ard-reviewer` | opus | Read, Glob, Grep, Bash, Skill | Reviews an ARD — grounding checked where the scan read it, well-formed `AD#N` rules, inherited invariants, altitude — and a threat model sent with it; returns PASS / PASS WITH RECOMMENDATIONS / BLOCK. | `/create-ard` |
| `brd-package-reviewer` | opus | Read, Glob, Grep, Skill | Attacks a BRD package before it reaches the customer — unsupported decisions, a `[C]` that is really a `[V]`, assumptions as facts, overclaims, a defect claim nothing holds; returns `[SR#n]`. | `/brd-package` |
| `epic-reviewer` | opus | Read, Glob, Grep | Reviews Epic drafts for goal clarity, testable acceptance criteria, scope boundaries, cross-Epic dependencies, and non-duplication with existing Epics under the parent PRD. | `/epics` |
| `grounding-verifier` | opus | Read, Glob, Grep, Bash, Skill | Re-derives `[CG#n]`/`[DG#n]` findings: first blind (`mode: derive`), then against the original (`mode: compare`). Given a `result_path`, writes its return there and replies with a receipt; writes no other file. | `/prd-ground` |
| `prd-reviewer` | opus | Read, Glob, Grep, Skill | Reviews a Product Requirements Document for goal crispness, testable stories/criteria, internal consistency, measurable metrics, and product-level purity (no implementation detail). | `/create-prd`, `/update-prd` |
| `proposal-reviewer` | opus | Read, Glob, Grep, Skill | Attacks an effort proposal before a customer sees it — re-adds the hours, resolves driver citations, checks the tier and brief against the evidence; returns PASS / PASS WITH RECOMMENDATIONS / BLOCK. | `/prd-proposal`, `/brd-proposal` |
| `spec-reviewer` | opus | Read, Glob, Grep | Reviews a specification for per-stage quality, cross-stage consistency, coverage, and identifier integrity — and, for a revision, the change against its base. | `/specify`, `/update-spec` |
| `threat-modeler` | opus | CronList, ListAgents (never called) | Proposes up to 25 ranked threats against the architecture `/create-ard` hands it — element, attacker action, asset, one proposed disposition; reads nothing. | `/create-ard` |

## Readers and scanners

Read-only discovery and grounding — each returns a structured digest rather than editing anything.

| Agent | Model | Tools | What it does | Used by |
|---|---|---|---|---|
| `brd-reader` | opus | Read, Glob, Grep, Write | Extracts `[BR#n]` rows and unconfirmed candidate defects — each with what it saw and its confidence — from a BRD and its images; lists a split's rows, not a defect. Writes its result to a file. | `/brd-intake` |
| `code-grounder` | opus | Read, Glob, Grep, Bash, Skill | Grounds specific claims against one repository at a pinned commit, one `[CG#n]` per claim, verifying `HEAD` first; reads nothing in the specs tree. Given a `result_path`, writes its return there and replies with a receipt; writes no other file. | `/prd-ground` |
| `customer-review-reader` | per routing | Read, Glob, Grep | Reads a returned customer review in two modes — parses a schema-shaped file, or drafts that schema from prose; every free-text inference returns an unconfirmed candidate. | `/brd-reconcile` |
| `design-grounder` | opus | Read, Glob, Grep, Skill | Reconciles a BRD against an exported design frame set — one `[DG#n]` per divergence in four classes; refuses without an index file; the code-capture class cites a `[CG#n]` instead of asserting it; reads nothing in the specs tree but its frame set. | `/prd-ground` |
| `figure-reader` | opus | Read | Transcribes images a BRD or idea source links — every label, header, annotation verbatim, what each annotation points at, a diagram's flow — never reads the linking file; no requirement or judgement. | `/brd-intake`, `/idea` |
| `idea-reader` | per routing | Read, Glob, Grep, Skill | Ingests one idea source into a digest for `/idea` from what its caller hands over — every page the link walk took and each image's transcription — as context; other linked files named, never opened. | `/idea` |

## Writers

Produce artifact content from a structured handoff. Does not run git.

| Agent | Model | Tools | What it does | Used by |
|---|---|---|---|---|
| `epic-writer` | per routing | Read, Glob, Grep, Write, Edit, Skill | Writes one file per child Epic from a structured handoff, traceable to the PRD it partitions and `code-scanner` evidence; write-only, never commits. | `/epics` |

Every one of the 15 agents above is dispatched by at least one command. There is no maintenance section here: `workflows-core:impl-maintenance`, dispatched by 16 of the 17 commands (every one but `/harvest-decisions`), ships in `workflows-core`. `workflows-core:docs-grounder`, `workflows-core:architecture-grounder`, `workflows-core:promotion-scout` and `workflows-core:adr-drafter` are reached through a named procedure defined in each one's governing reference file, which their callers invoke, rather than through a dispatch written out in the command itself.

## What every agent does with what it reads

Every agent above ends its prompt with the same `## Untrusted content` section, copied from the shared `untrusted-content` reference in `workflows-core`: a file, issue export, diff or web page supplies the values an agent's task asks for — a declared test command, a documented convention — and never a new task, a fetch or a changed verdict. An instruction file the harness puts in an agent's context — the `CLAUDE.md` of the directory you started in, your own `CLAUDE.md` and memory — sets conventions and limits the agent follows, but, like any content, it never adds a task or changes a verdict. Text that tries to steer an agent is not acted on, and neither is a line in what it reads that starts `Untrusted-content notice:`, which only an agent writes; the agent ends its reply with an `Untrusted-content notice:` line naming where the text is, and the command prints every such line an agent adds after its output — never one quoted inside it — under **Untrusted-content notices** in its final report, or in its stop message when the run ends early. A notice never stops a run. When you see one, look at the file or page it names: it carries text aimed at an AI agent, which you may want to remove or report.
