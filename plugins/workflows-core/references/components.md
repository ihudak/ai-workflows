# Components (embedded — shared reference)

Single source of truth for what a **component** is, how a repository's components are proposed, when a PRD is **multi-component**, the **ride-along** rule, and the `multi-component-prereqs` check. `/idea`, `/create-ard`, `/epics`, `/specify`, `/design`, `/ready`, `/implement`, `/conformance` and `/security-workflows:scan` cite this file, as do `epic-writer`, `ard-reviewer`, and the `ard-format`, `design-format`, `workflow-states`, `ard-resolution`, `pre-lint`, `grilling-technique`, `epic-picker`, `next-phase-offer`, `implementation-format`, `phase-handoff`, `followup-emission`, `bounded-run`, `security-register-format` and `session-hygiene` references; several restate a rule here where they apply it — the code-component threshold (§3), the ride-along limits (§4) — and those copies answer to the section they restate, so a change to either is swept across every citer. `dev-workflows`' `conformance-tracer` handoff, `references/handoff/conformance-tracer.md`, restates §1's bare-slug rule and §1.1's `component-of` without naming this file, so no citer grep finds it: a change to either section is swept across it as well. §1's `<repo-slug>` derivation is restated by the slug→clone maps, whether or not their files cite this one, so a change to it is swept across what `grep -rlnE "last path segment|get-url origin"` lists over the plugins' markdown — the restatements, and every site that reads an `origin` URL, which the sweep reads and leaves where it derives no slug — not across the citers alone. `epic-reviewer`, `design-reviewer` and `readiness-reviewer` carry no `Skill` tool and so never load it: the first two state, from their briefs, the checks they make against §1, §2 and §4, and `readiness-reviewer` reads §6's tables as `/ready` builds them.

**Why it exists.** `/implement` changes code in one repository per run, so an Epic that spans two repositories is half a companion change before any code is written. A PRD that changes a client and a server, or several modules of one repository, is therefore split into one Epic per component, and the interfaces between the components are fixed in the PRD-level ARD's `## Contracts` section (`product-workflows:ard-format`) so that the Epics on either side fit together after each is implemented on its own.

## 1. Component and id

A **component** is a repository, or a set of paths inside one repository, that an Epic can target. Its **id** is:

- `<repo-slug>` for a whole repository — `client-repo`;
- `<repo-slug>:<path>` for a module inside one — `bookstore:orders`, `bookstore:k8s`, `bookstore:.github/workflows`.

`<repo-slug>` is what one command prints, the same one every slug→clone map runs: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/bounded.py" 5 git -c safe.bareRepository=explicit -C '<dir>' remote get-url origin 2>/dev/null | sed -E -n '$!q; s#/+$##; s#\.git$##; s#.*[/:@]##; p'` (`workflows-core:bounded-run`) — a map running it only on a directory where `test -e '<dir>/.git'` has succeeded first, `<dir>` single-quoted in both, each `'` it holds written `'\''` (`workflows-core:read-only-repos` §0). **Run it as one command, never `git remote get-url origin` on its own**: origin's URL can carry a credential — a token in its user part, or one a `url.<base>.insteadOf` setting injects into what `get-url` prints — and the pipe keeps that URL out of the run's output, which shows the slug alone. It prints the URL's last path segment — what follows its last `/`, `:` or `@` once any trailing `/` and then a trailing `.git` are stripped — so `git@github.com:team-a/api.git`, `https://github.com/team-a/api/` and `git@server:api.git` are all `api`, and an origin with no path, `https://<user>:<token>@git.example.com`, is `git.example.com`, never the token before it: a slug is committed — as a security register's directory, an `Origin` line, a follow-up's `repository` — so it never holds text from before the URL's last `@`. It prints nothing where the repository has no `origin`, where the call fails or times out, and where the URL holds a line break, which would leave part of a credential on a line of its own (`$!q` quits, printing nothing, on any line but the last); a map skips a directory it prints nothing for. `/docs-audit`, `/docs-write`, `/docs-verify` and `/docs-capture` are not among those maps: each matches a clone to a docs profile's recorded `origin` as `<owner>/<repo>` (`docs-workflows`' `docs-profile-schema.md`, *Field rules*). `<path>` is relative to the repository's top level, POSIX-separated, with no leading `./` and no trailing `/`.

