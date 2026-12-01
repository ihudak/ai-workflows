# Grounding sources

The family's authoring commands read more than the folder they were given: the shipped product docs, the organisation's architecture repository, the team's own harvested decisions, the security findings registers, the mounted code, and — for `/prd-ground` — exported design frames. This page lists every one of those sources in one place: what it feeds, which commands read it, what turns it on, the line a run prints about it, and how to turn it off. Every source is **read-only** and **advisory** — a miss turns that source off with a reason and never stops the run — except where a command's own page says a repository is required. The shared grounding references ([References](references.md)) are the authority; each command's page says how it uses what it reads.

## At a glance

| Source | Read by | Turned on by | Off switch |
|---|---|---|---|
| [Shipped product docs](#shipped-product-docs) | `/idea`, `/create-prd`, `/update-prd`, `/create-ard`, `/specify`, `/update-spec`, `/brd-intake`, `/epics`, `/prd-ground`, `/release-notes` | `$DOCS_PATH` (default `/workspace/docs`) holding markdown; `--docs <path>` for one run | `--no-docs` |
| [Architecture repository](#architecture-repository) | `/create-ard`, `/specify`, `/update-spec`, `/dev-workflows:design` | `$ARCHITECTURE_REPO_PATH` naming a valid architecture repository | `--no-arch` |
| [Team decision records](#team-decision-records) | `/create-ard`, `/specify`, `/update-spec`, `/dev-workflows:design` | `$SPECS_PATH/architecture/`, built by `/harvest-decisions` | `--no-arch` |
| [Security registers](#security-registers) | `/create-ard`, `/specify`, `/update-spec`, `/dev-workflows:design` | a findings register under `$SPECS_PATH/security/`, written by `/security-workflows:scan` | `--no-arch` |
| [Mounted code](#mounted-code) | `/idea`, `/epics`, `/create-ard`, `/specify`, `/update-spec`, `/prd-ground`, `/dev-workflows:design`, `/implement`, `/docs-audit`, `/docs-write`, `/docs-verify`, `/docs-capture` | clones under `$REPOS_PATH` (default `/workspace`) | per command — see below |
| [Mounted code — its diffs](#mounted-code) | `/document`, `/release-notes` | clones under `$REPOS_PATH` (default `/workspace`) | per command — see below |
| [Design frames](#design-frames) | `/prd-ground` | a frame set under the folder's `design/`, indexed by `/frames` | `--no-design` |

The status lines are printed in the command's configure or plan step; the off switch is stated beside them. There is no prior-art search in this family: what you hand `/idea` is the only prior art it reads.

## Shipped product docs

- **Feeds:** what the product already does and how the published docs say it — challenges such as "already documented", a terminology mismatch or a contradiction. The grill ranks them in `/idea`, `/create-prd`, `/update-prd`, `/create-ard`, `/specify`, `/update-spec` and `/brd-intake`; the writer gets them as background in `/epics` and `/release-notes`; `/prd-ground` reads them as the lead's context. Agent: `docs-grounder`.
- **Turned on by:** `$DOCS_PATH`, default `/workspace/docs`, when it is a readable directory with at least one markdown file; `--docs <path>` points a run at another root. Retrieval uses a `qmd` index where one covers the root, else keyword search.
- **Status line:** `docs grounding: ON <root> (retrieval: …)` or `docs grounding: OFF (<reason>)`.
- **Off switch:** `--no-docs`.
- **Not used by** `/document`, which treats `$DOCS_PATH` only as a hint for which docs repository to write, nor by `/brd-split`.

## Architecture repository

- **Feeds:** the organisation's technology radar, standards, principles, patterns and accepted ADRs. `architecture-grounder` returns what binds the work and what it contradicts — a decision or standard it breaks, a hold or retire ring, a technology the radar does not list.
- **Turned on by:** `$ARCHITECTURE_REPO_PATH` alone — nothing scans for a clone. The root must hold a catalog, a radar file or an ADR folder; a set but invalid value turns grounding off with a reason naming it. The clone is never fetched, pulled or switched.
- **Status line:** `architecture grounding: ON <root> (<branch> @ <sha>, <date>)` — with `; uncommitted changes`, `; HEAD on no remote branch — links omitted` or `; last commit <N> days old — refresh the clone` where they apply — or `architecture grounding: OFF (<reason>)`.
- **Off switch:** `--no-arch`.

## Team decision records

- **Feeds:** the team's own architecture decisions — one record per `[AD#N]` of every merged ARD, under `$SPECS_PATH/architecture/` — to the same `architecture-grounder` as a second, team root. A run does not re-read the decisions it already inherits from its own ARD, and skips a record whose decision has been promoted to an accepted organisation ADR or marked as covered by one; it cites that ADR instead. The `product-workflows` Workflow overview page draws how `/harvest-decisions` builds the records and `/promote-decisions` promotes them.
- **Turned on by:** `$SPECS_PATH/architecture/` holding `index.yaml` or a record under `decisions/`. It is resolved independently of `$ARCHITECTURE_REPO_PATH`, so it is read where no architecture repository is set.
- **Status line:** `team decisions: ON <specs>/architecture (<N> live records)` — `; differs from <default-ref>` when your working copy of the records is not the default branch's — or `team decisions: OFF (<reason>)`.
- **Off switch:** `--no-arch`, which turns off this source, the architecture repository and the security registers together.

## Security registers

- **Feeds:** the weakness classes — a CWE in one repository's findings register — that the registers of the repositories the work touches hold, to the same `architecture-grounder`. It raises at most three `known-weakness` challenges, ranked after a contradicted decision or standard and before the radar's: each names the CWE, the register and the findings' numbers, and the grill asks how the work avoids adding to that class. The command runs the `weakness-classes` skill and hands the agent the checked fields it prints; neither of them opens a register, and no finding's text reaches the run. What the ARD, specification or design records is written in the grill, never copied from a register.
- **Turned on by:** a findings register — a `register.json` in a repository's folder under `$SPECS_PATH/security/`, which `/security-workflows:scan` keeps. It is resolved independently of the other two architecture sources, and read only for the repositories the work touches. No run waits on a register: one that cannot be read is skipped and named in the report.
- **Status line:** `security registers: ON <specs>/security (<N> registers; read for the repositories the work touches)`, or `security registers: OFF (<reason>)` — and no line at all where `$SPECS_PATH/security/` does not exist. Where the skill fails, the final report says `security registers: not read — <why>` and the run goes on as it would have without the registers; where it ran, the report's `architecture grounding:` line names the registers read and any skipped, and counts any component whose id the skill cannot be passed; and where the `security registers:` line is `ON` and the run makes no read — no component of the work names a repository, or every id was left out — the `architecture grounding:` line says `registers read: none` and why, so an `ON` line never stands over a run that read nothing.
- **Off switch:** `--no-arch`, which turns off the security registers together with the architecture repository and the team decision records.

## Mounted code

- **Feeds:** what the code already does — through `code-scanner`, one instance per repository, and in `/prd-ground` through `code-grounder`, which writes verified `[CG#n]` findings; and, for `/document` and `/release-notes`, what the implementation changed, through `diff-summarizer`.
- **Turned on by:** clones under `$REPOS_PATH` (default `/workspace`, colon-separated for several), and per command:
  - `/idea` — only with `--ground-code [<repo>,…]`.
  - `/epics` — on by default; the configure step asks whether to examine code.
  - `/create-ard` — always: it proposes the repositories for the work's themes and you confirm the set.
  - `/specify` — a light scan of the target or candidate repositories; an unmounted one becomes an open question.
  - `/prd-ground` — always, unless `--no-code` reuses the verified code grounding already on file.
  - `/dev-workflows:design` — every implementation repository the design spans must be mounted.
  - `/dev-workflows:implement` — its multi-source exploration, on a run that reads a specs folder — every keyed run — or more than one repository.
  - `/docs-audit` — always, over the repositories the docs profile records, or the set it confirms with you where the profile records none.
  - `/docs-write` — always, over the repositories a unit's evidence names, read at their default branch; a clone outside `$REPOS_PATH` is read only once you agree.
  - `/docs-verify` — for a drafted engineering page, always, over the repositories its evidence names, read at their default branch and exported at that commit for its claim reader; a clone outside `$REPOS_PATH` is read only once you agree. A user page is walked, and no code is read for it.
  - `/docs-capture` — always, over the repositories a unit's evidence names, read at their default branch and exported at that commit for its skeleton planner; a clone outside `$REPOS_PATH` is read only once you agree.
  - `/document` (keyed mode) — the repositories the implementation record and the commit scan name, always.
  - `/release-notes` — only when you turn diff grounding on in Phase 1, which it recommends once a specification or design exists and not before.
- **Status line:** none of its own — the run shows the repository set it resolved or proposes.
- **Off switch:** omit `--ground-code` (`/idea`), answer no at the code question (`/epics`), leave diff grounding off (`/release-notes`). The other commands have none: a repository can only be descoped, and the run records what it could not ground. `/prd-ground --no-code` is a run mode that adds design grounding over code grounding already on file, not a way to skip code. Reference: [Environment](environment.md#repos_path).

## Design frames

- **Feeds:** what an exported design shows — `design-grounder` reads each frame set and writes `[DG#n]` findings beside `/prd-ground`'s code findings.
- **Turned on by:** a frame set under the resolved folder's `design/` subdirectory, one subdirectory per set, carrying the index `/frames` builds; no `design/` folder means the pass is skipped and the run says so. A set whose folder name is outside the folder-name class — letters, digits and combining marks of any script and `. _ @ + -`, first a letter, a digit or `_`, no `..` — is read by no command that lists the frame sets: `/frames` does not index it, `/prd-ground` records it as refused in its census, by its position, and `/brd-split`'s design gate stops on it.
- **Off switch:** `--no-design`.
