# Escalation rules (shared)

<!-- reference-parts
part core always
part pickers
part stops
part scan
part branch-prefix
part version-line
part review needs=version-line
alias core "§0" "A selection carries no text" "When no option is safe to recommend" "no option safe to recommend"
alias stops "Set <VAR>"
alias review "The offer to apply what a review leaves open" "A verdict that is not `BLOCK` spends neither"
-->

<!-- part: core -->
Canonical `choices:` arrays for escalation decision points. Command bodies are authoritative; where
`/document` and `/epics` differ for the same scenario, both variants are listed.

## §0 — Array shape: two to four options, and the free-text option is the harness's

**Every `choices:` array in this plugin and in every plugin that depends on it carries between two
and four options, and never authors an "Other" option of its own.** `AskUserQuestion` renders
`minItems: 2, maxItems: 4` and supplies the free-text escape itself — its own schema says *"There
should be no 'Other' option, that will be provided automatically."* A five-option array is not a
long prompt; it is a tool call the harness rejects at validation, so the run cannot present it at
all.

This replaces the rule that stood here, which said the opposite: that every array ends in
`"Other… (describe)"` and that adding one where a phase omitted it was a permitted adjustment. That
rule authored 136 duplicate options across 30 files and pushed 42 arrays past the cap, and it did it
while the file next to it insisted the arrays be presented verbatim — a rule the harness made
unfollowable.

**Two consequences, both of which the rest of `escalation-rules` now depends on:**

1. **The free-text option is unconditional.** No array can decline it. A picker that used to protect
   a closed vocabulary by *omitting* the option cannot do that any more, and must handle the answer
   instead — see *Closed-vocabulary pickers must normalise the free-text answer*.
2. **A fifth option must go somewhere else, not away.** Where an offer has more routes than four,
   `${CLAUDE_PLUGIN_ROOT}/references/next-phase-offer.md`'s *overflow rule* applies: the prose carries
   every route, the array carries the likeliest, and the run says the list is longer than the prompt
   where the dialog shows it, as that *overflow rule*'s step 3 says.