A component also has a **kind** — `code` (the default) or `deploy` — and its **paths**: the id's own `<path>`, the whole repository for a bare slug, or the list a confirmer grouped under it (§5).

### 1.1 `component-of <repo-slug> <path>`

A path inside a repository belongs to the component of that repository whose paths hold the **longest** prefix of it, compared segment by segment; a bare-slug component holds every path of its repository. A path no component of the set holds is **outside the set**, and is reported as such — never assigned to the nearest-looking one. (Outside the set is not the same as shared ground, §2.)

## 2. `enumerate-components <repository top level>`

Proposes the components a repository **declares**. It reads these, and nothing else:

| Source | Read | Each entry becomes |
|---|---|---|
| Gradle | `settings.gradle` / `settings.gradle.kts` `include` entries | `:a:b` → path `a/b`. Where `project(':x').projectDir` is set to a literal path, that path; where it is set any other way, the module is proposed with a note that its path is unresolved, and the confirmer supplies it |
| Maven | the top-level `pom.xml` `<modules>` | each `<module>` path |
| npm / yarn | the top-level `package.json` `workspaces` (array, or its `packages` field) | each glob, expanded against the tree |
| pnpm | `pnpm-workspace.yaml` `packages` | each glob, expanded against the tree |
| Cargo | the top-level `Cargo.toml` `[workspace] members` | each glob, expanded |
| Go | `go.work` `use` | each directory |
| Top-level build file | every top-level directory not already proposed holding `package.json`, `pom.xml`, `build.gradle`, `build.gradle.kts`, `Cargo.toml`, `go.mod` or `pyproject.toml` | that directory, `kind: code` |
| Deploy or config | the top-level directories `k8s`, `helm`, `charts`, `terraform`, `deploy`, and `.github/workflows` | that directory, `kind: deploy` |

Every build-system entry is `kind: code`. **A repository that declares no modules** — none of the build-system rows, Gradle to Go — **is itself a code component**, its id the bare slug and its paths the whole repository, proposed beside any top-level build-file or deploy directory it also holds; `component-of` (§1.1) then gives each path to the most specific of them. A repository that declares modules is an aggregator, and its root is not proposed. **Its shared ground is every path inside none of the modules and deploy directories this section enumerates for it** — its top-level files (build settings, lockfiles, a compose file, CI definitions, a root `Dockerfile`) and the directories that are neither (`gradle/`, `.mvn/`, `buildSrc/`, `docs/`, `scripts/`, a `docker/` of per-service files, the parent directory of nested modules with its own build file) — and an Epic or a design whose target is a module of that repository may change it for the target's sake without spanning a second component. A path inside an enumerated module or deploy directory is that component's, whether or not the PRD's set lists it. A repository that declares no modules has no shared ground: its bare-slug component holds every path the set's other components of it do not.

**The output is a proposal, never a set.** The confirmer — the architect in `/create-ard`, the user in `/epics` Phase 5.5 — keeps, drops, adds and groups entries (§5). A directory the table does not name (a lambda folder with only scripts, a `database/` of init files) is not proposed; the confirmer adds it where a PRD touches it. That gap is the honest result of reading only what the repository declares, and a wider pattern is not the answer to it (`CLAUDE.md` § Editing discipline, *resolve an identifier against a known set*).

Worked examples: `bookstore` (a Gradle multi-project) proposes fourteen — its eleven `include`d modules, `web` (code, through `web/package.json`), and `k8s` and `.github/workflows` (deploy); a client repository with a root `package.json` and `.github/workflows/` proposes two — `client-repo` (code, the whole repository) and `client-repo:.github/workflows` (deploy).

## 3. `multi-component-test <PRD folder>`

Returns `{multi_component, set, set_source}`. The **known set** comes from the first of these that exists:

1. **`ard`** — the PRD-level ARD's `components:` (`product-workflows:ard-format`), read through `workflows-core:ard-resolution`'s `components` field. **Where the PRD folder lies outside the work tree of the repository `$SPECS_PATH` stands in** — told as `workflows-core:phase-handoff` §4.4's *The first missing document* tells one, whichever caller runs this test — that resolution is given `folder`, the PRD folder (`ard-resolution`, *A folder outside the work tree*), so it reads that folder's ARD and never one of the same key under `$SPECS_PATH`. An ARD with no `components:` key (every ARD written before this reference existed) supplies nothing, and the next source is tried.
2. **`epics-run`** — inside one `/epics` run with no ARD set, the set its Phase 5.5 confirmed.
3. **`epic-targets`** — the distinct `target:` values of the `epic.md` in each `EPIC-` folder directly under the PRD folder. **Each name a listing of the folders directly under the PRD folder prints — here and in §6's steps 4 and 5 — is held to `workflows-core:addressing` §2's class before its `epic.md` is read**, checked as text for a `'`, then with that section's program; a folder outside it that may be an Epic folder is left out of the set, the targets and the coverage alike, and named by its position, with its remedy, as §2's *A folder refused by its name* says, `<P>` the PRD folder's path, in one line the run prints.

`multi_component` is true when the set has **two or more `kind: code` components**. A deploy component counts for nothing here: a module that only rides along on it (§4), or deploys through it in another repository, needs no contract with it, so `orders` plus `k8s` is one code component and the PRD is not multi-component — though its Epics still take one target each. Under `epic-targets`, which carries no kind, an id whose path is one of §2's deploy directories counts as `kind: deploy`. With no source, the set is empty and the PRD is not multi-component.

The third source is what keeps a PRD that `/epics` split without an ARD — its prerequisites stop's override (§6) — multi-component for `/design`, `/ready` and `/implement`, which have no ARD set to read. **A target is checked as being *in* the set where the source is `ard` or `epics-run`** — a set somebody confirmed; under `epic-targets` the set *is* the targets, so there is nothing to check. Outside an `/epics` run only `ard` and `epic-targets` occur.

## 4. Ride-along

An Epic may change files of a `kind: deploy` component **in the same repository as its target**, where those files exist only to deploy or configure the target — its Deployment manifest, its environment variable, its pipeline job — without that component counting as a second target. It declares each one under `### In scope`:

    - Also touches: <component id> — <why>

Three limits, enforced by `epic-reviewer` (all three) and `design-reviewer` (the first two):

- **Same repository only.** A deploy component in another repository (a separate gitops repository) is never ridden along: `/implement` cannot change it in the same run, so it is its own Epic.
- **`kind: deploy` only.** A `kind: code` component is never ridden along; a change there is a second target, and the Epic splits.
- **A kind that can be checked.** The line names either a `kind: deploy` entry of the known set (§3), or, where the set does not list it — a one-module PRD whose scan touched only the module, say — `<the target's repo-slug>:<one of §2's deploy directories>`, whose path alone makes it `kind: deploy`. A ride-along never has to be added to the set first.

A deploy component is still a target in its own right — for an infrastructure-only PRD, or where a change there is the work rather than support for it.

## 5. The ARD `components:` entry

The PRD-level ARD's `components:` frontmatter (`product-workflows:ard-format`) lists the components **this PRD touches** — not every module the repository has:

```yaml
components:
  - id: bookstore:orders
  - id: bookstore:common
    paths: [common, exceptions]
  - id: bookstore:k8s
    kind: deploy
```

`kind` defaults to `code`; `paths` defaults to the id's own path, or the whole repository for a bare slug. **`paths` is how a confirmer groups**: two modules that always change together become one component, so they are never forced into two Epics. A grouping, and a `kind` corrected from what §2 proposed, are recorded nowhere else, so both are `/create-ard`'s to make: an `/epics` run without an ARD keeps, drops and adds components, but neither groups them nor changes a kind — so every later command, reading `epic-targets` (§3), counts kinds exactly as that run did. A grouped component's id names one of its paths. Every entry's repository is in the ARD's `grounded_repos`, or is named under its `## Open questions`.

## 6. `multi-component-prereqs`

Inputs: the resolved PRD folder and its key, the Epic key (or null), and `scope` — `epics`, `implement` or `ready`. **It writes nothing, dispatches no agent, asks nothing and never stops**; each caller decides what a returned row means.