**A selection carries no text.** Choosing an option returns its label and nothing else. An option
that needs text from the operator — a name, a path, a key, a reason, a correction — is labelled
`… (you'll be prompted)` or `… (you'll be prompted for <what>)`, whatever the rest of its wording,
and choosing it is followed at once by one plain-text question asking for that text (one exception:
where *Manual fix notes — the run drafts them* has the run draft the notes, the prompt *Provide
manual fix notes (you'll be prompted)* promises is that section's picker of the draft, whose *Write
my own notes* asks the plain-text question); the run never reads the bare selection as a refusal
or as a promise the operator broke. Its label never words the
text as a promise or an instruction the selection itself would have to carry out (`— name it`,
`I'll say which`, `give the reason`, `(enter the path)`). A free-text answer in the harness's own field that already carries
the text is taken as given, and nothing is asked again. A question whose whole answer is text with
no default — a name, a URL, a reason — and no other way on is asked in plain text: never as a picker
built for it, and never with an "I'll provide it" option. **An array whose other option is a real
alternative is not built for the text, and stays** — a *Cancel* that ends the run the way the prose
after the array states, a *Skip*, a way on without the text: its text option carries the marker
above and is followed by the plain-text question, and the prose after the array — or the rule of
this reference it cites, which states it for every citer — says what each other option does. An alternative no prose handles is not a real one: write its handling there.
What this forbids is an array with no real alternative to offer, which is asked as a plain-text
question instead. A plain-text question may still name its own way out in the question itself
(`…, or type cancel`), as the *Branch prefix undetected* identity variant does, and needs no array
for it.

## Choice lists are presented verbatim

**A choice list written into a command phase is presented to the user verbatim. Its options, their
order, their wording, and the `(Recommended)` marker are not the orchestrator's to change. An
orchestrator that believes a different option is correct for this run says so in prose alongside the
list — it never edits the list.**

This rule binds every command in the family — this plugin's own and those of every plugin that depends on it — not only the ones `escalation-rules` documents. It exists because a
`/document` run presented Phase 6.5's `["Run smoke-check (Recommended)", "Skip — use the manual table
only", "Cancel"]` with the recommendation moved onto Skip, and the render gate was never exercised.

There is no permitted adjustment. Under §0 an array's options are exactly what its phase wrote, and
the free-text option is the harness's — neither is the orchestrator's to add to or take from.
<!-- /part -->

<!-- part: pickers -->
## Closed-vocabulary pickers must normalise the free-text answer

A picker whose options are drawn from a **closed vocabulary another authority fixes** has no room for
a fifth *value*: one nothing downstream can read is a state no consumer handles. These pickers used
to protect that by omitting the free-text option. **Under §0 they cannot** — the harness supplies it
whatever the array says — so the protection moves from the array's shape to the run's handling of the
answer:

**A free-text answer on one of the twelve arrays below is normalised into that array's own vocabulary,
or the question is re-asked. It is never written through as a new value.** `/document`'s image
disposition is the shipped worked example: its free text *"resolves to one of the three dispositions
above … There is no fourth disposition and no 'skip on my own judgement' path here."*

**The twelve:**

| Array | Its closed vocabulary | Owner |
|---|---|---|
| the candidate-confirmation picker, with its two-option form for an answer matching no question the package put, and its group form for an answer and the answers applied from it | `confirm` / `correct` / `reject` / `ask-the-customer`; on that form, `record-for-a-human` / `reject`, or a re-point onto a question the package put, which re-asks the candidate on the four-option form — never a freeze; on the group form — two fixed arrays, one recommending confirmation and one, where the group's root or any member carries the line saying the basis of a proposal the package showed has moved, or that no prompt says what was proposed, recommending nothing — confirm every member, or name the ones to correct, the second option marked `(you'll be prompted)` since it asks for their addresses, each named re-asked on the four-option form — never a freeze of a member not confirmed | `/product-workflows:brd-reconcile`, *Confirm every candidate* |
| the missing-reason picker | ask the customer, or freeze `status: open` | `/product-workflows:brd-reconcile`, *Confirm every candidate* |
| the propagation-sweep picker | `inherited-unchanged` / `reverted` / `reopened` / `withdrawn`; presented without `reopened` on an `[AS#n]` item or on any decision not `decided`, without `reverted` on an item whose prior position the record does not preserve or whose restored evidence the will-change rule fires on unresolved, and not presented at all on an item whose record is `superseded` or `withdrawn` | `/product-workflows:brd-reconcile`, *The propagation sweep* |
| the will-change resolution picker | the exactly three resolutions of `product-workflows:decision-register-format` §6 | `/product-workflows:brd-interview` |
| the `[SR#n]` disposition picker | `fixed` / `accepted-risk` / `escalated-to-customer` / `rejected-with-reason`; where the finding's named artifact is one this command may not change, presented with *Agreed — repaired outside this package* (`accepted-risk` with its `fixed-by:` marker) in place of `fixed`; and without `escalated-to-customer` where `product-workflows:interview-tagging` §2's test does not hold | `/product-workflows:brd-package` |
| the degradation-tier picker | `Full` / `Partial` / `Documents only` — the three rows of `product-workflows:bundle-packaging` §3 | `/product-workflows:brd-package` |
| the customer-content ruling picker | ship the package, or hold it — the two outcomes `product-workflows:bundle-packaging` §6.3's *The operator's ruling* fixes | `/product-workflows:brd-package`, once per pass that reports a hit |
| the `engagement_model` picker | `time-and-material` / `fixed-price` | `/product-workflows:prd-proposal` Phase 2, over the two shapes `product-workflows:proposal-format` §4 sections 16–18 fixes; `/product-workflows:brd-proposal` re-asks the same question over the same committed profile |
| the conflicting-answer picker | freeze this candidate / keep the earlier one / ask the customer — the one not frozen set aside as a conflicting answer, never a second freeze | `/product-workflows:brd-reconcile`, *Confirm every candidate* |
| the `/conformance` decision picker, with its PRD-run confirm form, its stale-entry form, its cluster form and its mitigation forms | `fix-code` / `amend-document` / `accept`; on the stale-entry form, mark it resolved or keep Dev's decision; on the cluster form, one of the three for every item of the cluster, or *Split* into a question per item, or a typed `Cancel`, which ends the run as the array's *Cancel* does; on a mitigation's forms, the same less `accept`, on every form and from free text — an answer that would accept, keeping or confirming Dev's `accept` included, is normalised into no option and asked again — never a fourth decision | `/dev-workflows:conformance`, *The walk* |
| the plan-conflict ruling picker | the finding governs and the plan is revised to it / the fix is applied and the plan text kept, the deviation logged — the two rulings a `review-fixer` `DEFERRED — plan-conflict` finding waits on; never a third | `/dev-workflows:implement`, Phase 3B step 7's review-fixer sub-step |
| the contract-answer confirmation picker, with its two-option re-read form for an entry a `--contract @<record>` run takes from a record already on file | `confirm` / `correct` / `drop` — *Correct it* asks for the shown item to re-enter, and the entry is put again; on the re-read form, `confirm` / `leave`; on either, a typed `cancel`, which aborts the walk with nothing written, as the walk's preamble names it in each question's text; never a freeze of an entry not confirmed as shown, and never another outcome | `/product-workflows:brd-reconcile`, *Contract mode* |

**The eighth is the one whose value is re-read as configuration by later runs of the same commands**,
which is why it is here rather than left to the command: the answer is written to a committed
`proposal-profile.yml` and loaded again on every later run of **both** proposal commands, to choose
which of `product-workflows:proposal-format` §4's two section shapes to render — so a third value
written through would be re-read indefinitely by two commands with no shape to render for it. It is
never consumed once and closed.

**Outliving its own run is not what distinguishes it, and eight other rows falsify that weaker
property** — it was claimed here once and was wrong. Row 5's `[SR#n]` disposition is read by a later
run of a **different** command, as the defect-remediation sweep's third source
(`product-workflows:proposal-format` §7). Rows 1, 2, 4, 9 and 12 write into `decisions.md`, whose frozen
`[VD#n]`s and `[CD#n]`s are read on later runs by `/create-prd`, `/create-ard` and `/specify`, each
filtering them by altitude. Row 3's disposition is written onto a dependent BRD's register row and
read there the same way. Row 10's decisions are written into `_conformance.md` and read back by later runs of `/conformance` (`dev-workflows:conformance-format` §5). Every one of those is a **record** of what was decided, read back as evidence
about one finding or one requirement; only the eighth is a **setting** that shapes what a later run
renders. Rows 6, 7 and 11 are the three genuinely spent inside their run — row 6's tier is recorded as a
fact about that dated bundle, never reloaded to shape a later one, row 7's ruling binds the
passes of the run that took it and reaches the run's final report as an outcome line, nothing later
reading it back, and row 11's ruling binds that run's fix and re-review, reaching its report as an
assumption. So check the property in every row before claiming one, rather than checking that
the row is in the table.

The eighth also has a **second route to the same field** — the proposal-profile confirmation
picker's *Correct a field* option, in both commands — and that route is normalised the same way.

**The first three, the ninth and the twelfth are load-bearing beyond tidiness, and the reason is worth carrying.** They are the
pickers through which a customer's authority enters the decision register, and D14 exists because
**normalising prose into a register row is inference, and promoting inference to customer authority
silently is the one way that workflow could fabricate a mandate the customer never gave.** A free-text
entry on a picker about what the customer decided is a box into which something that is neither their
decision nor a refusal of it can be typed and then frozen as theirs — the exact route D14 closes,
re-opened by an adjustment made in good faith against `escalation-rules`. A rule contradicted by its own
authority is not a rule, so the carve-out is written here, by name, rather than left to each command
to assert against a reference that overrules it.

**No operator is trapped, and the reason is no longer `Cancel`.** Three of the first nine carried a
trailing `Cancel` until the four-option cap was enforced, and it was dropped from each — a fifth slot
the harness would not render. The escape that replaces it is the free-text option, which is always
present and, on these twelve, is normalised rather than frozen. The tenth keeps its `Cancel` within the cap on every form but its cluster form, whose four slots hold the three decisions and *Split*: there the exit is the free-text answer, a typed `Cancel`, which the walk's preamble names above the first question and which ends the run as the other forms' *Cancel* does. The second keeps one too, labelled for what it does: it returns the candidate to the first's four options rather than aborting, so it adds no value to that picker's vocabulary. The twelfth carries none on either form: its exit is a typed `cancel`, which every question of its walk names in its own text and which aborts the walk, freezing nothing. Where aborting has a consequence the
operator must see before choosing, the command states it in the prose introducing the walk rather
than in an option: `/brd-package`'s and `/brd-reconcile`'s walks both do.

**This list is closed, and it is not a licence to prune elsewhere.** It marks where a free-text answer
needs *normalising*, not where an array may be shortened; §0's cap binds every array equally.
<!-- /part -->

<!-- part: core -->
## The `(Recommended)` marker is unconditional

**A `(Recommended)` marker applies whenever its list is shown.** A marker that carries its own
condition — `(Recommended for <case>)`, `(Recommended if <case>)` — is malformed: it hands the user
the gate the command was supposed to evaluate, and it cannot be honoured verbatim by an orchestrator
that must not edit the list. Write it one of two ways instead:

- the condition **gates the prompt** (the list is only shown in that case) → the marker is a plain
  `(Recommended)`; or
- the condition **lives in the option's own description** → the list carries no marker at all.

A **reason** annotation is not a condition and is fine: `(Recommended — <why>)` states why the option
is recommended, unconditionally, and is honoured verbatim like any other marker (`/document`
Phase 5 and `/epics` Phase 1 both use it).

**A marker the command resolves through a placeholder is not a violation of this rule, and it is not
an edit to the list.** Where which option is recommended varies per showing, the array may carry a
placeholder the command substitutes — `/brd-split`'s Phase 4 walk writes `<recommended>` on each of
its dispositions and resolves it, per row, to `(Recommended — <why>)` on one and to the empty string
on the rest. That is substitution, exactly as `<BRD-KEY>` and `<merge-clause>` are substituted in
the same strings (`references/next-phase-offer.md`'s *Resolving this placeholder is not a rewording*), and it is the mechanism this section's first
bullet asks for: the **command** evaluates the condition and prints a bare, reasoned marker, rather
than printing the condition for the user to evaluate. What stays forbidden is the orchestrator
deciding a marker belongs somewhere the command did not put a placeholder.

When no option is safe to recommend across the runs that reach a prompt, omit the marker and say so
beside the list, in the question's own text, where the dialog shows it — never only in prose printed
before the prompt (`/document` Phase 5.6 omits it so for its per-occurrence image review).

This rule binds every command in the family — this plugin's own and those of every plugin that depends on it — not only the ones `escalation-rules` documents.

## When a choice list fires

**A choice list blocks whenever it is shown.** Presenting one and continuing without an answer is never
correct — the list *is* the wait.

**A list is shown only when its firing condition holds.** A list with no written condition is shown
every time its phase runs. That is the default, and it is the right default for most phases.

**A list written for a question whose answer is already determined is a defect**, not a formality — it
spends a user turn on a prompt with one plausible answer. Where the answer is determined on some runs
and open on others, write the firing condition and keep the list for the runs where it is open.

**The inline-confirmation form.** When the answer is determined, state the resolution in one line that
names what was resolved and how to correct it, then proceed without waiting:

```
Reading this as a <type> — say so if it's actually a <other-type>.
```

An inline confirmation is **not** a choice list: it carries no `choices:` array, it never waits, and the
run continues on the stated resolution. It is the correct form wherever a phase would otherwise ask a
question with one plausible answer.

This rule governs only *whether* a list is presented. Option wording, option order, and the
`(Recommended)` marker are governed by *Choice lists are presented verbatim* and
*The `(Recommended)` marker is unconditional*, and are untouched by it.

This rule binds every command in the family — this plugin's own and those of every plugin that depends on it — not only the ones `escalation-rules` documents.
<!-- /part -->

<!-- part: stops -->
## key dir not found

`choices: ["Re-enter key (you'll be prompted)", "Cancel"]`

Used when the address resolved to no folder — `resolve-address` returned `status: absent`, or a
folder that resolved earlier in the run is gone when a later phase reads it. *Re-enter key* is
followed by one plain-text question for the key, which is read and resolved as the original address
was (`workflows-core:addressing` §1, §3). *Cancel* ends the run there, the stop standing as it
would with no list.
**A folder that is there is never this case, whatever it holds**: re-entering a key that resolved
cannot help. A command that stops on what such a folder holds — a BRD container, a folder placed at
no level, a PRD folder carrying no key, a PRD folder with no `prd.md` — raises a named stop of its
own instead, as `/document`'s and `/release-notes`' `*_BRD_NOT_SLICED`, `*_FOLDER_NOT_PLACED`,
`*_PRD_NO_KEY` and `*_NO_PRD` do. (The
folder read is an inline step each command performs, not an agent returning a status — this rule
described a dispatch that no longer exists.)

## Required path environment variable unset

`choices: ["Set <VAR> (you'll be prompted for the path)", "Cancel"]`

Used when a command stops — or, for `REPOS_PATH`, asks — because a path environment variable it
requires is unset, or resolves to nothing that exists. `<VAR>` is that variable's own name, written out — the list names the variable
the run is missing, never a generic placeholder. *Set <VAR>* is followed at once by one plain-text
question for the path (§0, *A selection carries no text*); the answer — for `REPOS_PATH` one
directory or a colon-separated list — is carried as `$<VAR>` for the rest of the run once it names
an existing directory (for a list, once one of its entries does), and the question is asked again
where it does not. *Cancel* ends the run there, the stop standing as it would with no list, save
where a citer below says otherwise.

`/brd-intake` (Phase 0 step 5), `/prd-ground` (Phase 0 step 3 for `SPECS_PATH` and Phase 0 step 7
for `REPOS_PATH`), `/brd-split` (Phase 0 step 2, and for `REPOS_PATH` Phase 7's *Ground now*
step 2, borrowing `/prd-ground`'s step 7, where *Cancel* drops the continuation rather than
ending the run), `/brd-interview` (Phase 0 step 3), `/brd-package`
(Phase 0 step 3), `/brd-reconcile` (Phase 0 step 3), `/frames` (Phase 0 step 0), `/prd-proposal`
(Phase 0 step 1), `/brd-proposal` (Phase 0 step 1), `/idea` (Phase 0 step 1),
`/security-workflows:scan` (Phase 0 step 3, on every run), `/implement` (Phase 0
*Address resolution*, on a `<KEY>` address only), `/document` (*Mode detection*, keyed mode on a
`<KEY>` address only, and for `REPOS_PATH` keyed mode's Phase 0 step 3a on a run whose
implementation record holds no block, its Phase 1 otherwise), `/release-notes` (Phase 0
step 1, on a `<KEY>` address only, and for `REPOS_PATH` Phase 1, with diff grounding on),
`/conformance` (Phase 0 step 2), `/vuln` (Step 0, on an `@<path>` address only), `/ready` (Phase 0 step 2), `/create-prd` (Phase 0 step 2b),
`/update-prd` (Phase 0 step 2), and — for `SPECS_PATH` and `REPOS_PATH` both — `/design` (Phase 0
step 2, and Phase 1 step 4), `/specify` (Phase 0 step 2, and Phase 1 step 4), `/create-ard` (Phase 0
step 2, and Phase 1 step 3) and `/epics` (Phase 0 step 0a, and Phase 1, with code examination on)
cite this rule by name. **`REPOS_PATH` is
asked for only where no entry of `${REPOS_PATH:-/workspace}` — for `/prd-ground`, of its `--repos-path` value where one is given — is an existing directory**: a value
that resolves is used without a question, and `/design`, `/specify`, `/create-ard`, `/epics`,
`/document` and `/release-notes` print it on a `Repos:` line instead. **Where a citer's run can go on
without code, its array carries that run's own way on between the two options** — `/specify` *Proceed without code scan*, `/create-ard` *Ground only the
confirmed-mounted set (record the rest as open questions)*, `/epics` *Turn code scan off — produce
Epic drafts from PRD content alone*, `/document` *Proceed without the repos — PRD-only for every
repo*, `/release-notes` *PRD content only* — and no option is marked; `/design`, `/prd-ground` and
`/brd-split`'s *Ground now* cannot run without code, and keep the two-option list. A citer this rule
does not name for `REPOS_PATH` requires `SPECS_PATH` alone (`/idea --ground-code` reads
`${REPOS_PATH:-/workspace}` with its default and never stops on it; a `$DOCS_PATH` that does not
resolve only skips documentation grounding, or, in `/document`, one rung of its docs-repository
ladder, and stops nothing). **State the set by its
property, not by counting from the end of the list, nor by naming a subset**: the clause read "for
the last four" until the list grew, at which point it silently described a different set, and a
named subset that replaced it then left `/brd-split` and `/brd-intake` out of it. Derive the set
rather than trusting this list:
`grep -rl 'Required path environment variable unset' plugins/*/commands/*.md`, run from the
repository root. For `SPECS_PATH` it is a stop, not a degradation: there is no "continue without
it" option, because that path is where the run's inputs and outputs live. `REPOS_PATH` holds only
code a run reads, which is why a citer whose run can go on without it offers that way on. No
command offers *Set <VAR>* without naming this rule in the same paragraph — `scripts/check-docs.sh`
check 23 holds that, so a command never carries a typed path on its own terms; a citer uses the list
written here, save the `REPOS_PATH` way on, which this rule gives a citer whose run can go on
without code.
<!-- /part -->

<!-- part: scan -->
## Repo resolution — specifying a different absolute path

In every *Repo unresolved (zero matches)* variant, and in *Repo missing (after resolution)*,
*Specify a different absolute path for this repo* is followed by one plain-text question for the
path, which the citing command takes as that repo's clone the way its own text after the array says;
a path that is not a directory is asked for again.

## Repo unresolved (zero matches) — /document

`choices: ["Skip and continue without its refs", "I'll clone it — wait", "Cancel", "Specify a different absolute path for this repo (you'll be prompted)"]`

Used in `/document` Phase 4 when a repo slug has zero matches in the
slug→clone map. The first option names **refs**, not PRs: that command builds
its `refs[]` from `implementation.md` and the `git log --grep` scan beside it,
and reads a pull request only as the commits a merged one landed (`/document` Phase 4 step 1).

## Repo unresolved (zero matches) — /epics

`choices: ["Skip and continue without this repo's scan", "I'll clone it — wait", "Cancel", "Specify a different absolute path for this repo (you'll be prompted)"]`

Used in `/epics` Phase 4 when a repo slug has zero matches in the
slug→clone map.

## Repo unresolved (zero matches) — /prd-ground

`choices: ["Skip and continue without this repo", "I'll clone it — wait", "Cancel", "Specify a different absolute path for this repo (you'll be prompted)"]`

Used in `/prd-ground` Phase 1 step 3 when a repo the operator named has zero matches in the
slug→clone map. Same options, same order as *Repo unresolved (zero matches) — /epics*; the first one drops
"'s scan" because this command grounds a claim against a repository rather than scanning one for
capabilities, and skipping it leaves that repository's claims ungrounded rather than unscanned.

## No repos derivable — /epics

`choices: ["List repos to scan manually (you'll be prompted)", "Proceed without code scan", "Cancel"]`

Used in `/idea` Phase 2.6 when the proposed theme → repo mapping is empty (no
theme matches any mounted repo), in `/specify` Phase 3 step 1 when its candidate list is empty,
and, in the form below, in `/epics` Phase 4 when the final resolved repo list is empty (every repo was skipped or
missing — "Use case B with no repos derivable"). The `— /epics` suffix on this heading is
historical — `/epics` was its first citer — not a scope restriction; the rule serves every
command whose repo set comes up empty this way, `/idea`, `/specify` and `/epics` among them, and any future
citer with the same empty-repo-set shape uses it too. *List repos to scan manually* is followed by one plain-text question for the
repositories' names, each resolved as the citing command resolves a derived one. *Cancel* ends
the run, on this list and on the `/epics` and `/prd-ground` forms below.

In `/epics` Phase 4 step 3 the first entry asks no plain-text question but puts a picker:
`choices: ["Choose repos to scan", "Proceed without code scan", "Cancel"]`

*Choose repos to scan* is followed by `/epics` Phase 1's repository picker — the session's own
repository first, recommended, where one stands, then the clones under `$REPOS_PATH`, capped as
`workflows-core:epic-picker` *The cap* says of a picker built from a listing, beside *Turn code
scan off*, which is this list's *Proceed without code scan* — and each name it takes, the
harness's free-text option taking any other, is resolved as a derived one. In a live `/epics` run
the plain-text question was easy to overlook from inside the very repository the run should have
scanned. The label carries no `(you'll be prompted)`, since what follows it is a picker, not the
plain-text question §0's marker promises.

In `/prd-ground` Phase 1 step 4 the *Proceed without code scan* entry is omitted:
`choices: ["List repos to check manually (you'll be prompted)", "Cancel"]`

and *scan* reads *check*, for the reason *Repo unresolved (zero matches) — /prd-ground* gives. The dropped
option is not a shortening: grounding has nothing to check a claim against without at least one
mounted repository, which is why that command already refuses to start with none
(`/product-workflows:prd-ground` Phase 0 step 7) — an option offering to proceed anyway would name an
outcome the command cannot deliver.

## Repo missing (after resolution)

`choices: ["Skip this repo", "I'll clone it — wait", "Specify a different absolute path for this repo (you'll be prompted)", "Cancel"]`

Used when a diff-summarizer or code-scanner batch returns `REPO_MISSING` at
Phase 5 after Phase 4 already checked, in `/idea` Phase 2.6, which has no
earlier check, in `/implement` Phase 1.7, and in `/docs-workflows:docs-write` twice: at its Phase 1, before any scan, where a source repository resolves by neither its recorded path nor its origin, and at its Phase 4 on `REPO_MISSING`; and in `/docs-workflows:docs-verify` at the same two points, at its Phase 2 and its Phase 5; and in `/docs-workflows:docs-capture` at the same two points, at its Phase 1 and its Phase 5. `REPO_MISSING` means `repo_path`
is not a directory, **or** it holds no `.git` of its own, or the clone's `origin` slug does not match
`repo_url_slug`, or it has no `origin` to compare — the agent's note says which,
and in the last three the directory exists; *Specify a different absolute path for this repo* is the
option that resolves those three, which the previous list had no answer
for at all. Present this choice per affected repo. No `(Recommended)` marker —
which option is right depends entirely on why the repo is absent.

## Stashing the user's changes

**Nine stash choices run this procedure**: the Stash choice of § *Dirty working tree*, and the
"Stash … and continue" choices of the documentation commands that branch a repository they write
into (`/document` Phase 6.2's two, `/docs-profile` Phase 5, `/docs-init` Phase 2.5, `/docs-brand` Phase 7, `/docs-write` Phase 3, `/docs-verify` Phase 4 and `/docs-capture` Phase 4, through `docs-workflows:finish-and-handoff` §6.2). `/implement` and `/upgrade` keep their own: each records a `stash_ref` that
`dev-workflows:code-handoff` reads; `/vuln` never stashes.

1. **Stash under a name no other run shares**, reading the stash ref on both sides of it:
   `git -C "<repo>" rev-parse -q --verify refs/stash` (empty where there is none), then
   `git -C "<repo>" stash push -u -m "<command> <KEY>: <why> <UTC timestamp>"`, untracked files
   included, since `status --porcelain` counts them, then the same `rev-parse` again. A caller that names a pathspec appends it to that push after `--`, so the stash takes only the paths it names: `/docs-workflows:docs-write`, `/docs-workflows:docs-verify` and `/docs-workflows:docs-capture` name `. ':(exclude).dev-workflows/unfinished'`, so that a stash never takes the files of a unit an earlier run did not commit. **Where the run's own redaction rewrote a docs profile in `<repo>`** (`docs-workflows`' `docs-profile-schema.md`, *Redact before reading*), the push also leaves it out, `':(exclude).dev-workflows/docs-profile.yml'` appended after the caller's pathspec, or after `-- .` where the caller names none, so that the profile keeps its redacted form and no stash holds it.
   `<KEY>` is the run's key, or its command name alone where it has none. Never a bare `git stash`. **Where the
   ref did not change, nothing was stashed** — git prints `No local changes to save` and exits 0 on
   a clean tree — so record nothing and say so. Where the choice was § *Dirty working tree*'s, present that choice again rather than re-dispatching: what stash cannot take (changed content inside a submodule) keeps the tree dirty, and a re-dispatch would only return `DIRTY_TREE` again. Anywhere else, go on as the choice says. **Where the push exits
   non-zero** (`You do not have the initial commit yet` on a repository with no commit), report
   git's message and present the choice that led here again.
2. **Record it at once**: its commit — the entry `git -C "<repo>" stash list --format='%H %gs'`
   lists with this run's message, which no other run shares, where `stash@{0}` may already be
   another session's — and where HEAD stood when the run reached the choice — `git -C "<repo>" branch --show-current`, or, where that prints nothing (a detached HEAD) or a name outside `read-only-repos.md` §3's *Branch names* class, which counts as detached, `git -C "<repo>" rev-parse HEAD`. A caller that has already moved HEAD records
   where it stood before the move, and passes that.
3. **Never apply or pop it.** The run then moves HEAD — a switch, a pull, a new branch — and the
   changes belong where they were made.
4. **Name it wherever the run ends** — its final report, or the stop message of a run that ends
   early, a later repository's *Cancel* included; a run inside another (`/docs-profile --inline`
   inside `/document`) hands the record back, and the outer run names it — by its message, with the
   commands that restore it: `git -C "<repo>" switch <branch>` (`switch --detach <commit>` where HEAD was detached), then
   `git -C "<repo>" stash apply <stash commit>`, and once the result is checked,
   `git -C "<repo>" stash drop <ref>`, `<ref>` being the `stash@{<n>}` that
   `git -C "<repo>" stash list --format='%gd %H'` pairs with that commit. **By commit, never by
   index**: the stash stack is shared by every worktree and session, and each later stash shifts
   every index under it.

## Dirty working tree

`choices: ["Stash changes and retry this repo", "Use the checkout as it stands — no fetch, switch or pull", "Skip this repo", "Cancel"]`

The question's own text names the repository and each dirty path, one `git -C <repo> status --short`
line each, read by the run itself since `DIRTY_TREE` carries no paths: every choice turns on them
(`${CLAUDE_PLUGIN_ROOT}/references/epic-picker.md`'s *The cap*).

Used in `/document` Phase 5 when a diff-summarizer returns `DIRTY_TREE`. `/create-ard`, `/design`,
`/release-notes` and `/implement` (Phase 1.7) cite this rule by name without reproducing the list,
so per the "Choice lists are presented verbatim" convention they use the list written under
this heading; `/epics` (Phase 5) and `/specify` (Phase 4) reproduce the same list inline. **`/docs-audit`,
`/docs-write` (Phase 4), `/docs-verify` (Phase 5) and `/docs-capture` (Phase 5) reproduce a list without the second choice**, and each says why: a
coverage denominator, a page, or a process's skeleton is a claim about the product as it ships. A new citer that reproduces a list inline states which one it uses.

**The uncommitted changes are the user's, in a repository the run only reads, so no choice commits,
pushes or discards them.** Each choice does exactly this, and **the answer holds for the rest of the
run**: a later dispatch to the same repository — a second scan round — is made the way the answer
left it, and asks nothing, save a Stash that stashed nothing (§ *Stashing the user's changes* step 1).

- **Stash changes and retry this repo** — stash per § *Stashing the user's changes*, then
  re-dispatch the agent for this repo unchanged.
- **Use the checkout as it stands — no fetch, switch or pull** — re-dispatch the agent for this repo
  with its refresh off: `code-scanner` with `refresh.pull` and `refresh.switch_to_default_branch`
  false, `diff-summarizer` with `refresh.fetch` and `refresh.pull` false. Neither then changes the
  repository. **`code-scanner` reads the working tree as it is**, so a line it cites may be one no
  commit holds: the run's final report says so per repository —
  `<repo>: read as it stands at <prep.branch_at_scan> @ <git -C "<repo>" rev-parse --short HEAD>, with uncommitted changes`
  — and an ARD, specification, design or Epic the run writes says the same where it names the code
  it was grounded on (an ARD's `## Grounding findings`). **`diff-summarizer` diffs the refs the
  clone already holds**, which may be behind `origin`; the final report says
  `<repo>: read without a fetch`.
- **Skip this repo** — the run goes on without it, and its report names the repository skipped.
- **Cancel** — the run ends, naming any stash it took.
<!-- /part -->

<!-- part: branch-prefix -->
## Branch prefix undetected

`choices: ["Use `<fallback>` (default for this command)", "Use my initials (you'll be prompted for them)"]`

Used by every branch-creating command (`/implement`, `/document` (keyed mode only — a direct-mode run creates no branch), `/docs-profile`, `/docs-init`, `/docs-brand` standalone, `/docs-write`, `/docs-verify`, `/docs-capture`, `/upgrade`, `/vuln`, and `/promote-decisions` for its branch in the architecture repository) when the `branch-naming.md` §2 identity ladder — `$GIT_USER_INITIALS`, `git config user.initials`, then inference from existing branches — yields nothing. `<fallback>` is that command's own default (`feat/`, `docs/`, `fix/`, `chore/`).

**Identity variant.** When the value is filling an **identity** placeholder in a convention documented by the repo itself (`<your-name-or-initials>`, `<user>`, …), the fallback choice is omitted — a generic prefix is not a name, and the documented convention requires a real identity — and so is the picker: an answer that is text with no default is asked in plain text, its way out named in the question (§0, *A selection carries no text*), as `branch-naming.md` §2.5 asks it, in one prompt whose opening line names the convention:

`"This repo's documented convention starts the branch with your name or initials, and I couldn't infer one. Enter your initials (lowercase; 2–8 characters from [a-z0-9-], starting with a letter or digit, e.g. `iv-gu` or `ivgu`), or type `cancel`:"`

A `cancel` answer — or a blank one, where the host sends it — ends the run before any branch is created, as *Cancel* does elsewhere. After *Use my initials*, prompt for the value with: `"Enter your initials (lowercase; 2–8 characters from [a-z0-9-], starting with a letter or digit, e.g. `iv-gu` or `ivgu`):"`. Either way, then suggest, without persisting, `GIT_USER_INITIALS` or `git config --global user.initials`.
<!-- /part -->

<!-- part: scan -->
## Refresh blocked

`choices: ["Continue with current local state", "Skip this repo", "Cancel"]`

Used in `/document` Phase 5 when a diff-summarizer returns `REFRESH_BLOCKED`. `/create-ard`, `/design`,
`/docs-audit`, `/docs-write`, `/docs-verify`, `/docs-capture`, `/release-notes` and `/implement` (Phase 1.7) cite this rule by name without
reproducing the list, so per the "Choice lists are presented verbatim" convention they use the
list written under this heading; `/epics` (Phase 5) and `/specify` (Phase 4) reproduce the same list
inline. **`/docs-audit`, `/docs-write` (Phase 4), `/docs-verify` (Phase 5) and `/docs-capture` (Phase 5) reproduce a list without *Continue with current local state* after a read by ref of the session's own repository — `/docs-write`, `/docs-verify` and `/docs-capture` after one of the documentation repository each commits to, too**, and each says why: a coverage denominator, a page, or a process's skeleton is a claim about the product as it ships, which that checkout's branch is not (`workflows-core:scan-refresh` §6 lets a fixed-policy caller leave it out). A new citer that reproduces a list inline states which one it uses.

## Read-only mount — ref stale or diverged

`choices: ["Scan released code at `<ref>` (Recommended — cites shipped behavior)", "Cancel — refresh on the host (`git -C <path> fetch`) or re-mount read-write, then re-run"]`

Used when `code-scanner` or `diff-summarizer` returns `prep.read_only: true` **and** either `prep.ref_committed_at` is more than 14 days old or `prep.head_divergence.ahead > 0`, per `${CLAUDE_PLUGIN_ROOT}/references/read-only-repos.md` §5. Present per affected repo. Neither agent accepts a parameter that points a read-only mount's scan at its working tree or at a branch — `code-scanner`'s `refresh.read_default_by_ref` reads only the default ref, and changes nothing on a read-only mount — so a user who genuinely needs the unmerged working tree says so through the harness's free-text option (§0), because scanning an unmerged tree is what caused this feature's original defect: released behavior cited from unreleased code.

A read-only mount is not a failure and does not use the `Refresh blocked` list: the scan proceeds at `prep.scanned_ref`. This prompt exists only because the container cannot fetch, so refreshing the clone is an action only the user can take on the host.

The condition gates the prompt, so the `(Recommended — <why>)` reason annotation is well-formed under *The `(Recommended)` marker is unconditional*.
<!-- /part -->

<!-- part: version-line -->
## A recorded verdict names the version it was taken against

**The review cap assumes a fix cycle only removes defects, and three live runs proved otherwise.** On
each, the fix applied after a BLOCK **introduced** something the re-review then found — and by then
the one-fix-cycle-plus-one-re-review budget was spent, so the run's choice was to ship a known defect
or to fix it and leave the final text unreviewed. Both branches end the same way: the verdict on
record was reached against a version of the artifact that is no longer the one on disk, and nothing
says so. A reader meets a `PASS` beside a file the `PASS` never saw.

**Every command that records a review verdict states what that verdict was taken against**, and where
**any** edit followed it — a `MAJOR` fix applied inline, a decision the user settled at a finding's question, an escalation's manual fix notes, a deferred
finding written into the artifact, a style pass, a resumed verify step — the final report says so
plainly and names the edits. One line: *"`<verdict>` was reached before <the edits>, which followed
it; the current text has not been reviewed."*

**The line names by id what an edit changed in substance, apart from what it only reworded.** Where
an edit after the verdict changed what an identified item says — an `[AD#N]` decision or its Rule, a
contract row, a criterion or test case (`[Uxx]`, `[ACxx]`, `[TCxx]`), a PRD's `[FR#N]` or `[AC#N]` —
the line adds *"Changed in substance since: <each id>"*, and an edit that changed the substance of
text carrying no id names its section; an edit that changed only wording is counted among the edits
and listed nowhere else. A reviewer of the pull request then checks exactly those, where *"the
current text has not been reviewed"* alone left them diffing the whole artifact: three live runs —
an `[AD#2]` lookup changed after a capped re-review, ten edits applied after a `PASS WITH
RECOMMENDATIONS`, post-review `MINOR` edits to a design — each shipped with that line and no list.

**The line also goes into the pull request of a specs-repository handoff, and into a session record.** A command that hands a reviewed artifact off in its specs-repository handoff puts the verdict in the handoff's `body_facts`, and the pull request is what a reviewer reads before merging: there the verdict carries this line, and every finding the run leaves open is listed beside it with its severity. A session record the command keeps (`/specify`'s `_session.md`, `/design`'s `_design-session.md`) records the verdict with the same line. A live `/specify` run had to work out both places for itself.

**Which commands record a verdict is derived, not listed, and a phrase grep is not the derivation.** The set
was first taken from the commands carrying the literal *"one fix cycle + one re-review"* cap, which
missed `/vuln` and `/upgrade` — both run one fixer pass and one re-review, both edit afterwards
through a resumed verify step, and `/upgrade`'s own results table carries a `Review` column. The test
is behavioural: **a command records a review verdict, and anything it does afterwards can change what
that verdict was about.**

**Once the cap is spent, this is deliberately a reporting rule and not another cycle**, for every command, save that a command that dispatches `overlap-reader` — `/design`, `/specify` and `/update-spec` — first has it read, once, the edits answering the last review and the decisions settled at its questions (*The read after the last review*, which part `review` holds); that read is not a review and raises no cap. Raising the
cap trades one unreviewed version for a later one and has no fixed point, since each new review can
find something the previous fix introduced. What actually costs the reader is not the unreviewed
edit — a run has to stop somewhere — but believing the verdict covers it. Saying which version it
covers costs nothing, cannot itself introduce a defect, and leaves the decision about the residue
where it belongs — with the user. Where that read ran, the version line names it and the number of conflicts it returned, zero included, names each edit answering one of those conflicts as read by nothing further, and still says the verdict predates the edits. **Where no edit followed the verdict,
say that too**, so a clean run reads as checked rather than as unreported. A run whose verdict was
not `BLOCK` has not spent the cap. Two offers can follow such a review, each under a rule of its own that part `review` holds and that names the commands making it: *Findings a review leaves open — the offer to apply them*, which puts the residue to the user, and *Edits after a verdict that is not BLOCK — the unspent re-review*, which offers the re-review the cap still holds.
<!-- /part -->

<!-- part: review -->
## Findings a review leaves open — the offer to apply them

**A finding the gate does not fix is a defect the run knows of, and shipping it is the user's
decision, not the run's.** Under the cap a `MAJOR`, `MINOR` or `NIT` finding carries no mandatory
fix, and nothing offered to apply a re-review's. A live `/design` run applied a first review's
findings at the user's choice, and one fix wrote a namespace-wide restart into the design's rollout
that would also have restarted its databases and a data-wiping sidecar. The re-review found it as a
`MAJOR` with the cap spent, and the run asked to open the pull request without naming it, saying
only in its final report, after the pull request was open, that it had to be fixed before merging.
The user merged, and the fix took a second pull request.

**So, after each review the gate takes whose verdict is not `BLOCK` — the first review or the
re-review, or, where the command triages, one the run goes on from as from such a verdict at a
triage settle prompt's **Proceed** (`workflows-core:finding-triage` § When triage empties the
survivor set, § On re-review) — and before whatever follows it, where it leaves open at least one finding whose fix is only an edit, or, in a command of the asking set below, at least one whose fix needs a decision the run does not have, act on them once. Where at least one finding whose fix is only an edit is open, offer once to apply those:**

`choices: ["Apply them (Recommended)", "Go on without applying them — they stay in the final report and the pull request"]`

**The question's own text lists the findings, one line per finding** — its severity, where it is,
and what the edit would change — and says whether a re-review remains. It never points at a list
printed elsewhere ("listed above"): text a run prints before a question can stay in its thinking,
and two live offers made after a re-review asked about findings no text had shown, one of them as
"listed above". **Left open** means not applied, not overridden and not dismissed; where the
command triages, a finding its triage marked unverified is never applied (`workflows-core:finding-triage` § The step), here as anywhere; and the re-review's offer carries every finding of the first
review still open beside its own, save one whose decision the user left open at its question, which is not put to them again. A free-text
answer naming some of the findings applies those.

- **Taken**, each edit is the orchestrator's own, read against what it overlaps (*An inline fix is
  read against what it overlaps*, below) before anything follows — save in `/implement`, whose
  orchestrator edits no source: there the edits are `review-fixer`'s, after the first review in that
  review's one fixer pass and after the re-review in one pass more (its Phase 3B step 7). After the
  first review the unspent re-review offer (*Edits after a verdict that is not BLOCK — the unspent
  re-review*, below) follows, after the asking set's decision questions (next paragraph) too, so a
  re-review taken there covers the decisions settled at them as well; after the re-review no review
  follows, and the version line above names these edits, which a command that dispatches `overlap-reader` has it read first (*The read after the last review*, below).
- **Declined**, the findings stay open, listed in the final report and the pull request, as the
  option says.

**A finding whose fix needs a decision the run does not have is no edit, and the offer does not apply
it.** The **asking set** — `/create-prd`, `/update-prd`, `/create-ard`, `/specify`, `/update-spec`
and `/design`, each a grill that settles decisions of this kind with the user — puts each such finding to the user
in a question of its own, as *A decision a finding needs — one question per finding* (below) says:
after the offer is answered, whatever the answer, *Go on without applying them* included, since each
question carries its own *Leave it open*; and where no finding whose fix is only an edit is open, no
offer is made and those questions alone are asked. In the asking set the offer's own text says that
each such decision follows as a question of its own. Every other command records such a finding where
*A finding left open that needs a decision is recorded in the artifact* (below) names the command, and
otherwise lists it in the final report and the pull request.

**It is not a fix cycle and raises no cap**, and neither are the asking set's decision questions:
neither dispatches a review — `/implement`'s `review-fixer` pass after the re-review is no second fix
cycle, since no review follows it — and what the cap allows after either is exactly what it allowed
before. Used by the commands that fix inline —
`/create-prd`, `/update-prd`, `/create-ard`, `/specify`, `/update-spec` (which acts on its verdict as
`/specify` does), `/design`, `/prd-proposal` and `/brd-proposal` — by `/epics`, whose orchestrator applies the offer's edits itself after its first
review and its one re-review, since `doc-fixer`, which takes its `MAJOR` findings whose fix is only
an edit, takes no `NIT` —
and by `/implement`, through `review-fixer`, after its first review and its one
re-review, never after its review of the Phase 3.5 delta, whose edits would follow its tests.

### A decision a finding needs — one question per finding

**A finding whose fix needs a decision is the grill's to settle while the person is there, not the
final report's.** Three live `/specify` runs each wrote two or three product decisions a review raised
as open questions after the last review, without asking — one specification ended with four, three
of which the person could have answered on the spot — and `/design`, which writes no open question,
could only list its own in the final report.

**So a command of the asking set puts each finding whose fix needs a decision the run does not have
— where the command triages, a survivor of its triage — to the user, one question per finding:**

`choices: ["<option 1><recommended>", "<option 2><recommended>", "<option 3><recommended>", "Leave it open"]`

- **The question's own text names the finding** — its severity, where it is, and the decision it
  needs — and never points at text printed before it, for the reason the offer above gives.
- **The options are the reviewer's** for that decision; where the reviewer gives none, the run drafts
  the answers as its grill would. One to three are carried, so the array holds two to four options
  (§0); where there are more than three, the array carries the three likeliest, the question's own
  text lists them all, and a free-text answer may name one the array does not carry.
- **`<recommended>` resolves per showing**, as *The `(Recommended)` marker is unconditional* lets a
  placeholder resolve: to `(Recommended — <why>)` on the option the reviewer or the run recommends,
  and to the empty string on every other. Where neither recommends one, every placeholder resolves
  to the empty string and the question's own text says that no option is recommended.
- **The last option is always *Leave it open*.**

A finding the command's triage marked unverified is never asked: it stays open, recorded where *A
finding left open that needs a decision is recorded in the artifact* names the command and otherwise
listed in the final report and the pull request, as any finding left open is.

An option, or a free-text answer that settles the decision, is applied as an edit, read against what
it overlaps (*An inline fix is read against what it overlaps*). A free-text answer that settles
nothing is asked once more, and a second that settles nothing is taken as *Leave it open*. In a
`BLOCK`'s fix cycle, which *A BLOCK review's other findings — folded into its fix cycle* says when it
reaches, that cycle's re-review covers it; after a verdict that is not `BLOCK`, it is an edit
answering the verdict's findings, and the unspent re-review offer, made after these questions where
the cap still holds one, covers it where it is taken; after the last review the version line names
it among the edits the verdict predates, and a command that dispatches `overlap-reader` has it read first (*The read after the last review*, below). **Leave it open** leaves the finding open, recorded as *A
finding left open that needs a decision is recorded in the artifact* says for the command —
`/specify` and `/update-spec` as a `- [ ]` open question; `/design`, which keeps no open question,
lists it in the final report and the pull request — and the run does not put it to the user again.

## Edits after a verdict that is not BLOCK — the unspent re-review

**A verdict that is not `BLOCK` spends neither half of the cap**, nor does a `BLOCK` the first triage
settle prompt's **Proceed** settles as not `BLOCK` before any fixer ran, so the no-fixed-point argument
above reaches neither. A run that edits the reviewed artifact in answer to such a verdict's
findings — a first review's findings the user chose to apply at the offer above, a decision one of them needed that the user settled at its question, or the fixer pass a command dispatches over them — still holds the cap's one re-review, and handing off without offering it ships edited text
unreviewed for no reason the cap gives.

A live `/create-prd` run is the case: `PASS WITH RECOMMENDATIONS` with four `MAJOR` findings, two of
them acceptance criteria contradicting each other; the user applied every finding, criteria were
merged and renumbered, and the text went to its pull request with only the version line above to say
the verdict predated it.

**So, before the step that follows the review gate, offer it once** — the handoff in most adopters,
step 7.5 in `/implement`, whose tests still run on either answer:

`choices: ["Re-review the edited <artifact> once (Recommended)", "Go on without it — the report says the verdict predates the edits"]`

`<artifact>` is a bare noun phrase, with no leading article, that names what was reviewed — `prd.md`, `ard.md`, `specification.md`, `design.md`,
`proposal.md`, Epic drafts, pages, code change. The offer is made where all
three hold: the verdict was not `BLOCK`, or was settled as not `BLOCK` at a triage settle prompt's
**Proceed**, as *Findings a review leaves open — the offer to apply them* counts such a verdict; the
run has not re-reviewed this artifact; and an edit answering the verdict's findings followed it. An
edit of any other kind — a style pass, a resumed verify step — stays under the reporting rule above
and makes no offer.

- **Taken**, it is the cap's one re-review. Dispatch it as the command dispatches its re-review after
  a `BLOCK` — with the fixer's report as `claims_file` where the command passes one there — and
  triage it where the command triages its re-review (`workflows-core:finding-triage` § On re-review). A `BLOCK`,
  or, where the command triages, a review that **stayed blocked**, is handled as the command handles
  one after its fix cycle — its own `Review verdict BLOCK (unresolved after one fix cycle)` rule
  below, or `/implement`'s stayed-blocked stop; any other verdict, or **Proceed** at a settle prompt,
  goes on to the step that follows the review gate, as after the command's own re-review, and none
  starts a fix cycle: a command that fixes inline, or `/implement`, puts its findings to the offer above — and a command of the asking set each decision one needs to its own question — whose edits no review follows, and every other reports them. The version line then names the re-review's verdict, and
  an edit after it falls back to the reporting rule above, the cap now spent — read first, in a command that dispatches `overlap-reader`, as *The read after the last review* (below) says.
- **Declined**, the run goes on exactly as before, and the version line says the verdict predates
  the edits.

**It never raises the cap.** A run that went through a `BLOCK`'s fix cycle spent its re-review there,
and nothing here offers another; a `BLOCK` the first settle prompt's **Proceed** settled before any
fixer ran spent neither half, and is offered the re-review as above. **Which commands it reaches is a behavioural test, as above: a command whose cap
allows a re-review, whose verdict that is not `BLOCK` leads to the handoff without one, and which can
edit the reviewed artifact on the way.** The eight commands that fix inline edit it through the offer
above, and the six of the asking set through their decision questions too; `/epics`, `/document`, `/docs-write` and `/docs-verify` dispatch `doc-fixer` over the findings — `/docs-verify` also `doc-writer`, over a finding on an answer's application, and `/epics` also folds a
finding's rewording in itself, under any verdict, where the user takes it for text they chose, and splits, at its last count, an Epic an *Epic size* finding named —
and `/implement` `review-fixer`, over the findings and over those the user applies at the offer above. The open questions `A finding left open that needs a decision is
recorded in the artifact` writes answer no finding, and make no offer. `/vuln` and `/upgrade` re-run their review after the `PASS WITH RECOMMENDATIONS`
fixer pass, spending the re-review there, so the offer never arises; `/docs-init`, `/docs-brand` and
`/docs-audit` cap at no re-review, so there is none to offer.

### The read after the last review

**Where the cap's last review — its re-review, whether after a `BLOCK`'s fix cycle or taken at the unspent re-review offer above — is followed by an edit applied at its offer to apply what it leaves open or in an escalation's manual fix notes, or by a decision settled at a finding's question, a command that dispatches `overlap-reader` (`/design`, `/specify`, `/update-spec`) dispatches it once more, before the handoff.** A live `/design` run applied its re-review's findings, settled four more decisions at their questions, and handed off a design whose verdict predated seven substantive edits that nothing but the version line named. An edit answering the review's findings is one applied at the offer to apply what it leaves open, or an escalation's manual fix notes; an edit of any other kind — a deferral's note, an open question *A finding left open that needs a decision is recorded in the artifact* writes, a style pass — makes no read, and the version line alone names it. The read comes once the questions that review led to are settled, and before any such open question is written.

- **The brief.** `caller` is the read after the last review, and `scope` is `all`. `artifact_path` is the written artifact's path, never `none`. `changed` lists each of those edits made after that review — its id, or its section where it has none, and its source: `review` for an edit answering a finding, `decision` for a decision settled at its question. The command's other inputs are those its whole-artifact read passes, each as that read passes it: `session_path` (absent on `/update-spec`), `spec_path` (on `/design` only), `ard_paths`, `applicable_ard` and `first`.
- **Its conflicts.** Each conflict it returns is asked at its own question, as the command asks a play-back's conflicts; a read that returns none asks nothing. On `status: ERROR`, or a dispatch that fails, the orchestrator runs the read inline over the brief's inputs, as for its whole-artifact read, and the version line says the agent failed and why.
- **No loop.** An edit answering one of this read's conflicts is not read again by the agent, and *An inline fix is read against what it overlaps*, which reaches an inline edit answering a review finding, does not reach it. The version line names each such edit as read by nothing further.

**Where the unspent re-review was declined**, the cap was never spent and no such read follows: the version line says the verdict predates the edits, as before, since the person chose to go on without a review. **A command that dispatches no `overlap-reader`** reports the edits after its last review under the version line alone, as before.

## An inline fix is read against what it overlaps

**A fix edits a few places in an artifact and leaves the rest unread, and the rest is where its new
defects land.** On a live `/specify` run, the fix cycle that answered seven BLOCKERs added a
criterion that hides the subscribe action while stock cannot be read, and left two test cases that
select that action with stock unreadable; and it gave two new criteria the bare trigger "the alerts
service does not answer", which two other new criteria met with the opposite outcome. The one
re-review found both, so the cap was spent on what the fix itself had written. A `/create-ard` fix
had already spent a re-review the same way, on an unsearched *only* (that command's Phase 5).

**So every inline edit that answers a review finding is read against everything that overlaps it, in
the artifact and among the `[AD#N]` Rules it inherits, and an operational step against what it acts
on, before the step that follows it** — a `BLOCK`'s fix cycle before its re-review, a finding the
user chose to apply at the offer above, or a decision they settled at its question, before the
re-review offer or the handoff, and an escalation's manual fix notes before the handoff, which no
review follows at all:

- each requirement the edit adds or changes — a criterion, a test case, a scope line, a story, a
  decision's Rule, a cost line — is read against everything that overlaps it, in its own section and
  across the others, as `workflows-core:grilling-technique`'s *What a requirement overlaps* lists
  it: its condition, what it imports and what imports it, its trigger's other outcomes, its place on
  a path, and the inherited `[AD#N]` Rules, each kind listed before it is read. A `/specify` fix
  that limited one criterion to `PUT` missed another that imported it as "every rule of a change",
  and a `/design` fix accepted missing an `[AD#N]` bound with no deviation recorded; each was the
  re-review's only BLOCKER;
- each operational step the edit adds or changes — a restart, a delete, a scale, a migration, a
  bootstrap, run against a deployed system — is read against everything its selector reaches in the
  deploy files of the repositories the run grounded in, stateful workloads and containers with side
  effects included: a live `/design` fix wrote a namespace-wide restart that reached two databases
  and a sidecar that empties six services, and only the re-review saw it;
- each test case the edit left alone is read against every criterion the edit changed, since a
  criterion can forbid a step a test case written before it still takes;
- a pair that gives one condition two outcomes, or a test case whose step a criterion now forbids,
  is fixed in the same pass; where fixing it needs a decision the run does not have, it is put to the
  user one question at a time, as the grill asks.

This is the orchestrator reading its own edit; it is not a review, and it neither spends nor adds to
the cap. It costs one read of what the edit touched and what overlaps it, against a re-review spent
on a defect the fix wrote.

Used by the commands that fix inline — `/create-prd`, `/update-prd`, `/create-ard`, `/specify`,
`/update-spec`, `/design`, `/prd-proposal` and `/brd-proposal` — at their own fix steps, and by `/epics` at the
edits it makes on the offer to apply what a review leaves open.

## A finding left open that needs a decision is recorded in the artifact

**The final report is read once, by whoever ran the command; the next phase reads the artifact.** A
finding a run leaves open reaches its final report under every command, and where all its fix lacks
is an edit, that is enough. Where its fix needs a decision the run did not take — a product decision
in a specification, a PRD or an Epic, an architecture decision in an ARD — it is not: the next phase builds
on the artifact without it. A live `/specify` run left four product-input gaps open, among them a
bound on how many books a client may wait on and where an alert for a since-removed book links, and
its re-review flagged that the specification recorded none of them; `/epics` would have split it
without them. The `/create-ard` run before it left its architect-input gaps in its final report the
same way.

**So such a finding is also written into the artifact as an open question that names it**, where
the artifact's own format keeps its open questions:

- `specification.md` — a `- [ ]` item under the `Open questions` sub-heading of the stage it
  concerns, at the depth `product-workflows:specification-format` fixes for that stage, with the
  header's `- **Open questions**: N` count updated;
- `ard.md` — an entry under `## Open questions`;
- `prd.md` — an entry under `## Assumptions & open questions`, adding that adapt-in section where a
  hybrid or full PRD does not carry it yet, since the finding now warrants it. A PRD on the lean
  profile — `/create-prd`'s kept `--lean`, or the profile `/update-prd` infers from the sections
  present — has no such cluster, so there the PRD gets no entry and the final report carries it,
  as `/create-prd` already records a kept contradiction. On the BRD route, `/create-prd` also puts
  each such finding through its Phase 3 triage of a gap the grill cannot close, on any profile, so
  one only the customer can settle becomes an `[AS#n]` in `decisions.md` and reaches the customer
  through `/brd-package`, rather than stopping at a paragraph. `/update-prd` writes no decision
  register on either route, so it records the PRD entry alone;
- `epic.md` — an inline `[NEEDS CLARIFICATION: <question>]` marker at the point in the Epic it concerns, which is the form an Epic keeps its open questions in (`product-workflows:epic-writer`, *Uncertainty markers*), within that section's cap of three per Epic, counting the markers the Epic already carries, the open slots going to the Epic's open findings that need a decision, ranked highest severity first, then in the order the review listed them: a finding past the cap stays in the final report, which names the Epic as under-specified, as the writer's notes would.

**The question names the requirement it puts in doubt, where it puts one in doubt**, so the next
run knows which requirement to revisit when it settles the question. **And it is written after the last
review the run takes** — once the offers to apply findings, the asking set's decision questions and
the unspent re-review offer are settled and any re-review they led to has returned, immediately
before the handoff — so no review of this run is spent on the question itself.

It reaches findings of any severity the run leaves open — a `MAJOR`, `MINOR` or `NIT` it did not
apply, a `BLOCKER` deferred at the escalation — and no others: one the user overrode is settled, and
one whose fix is only an edit asks nobody anything. **A command of the asking set puts each such
decision to the user first** (*A decision a finding needs — one question per finding*), so what it
records is a decision the user chose to leave open at its question, a deferred `BLOCKER`'s, and one
no question was put for — a finding still open when a re-review returned `BLOCK`, or, where the
command triages, one its triage marked unverified. A `BLOCKER` that `/specify`'s, `/update-spec`'s or `/epics`'
"Defer" writes into `## Refinement notes` is still written as an open question where its fix needs a
decision: the note records the deferral, as a plain bullet that counts as no question, and the open
question records the decision. A specification's open
questions stop nothing downstream — `/design` reads them and may resolve or inherit them. An Epic's
marker is asked again wherever the Epic is next read: `/specify`'s grill asks it, an Epic-level
`/create-ard`'s grill asks it where it is an architecture decision, and a later `/epics` run on the
Epic puts it through its clarification gate, where one left unresolved is an
`epic-reviewer` `BLOCKER`, as every marker is. Writing
one is an edit after the verdict, which the final report names under `A recorded verdict names the
version it was taken against`; it answers no finding, so it makes no re-review offer.

Used by `/create-prd`, `/update-prd`, `/create-ard`, `/specify`, `/update-spec` (which records as `/specify` does) and `/epics`. `/design` is not among them: its
own open questions must be resolved before its gate passes, so a finding it leaves open stays in its final report and its pull request. It asks first, though, as one of the asking set, so the only decisions that reach its report and pull request are those the other five of that set write into their artifact. Those are a decision the user chose to leave open, a deferred `BLOCKER`'s decision, and a decision no question was put for. No question is put for a finding still open when a re-review returned `BLOCK`, nor, where a command triages, for a finding its triage marked unverified.

## A BLOCK review's other findings — folded into its fix cycle

**A `BLOCK` review seldom carries its BLOCKERs alone, and no rule said what became of the rest
before the re-review.** Four live runs — `/specify` once, `/design` three times — each asked its own
question, in a wording of its own, when a first review returned `BLOCK` with `MAJOR`, `MINOR` or
`NIT` findings beside its BLOCKERs, and each recommended folding them in.

**So, where a command that fixes inline — `/create-prd`, `/update-prd`, `/create-ard`, `/specify`,
`/update-spec`, `/design`, `/prd-proposal` and `/brd-proposal` — has a review return `BLOCK` and go to its fix cycle,
ask once, before the fix cycle starts, where that `BLOCK` review also leaves open at least one
`MAJOR`, `MINOR` or `NIT` finding whose fix is only an edit, or, in a command of the asking set
(*Findings a review leaves open — the offer to apply them*), at least one whose fix needs a decision
the run does not have:**

`choices: ["Fold them into this fix cycle (Recommended)", "Fix the BLOCKERs only — the rest wait for the re-review"]`

Where the command triages, a finding counts only as a survivor of its triage: one the triage
marked unverified never counts, and is never listed or folded in.

The question's own text lists the findings as *Findings a review leaves open — the offer to apply
them* says its own question does: one line per finding, with its severity, where it is and what the
edit would change. A finding whose fix needs a decision the run does not have is listed too, marked
as needing one, with the decision it needs in place of the edit; in the asking set, the text says
that each such decision is put as a question of its own in this fix cycle on *Fold*, and otherwise
waits for the re-review.

- **Fold them into this fix cycle** — each finding whose fix is only an edit is applied in the same
  fix cycle as the BLOCKER fixes, read against what it overlaps (*An inline fix is read against what
  it overlaps*), so the one re-review covers it. A finding whose fix needs a decision is no edit: a
  command of the asking set puts each to the user in this fix cycle, one question per finding, as
  *A decision a finding needs — one question per finding* says, and applies each answer with the
  fixes, so the one re-review covers it too; every other command — `/prd-proposal` and
  `/brd-proposal` — leaves it open, as *Findings a review leaves open — the offer to apply them* says
  of such a finding.
- **Fix the BLOCKERs only** — the findings stay open and wait for the re-review: its offer carries
  them where it makes one, as *Findings a review leaves open — the offer to apply them* says of every
  finding of the first review still open, and in the asking set that rule puts each finding that
  needs a decision to its own question after the re-review, whether or not an offer is made.
  Elsewhere, a finding that needs a decision makes no offer on its own; it is recorded where *A
  finding left open that needs a decision is recorded in the artifact* names the command, and
  otherwise listed in the final report and the pull request. A re-review that returns `BLOCK`, or
  stays blocked where the command triages, makes no offer and puts no decision question, so the
  findings stay in the final report and the pull request, and one that needs a decision is also
  recorded where that rule names the command.

A free-text answer naming some of the findings folds those in, and leaves the rest open.

**It is not the offer to apply what a review leaves open** — it follows a `BLOCK`, never a verdict
that is not — **and it raises no cap**: what it folds in is applied in the fix cycle the cap already
allows and is checked by that cycle's one re-review. `/epics`, `/document` and `/implement` are
outside it, since their `BLOCK` path dispatches a fixer: it takes the BLOCKERs with the `MAJOR`
survivors — in `/epics` the `MAJOR`s whose fix is only an edit — and `/implement`'s `review-fixer` the `MINOR` ones too, and the rest go where each command
says — to the re-review's offer in `/epics` and `/implement`, and to Phase 9's `### Deferred items`
in `/document`.

## Review verdict BLOCK (unresolved after one fix cycle) — commands that fix inline

`choices: ["Provide manual fix notes (you'll be prompted)", "Defer to a follow-up issue (record in the final report)", "Override and accept the finding (you'll be prompted for the rationale)", "Cancel the whole run"]`

Used by the commands that fix their own reviewer's findings inline, with no delegated writer — `/create-prd`, `/update-prd`, `/create-ard`, `/specify`, `/update-spec`, `/design`, `/prd-proposal` and `/brd-proposal` — when the one re-review returns `BLOCK`, whether it followed a `BLOCK`'s fix cycle or was the unspent re-review offered after a verdict that was not (*Edits after a verdict that is not BLOCK — the unspent re-review*); for `/prd-proposal` and `/brd-proposal`, which triage their re-review, when the review stayed blocked (`workflows-core:finding-triage` § On re-review). The other six do not triage their re-review, so their re-review's `BLOCK` verdict itself is what takes this rule.
Escalate per unresolved BLOCKER individually. "Manual fix notes" → get the BLOCKER's notes as *Manual fix notes — the run drafts them* says, then apply them inline in one bounded pass, with no further re-review, reading them first per `An inline fix is read against what it overlaps` and, in a command that dispatches `overlap-reader`, once more as *The read after the last review* says. "Defer" → record the finding as deferred in the run's final report; `/specify`, and `/update-spec`, which acts as it does, also append it to a `## Refinement notes` section of `specification.md`, as one plain `- ` bullet per finding. Never a `- [ ]` item there: `pre-lint` counts every `- [ ]` in the file against the header's `Open questions` count, while `specification-format.md` counts only those under its Open questions sub-headings, so a checkbox in the notes would put the two at odds. "Override" → ask for the user's rationale in plain text and record the finding, with it, in the run's final report. "Cancel" aborts the run.

### Manual fix notes — the run drafts them

**A bare request for notes reads as a run still at work.** In two live runs whose user chose
*Provide manual fix notes* — `/design` and `/specify` — the follow-up was a plain-text request that
never said the run was waiting, and each user typed "done?" minutes later.

**So the option drafts before it asks, one BLOCKER at a time.** The escalation asks about each
unresolved BLOCKER on its own, so the drafted-notes question is asked straight after a BLOCKER's
*Provide manual fix notes* answer and carries that BLOCKER's draft alone: notes the run drafts from the
finding's suggested fix and the artifact, in the question's own text, never in text printed before
it, for the reason *Findings a review leaves open — the offer to apply them* gives for its list:

`choices: ["Apply these notes (Recommended)", "Write my own notes (you'll be prompted)"]`

This picker is the prompt *Provide manual fix notes (you'll be prompted)* promises, the one exception
§0's *A selection carries no text* names; *Write my own notes* asks that rule's plain-text question.

- **Apply these notes** — the draft is that BLOCKER's notes.
- **Write my own notes** — the run asks for them in plain text, and the prompt's first line says
  that the run waits for the notes and does nothing until they arrive.

A free-text answer to the picker is that BLOCKER's notes.

**A BLOCKER whose fix needs a decision the run does not have gets no draft** (as a BLOCKER
`doc-fixer` deferred with `Stop condition flag: NEEDS HUMAN` in `/document`, `/epics`, `/docs-write` or `/docs-verify` does), since a
draft would take that decision for the user. The run drafts nothing and asks in plain text, as §0
asks: the prompt's first line says that the run waits for the notes and does nothing until they
arrive, and the prompt then names the decision the notes must settle and the options the finding
names, recommending none.

Everything after is unchanged: the notes are applied in one bounded pass, with no further re-review — read first per *An inline fix is read against what it overlaps* in a command that fixes inline, and once more, in a command that dispatches `overlap-reader`, as *The read after the last review* says; and applied through `doc-fixer` in `/epics`, `/document` and `/docs-write`, and in `/docs-verify` through the agent the finding belongs to — `doc-writer` for a finding on an answer's application, `doc-fixer` for any other — as their commands say.

## Review verdict BLOCK (unresolved after one fix cycle) — /document

`choices: ["Provide manual fix notes (you'll be prompted)", "Defer to a follow-up issue (record in Phase 9 report)", "Override and accept the finding (you'll be prompted for the rationale)", "Cancel the whole run"]`

Used in `/document` Phase 7 at either of two points: when `doc-fixer` returns `Stop condition flag: NEEDS HUMAN` — it deferred a BLOCKER as needing a human decision, so no re-review runs — or when the review stayed blocked (`workflows-core:finding-triage` § On re-review).
Escalate per unresolved BLOCKER individually. "Manual fix notes" gets the BLOCKER's notes as
*Manual fix notes — the run drafts them* says. "Override" asks for the rationale in plain text, which
`/document` records with the finding in `### Deferred items`. `/docs-workflows:docs-write` escalates at
the same two points (its Phase 8), and `/docs-workflows:docs-verify` at them and wherever a finding needs more than a rewording, which no agent makes on a page being verified (its Phase 9), each with a list of its own, which its command holds, since this one's
*Defer* names `/document`'s report and a unit deferred there is not committed.

## Review verdict BLOCK (unresolved after one fix cycle) — /epics

`choices: ["Provide manual fix notes (you'll be prompted)", "Defer to a follow-up issue (record in Phase 9 report)", "Override and accept the finding (you'll be prompted for the rationale)", "Cancel the whole run"]`

Used in `/epics` Phase 7 at either of two points: when `doc-fixer` returns `Stop condition flag: NEEDS HUMAN` — it deferred a BLOCKER as needing a human decision, so no re-review runs — or when the review stayed blocked (`workflows-core:finding-triage` § On re-review).
Escalate per unresolved BLOCKER individually. "Manual fix notes" gets the BLOCKER's notes as
*Manual fix notes — the run drafts them* says. "Override" asks for the rationale in plain text, which
the Phase 9 report records with the finding. "Defer" means the finding goes
into an Epic-refinement note in the draft itself (appended as a
`## Refinement notes` section, one plain `- ` bullet per finding) in addition to the Phase 9 report;
a deferred finding whose fix needs a decision also becomes a marker in the Epic (*A finding left
open that needs a decision is recorded in the artifact*).
<!-- /part -->