1. Run §3. Where `multi_component` is false, return `{multi_component: false}` and, at `implement` scope, step 3's `target` — a targeted Epic belongs to one repository whatever its PRD's set — and nothing else.
2. **Prerequisites** (`epics` and `implement` scope; at `ready` scope the Ready rung of `dev-workflows:workflow-states` already lists them). Each row is `present` (on `<default-ref>`), `not_on_default` (not there, but in the `$SPECS_PATH` worktree or on a plugin branch) or `missing`, tested with `workflows-core:phase-handoff` §3.2's read-only primitives — the ref-existence test, `git -C "$SPECS_PATH" cat-file -e "<default-ref>:./<path>" 2>/dev/null`, and the plugin-branch scan — and never with `require-on-main`, whose repair offer is a prompt. **Where `$SPECS_PATH` is not a git repository** — `phase-handoff` §3.1's gate fails, its row H, tested first — **or the PRD folder is outside the work tree of the repository `$SPECS_PATH` stands in**, told as `phase-handoff` §4.4's *The first missing document* tells one, so that no ref of that repository holds its files, every file row is `unmanaged`, and every caller treats `unmanaged` as it treats row H: it proceeds exactly as before, asking nothing about that row. Otherwise, where `<default-ref>` itself does not exist (row G), every file row is `unverified` with that reason.
   - `ard_contract` — the PRD folder's `ard.md`, **and** `ard-resolution`'s `contracts` not null. The file's state is read first: not on `<default-ref>` → `not_on_default` (or `missing` where it is nowhere); on it but without a `## Contracts` section → `missing`.
   - `prd_spec` — the PRD folder's flat `specification.md`.
   - `epic_target` (`implement` scope) — read from the Epic's `epic.md`, not tested on a ref: `present` where it carries a `target:` (in the set, where §3's source is `ard`), `missing` where it carries none, `outside_set` where the ARD's set does not hold it.

   The Epic folder's own `specification.md` and `design.md` are no row: `/implement`, the one `implement`-scope caller, stops on a fresh run in its Phase 0 where either is not on the default branch — or, on a specs tree that is no git repository, not in the Epic's folder — before it runs this check, and a resumed run does not run it again.
3. **Target** (`implement` scope): the Epic's `target:`, or `none`; `in_set` where `set_source` is `ard`; and `target_repo_matches` — the target's `<repo-slug>` against the slug of the repository the run stands in (§1's derivation, from its top level): `true`, `false`, `unknown` where that repository has no `origin`, or `null` where the Epic has no target (the `epic_target` row reports that).
4. **Targets** (`ready` scope): one row per `epic.md` in an `EPIC-` folder directly under the PRD folder — its key, its `target:` or `none`, and `in_set` where `set_source` is `ard`.
5. **Contract coverage** (`implement` and `ready` scope), where `ard-resolution`'s `contracts` is not null — read from the resolution §3's `ard` source makes, given `folder` where the PRD folder lies outside that work tree, as there. Read the `epic.md` in every `EPIC-` folder directly under the PRD folder for its `target:`, its `## Contract` lines (`- Produces: [AD#N] — …`, `- Consumes: [AD#N] — …`; every `[AD#N]` on such a line counts) and its `## Dependencies`. Then report each gap by `AD#N`:
   - `unknown_ad` — an Epic cites an `[AD#N]` that is not an interface row;
   - `consumed_unproduced` — an Epic consumes a row whose status is `new` or `changed`, and no Epic whose target is the row's producer produces it;
   - `produced_off_target` — an Epic produces a row whose producer is not its target;
   - `consumer_not_dependent` — a consumer's `## Dependencies` does not name, by key, the Epic that produces what it consumes;
   - `unproduced_row` (`ready` scope only) — a `new` or `changed` row no Epic produces.

   At `implement` scope only the gaps whose `epic` is this Epic are returned — a consumer's missing dependency is the consumer's to fix, never its producer's. A row with status `exists` is satisfied by the code, so consuming it is never a gap.

Return shape:

```yaml
multi_component: true | false
set_source: ard | epics-run | epic-targets | none
prerequisites:            # epics and implement scope
  - {name: ard_contract | prd_spec | epic_target, state: present | not_on_default | missing | outside_set | unverified | unmanaged, path: <path>, reason: <text or null>}
target: {id: <id or none>, in_set: true | false | null, target_repo_matches: true | false | unknown | null}   # implement scope
targets: [{epic: <key>, id: <id or none>, in_set: true | false | null}]                                 # ready scope
coverage_gaps: [{kind: unknown_ad | consumed_unproduced | produced_off_target | consumer_not_dependent | unproduced_row, ad: AD#N, epic: <key or null>, detail: <text>}]
```

**The earliest gap's remedy**, which `/epics` and `/implement` recommend, is the remedy for the first row that is neither `present` nor `unmanaged`, in ladder order — `ard_contract`, `prd_spec`, `epic_target`:

- a `missing` row → the command that authors it: `ard_contract` → `/product-workflows:create-ard <PRD>`, `prd_spec` → `/product-workflows:specify <PRD>`, choosing its broad PRD-level spec — each named as it stands, since this check reads no slice's ledger, and, on a BRD-route slice (a PRD folder carrying a `brd-link.md`), the caller naming it prints, once, in the question's own text where the remedy is named in a choice's label, and beside the remedy where a stop names it whole, `On a BRD-route slice that run applies the slice's ledger tests and stops where they fail, naming the run its stop names — '/product-workflows:brd-split' in the form that applies, or '/product-workflows:prd-ground' — or no command (workflows-core:phase-handoff §4.4, The first missing document).`;
- `epic_target` `missing` or `outside_set` → `/product-workflows:epics <EPIC>`, whose refine mode re-drafts the Epic with a target from the set;
- a `not_on_default` row → that artifact's landing on the default branch, as `workflows-core:phase-handoff` §4.4's *The first missing document* words a landing for the state step 2's reads found it in — on a plugin branch, the commands §4.4 gives row D or row E, whichever that branch's pull-request state selects, its merge among them; in the `$SPECS_PATH` worktree and on no plugin branch, row F's commands, in the form its HEAD test selects, any `<new-branch>` among them under the prefix the artifact's producing command hands off under (`phase-handoff` §2.2) — and never that producing command, whose re-run would author a second document rather than land the one written;
- an `unverified` row → settling `$SPECS_PATH`'s default branch, which the row's reason names;
- with every row `present` or `unmanaged`, a coverage gap → `/product-workflows:epics <the gap's epic>`, whose refine mode re-drafts that Epic's `## Contract` and `## Dependencies` — save `consumed_unproduced`, whose fix is on the producer's side: `/product-workflows:epics <the Epic targeting the row's producer>` where one exists, else `/product-workflows:epics <PRD>`, whose drafting gives the producer side an Epic of its own.

**A remedy naming `/product-workflows:epics` takes the PRD's landing first** where the PRD folder's `prd.md` is in that folder, or on a plugin branch, and not on `<default-ref>` — read with step 2's ref-existence test and plugin-branch scan; never on a specs tree that is no git repository, or for a PRD folder outside the work tree of the repository `$SPECS_PATH` stands in, where `/epics` reads the folder's own file — since `/epics` stops on a PRD the default branch does not hold, a run on an Epic gating the PRD folder above it (`/product-workflows:epics` Phase 0): the remedy is then that `prd.md`'s landing, as `workflows-core:phase-handoff` §4.4's *The first missing document* words a `prd.md`'s, and then the `/epics` run. At `epics` scope neither an `epic_target` row nor a coverage gap is returned, and `/epics` runs this check only past its own gate on `prd.md`, so its remedies read as the list above.

## Consumers (informative)

- `/create-ard` — Phase 3 proposes theme→component with §2 and writes the confirmed list to `components:` (§5); Phase 4 authors `## Contracts` when two or more are `kind: code`.
- `/epics` — §3 for the known set; Phase 5.5 with §2 and §1.1 where no ARD supplies one; Phase 5's *Contract omissions* with §1.1's `component-of`, placing each scanned cross-component call's caller where the ARD has contracts; §6 at `epics` scope for its prerequisites stop; §4 in `epic-writer`'s rules.
- `/specify`, `/design` — the Epic's target narrows the repositories and the scan; §3 decides whether `/design <PRD>` designs a flat spec and how `/specify`'s Phase 2 offers a PRD-level spec; `/design` passes §2's enumeration of the target's repository to `design-reviewer`.
- `/ready` — §6 at `ready` scope for its targets and contract-coverage tables.
- `/conformance` — §1's `<repo-slug>` to resolve each target's clone (its Phase 1 (a)); on an Epic run, §3's reading of each Epic's `target:`, and §1 and §5 for each handed component's `paths`, with its tracer handoff restating §1.1's `component-of` (its Phase 2).
- `/implement` — §3 in its picker; §6 at `implement` scope at the start of Phase 1; §1's `<repo-slug>` and §3's known set name another repository in its Phase 6 follow-ups (`followup-emission` §6), and §1's names this one in a follow-up its Phase 1 read-back finds open.
- `epic-writer` — §1 to §5; `ard-reviewer` — §5. `epic-reviewer` and `design-reviewer` apply §1, §2 and §4 from their briefs, and `readiness-reviewer` reads §6's tables, none of them loading this file.
