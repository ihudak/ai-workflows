# Grounding format (embedded authority)

The canonical finding contract for the BRD→PRD workflow's grounding engine: what grounding is and
is not, the finding record every `[CG#n]`/`[DG#n]` carries, the six verdicts, the
`baseline-integrity` procedure that gates every run, the two horizons a finding can carry, the four
design-grounding reconciliation classes, the optional derivation matrix, and the four verification
outcomes. Design authority: `docs/superpowers/specs/2026-08-29-brd-to-prd-workflow-design.md` §5
(all subsections) and decision rows D6, D7, D19 in §3 (removed from the tree 2026-09-23; `git show 62e791e8:docs/superpowers/specs/2026-08-29-brd-to-prd-workflow-design.md` retrieves it). Requirement identifiers are defined once
each and cited here, not restated: `[BR#n]` in `product-workflows:brd-format` for the BRD route,
`[AC#n]`/`[FR#n]`/`[US#n]` in `references/prd-format.md` for the idea route. The read-only posture for a
mounted repository is defined once in `references/read-only-repos.md` and applies unchanged to
every repository grounding reads.

**Consumed by** the three grounding agents that write against the contract fixed here —
`product-workflows:code-grounder`, `product-workflows:design-grounder`, and `product-workflows:grounding-verifier` — and by
the two commands that read what they produce: `/product-workflows:prd-ground`, which orchestrates all
three, and `/product-workflows:brd-split`, whose Phase 0 gate turns on §8's verification outcomes. **That list is the §1–§5 and §8 contract's, not the file's**, and this header used to read as the whole of it: §6's frame-set sections have their own consumers — `/workflows-core:frames` and `workflows-core:frame-describer` build and rebuild an index to §6.2, and `/product-workflows:idea` Phase 4.5 writes one for the images it read, which is why `product-workflows:idea-format` calls §6.2's writer table two-rowed. Several build-ladder commands also cite §8's *no verifier outcome ⇒ not evidence* rule without orchestrating a grounding run at all. Other shared references cite it too — decision, ledger, packaging and proposal formats among them. **Re-derive the real set before editing any section here** — `grep -rl grounding-format plugins/*/commands plugins/*/agents plugins/*/references`, reading each hit for which section it depends on; the five named above are a small part of what it returns, so a change consulted only against them lands under files that were never asked.

## 1. What grounding is, and is not

Grounding answers one question: **is this specific claim true of this specific commit?** A
`[CG#n]`/`[DG#n]` finding is always an answer to a premise stated by one requirement row — a BRD's
`[BR#n]` on the BRD route, or a PRD's `[AC#n]`, `[FR#n]` or `[US#n]` on the idea route — checked
against a pinned revision of a real repository. For design grounding the premise is one such
requirement reconciled against one exported frame.

This is a narrower question than `code-scanner` answers. `code-scanner` answers **what capability
exists for this theme?** — a broad-then-narrow sweep across a repository, useful for scoping an
Epic or a specification before anything has been claimed as true. Grounding does not scope; it
adjudicates. Both ship, and they are not alternatives: a BRD route may use `code-scanner`'s output
to decide *what to check*, but nothing `code-scanner` returns is itself a finding, and nothing a
finding says is a capability inventory.

The failure this document exists to prevent is an agent **inferring a plausible mechanism and
citing something adjacent to it** — producing a confident finding that is false because the cited
line supports a *related* claim rather than the claim under test. Every section below exists to
make that failure either impossible or visible.

## 2. The finding record

Every finding — `[CG#n]` from `code-grounder`, `[DG#n]` from `design-grounder` — carries:

| Field | Meaning |
|---|---|
| `id` | `[CG#1]`, `[DG#1]`, … — contiguous within its own prefix, assigned once, never renumbered |
| `claim` | the requirement premise under test — a `[BR#n]` on the BRD route, an `[AC#n]`/`[FR#n]`/`[US#n]` on the idea route — quoted or closely paraphrased |
| `verdict` | exactly one of the six values in §3 |
| `prior_verdict` | *(required where `verdict` is `SUPERSEDED`, omitted otherwise)* the verdict the finding carried at the moment it was superseded — one of §3's other five, never `SUPERSEDED`. Written by whichever run marks the finding `SUPERSEDED`, in the same write, since superseding overwrites `verdict` and this is the only place the verdict survives. A finding already reading `SUPERSEDED` is never marked again, by any rule of any run, so no write can record `SUPERSEDED` here. It is history, not a second verdict: `verdict` reads `SUPERSEDED` and is the one every consumer reads |
| `evidence` | a `file:line` list, or — when the verdict is `NOT-PROVABLE` or the finding asserts an absence — an explicit statement of why no evidence exists rather than an empty field |
| `control` | *(required wherever the finding asserts an absence — the second half of `evidence`'s own disjunction, not the whole of it: a `NOT-PROVABLE` finding that asserts no absence owes `evidence` and no control; omitted otherwise)* the **positive control** on the search, or the reading, that reached that absence: the same method, run against a case of the same kind known to be present in this same source, and what it returned (§2.2) |
| `commit` | the pinned commit's full SHA, as `rev-parse HEAD` prints it, the finding was checked against (`baseline-integrity`, §4); **absent on a `[DG#n]` of class 1, 2 or 3**, which is settled from the frame set and the requirement text alone (§6) and is pinned to no commit. A class-4 `[DG#n]` carries the cited `[CG#n]`'s own |
| `altitude` | one of `product \| architecture \| implementation` |
| `horizon` | one of `current \| will-change` (§5), naming the prerequisite decision when `will-change` |
| `class` | *(design-grounding only)* one of the four `[DG#n]` reconciliation classes defined in §6; absent on a `[CG#n]` |
| `cites` | *(design-grounding only)* a `[CG#n]` id; required when `class` is the fourth (§6), **omitted** on a `[DG#n]` of class 1, 2 or 3 (§2.1 — never written empty), absent on a `[CG#n]` |
| `prerequisite` | the prerequisite decision this finding's horizon turns on; **required when `horizon` is `will-change`, omitted otherwise** (§5). The grounding run's horizon pass writes it — both grounder agents return every finding `current`, with none, since neither is handed a prerequisite's decisions — and it is a field of the record rather than a phrase inside `horizon`'s |
| `consumed_by` | `none`, or the list of the downstream artifacts that have actually drawn on this finding — any of `PRD`, `ARD`, `specification`, each at most once; `none` until something has |

`class` and `cites` apply only to `[DG#n]` findings — a `[CG#n]` finding carries neither. See §6 for
what the four classes mean and why the fourth requires a citation; this table fixes only the field
names, where they apply, and when `cites` is required.

**`prior_verdict` is what lets a reader compare a superseded finding with what replaced it.** A
decision taken on a finding records the finding's id, not its verdict, so once `verdict` reads
`SUPERSEDED` the verdict the decision was taken on is gone unless the record keeps it — and
`product-workflows:brd-interview`'s *A decision the re-grounding moved* test needs exactly that
comparison to tell a re-grounding that came back as it stood from one that moved the ground. **A
finding superseded before this field existed carries none**; a reader treats its prior verdict as
unknown, never as matching, and never infers it from the finding's `notes`.

**`commit`'s applicability is not universal — nor is `class`'s, `cites`'s, `prerequisite`'s,
`prior_verdict`'s or `control`'s — and saying so is load-bearing.**
§8's verification is fail-closed on exactly this: `product-workflows:grounding-verifier`'s Inputs table puts
a `[DG#n]` in the design-only row **only** where its `class` positively reads 1, 2 or 3, and demands
`repo_path` and `commit` everywhere else. A design-only finding that carried a `commit` anyway would
be honoured — that agent uses a commit it is given rather than ignoring it — and would then be
re-derived against a repository it was never checked against. A field listed without its
applicability is a field an emitter fills to satisfy the table.

**`evidence` is never blank.** A finding that asserts a mechanism is absent still owes the reader
what was searched or read and where it was expected — "no route under `api/` handles this verb;
searched `api/**/*.py` at the pinned commit" is evidence; a bare empty field is not. **That is what
was searched or read; `control` (§2.2) is whether that search or reading could have found it**, and
an absence claim owes both — the first without the second is the reason this field set gained a row.

**A cited place that is not there is never written.** An evidence entry's `path` names a regular file the finding's `commit` holds — on a `[DG#n]`, one its frame set holds, or, on a class-4 one, its `commit` where its frame set lacks it — and its `lines` go no further than that file's last line. `/product-workflows:prd-ground` checks every entry it is about to write against both before it writes any, and leaves out each that fails, a frame citation carried from a replaced block among them (§8), naming it in the record's notes — an entry whose file has some of its lines written with those lines alone: written, it would cite a place no reader can open. **An entry it cannot check** — one whose source it cannot read, every entry where the check cannot run, and every entry of a finding whose check it cannot match back to the block it composed — **is written as it stands, and its Final report names it as not checked**: a check that could not look has found nothing missing. **A block whose outcome is `contradict` or `extend` and every entry of which that cites a place fails**, whatever statements of what was searched it holds, **writes nothing of the re-derivation and is settled `unprovable`** (§8): the finding keeps the verdict, evidence and control it held before the re-derivation's outcome was acted on — save a `contradict` the control route forced, which §8 settles otherwise, the verdict it held resting on an absence its control did not show a search could find (§2.2). **Any other block every entry of which fails**, one so restored among them, keeps one entry with no `path` naming each place it cited and why it is missing, its verdict and outcome as they were: settling the verdict again is verification's, not the writer's.

**`consumed_by` starts at `none` and is written later**, by whichever downstream authoring command
actually cites the finding — this file fixes that the field exists, what its values mean and how a
write combines with what is there, not when a caller updates it. **A command that sets
`consumed_by: <X>` adds `<X>` to the list, and never removes another consumer's name** — the one
reset being a register's own, where a decision's position is replaced and its `consumed_by` returns
to `none` (`product-workflows:decision-register-format` §4): an
architecture decision and a specification can both draw on one finding, and a single value written
by the later of the two erased the earlier — nine `[CG#n]` of a live run went from `ARD` to
`specification`, leaving the ARD's consumption uncheckable. A value already on file as one bare name
(`consumed_by: ARD`, the form before the list) reads as a one-element list, and the next write
rewrites it in the list form. A reader asking whether something is still unconsumed tests for
`none`, as before; one asking whether a given artifact drew on it tests membership.

### 2.1 How a finding is serialised, and why exactly one spelling is canonical

The table above fixes the field **names**. This section fixes the **bytes**, because a writer free to
choose between two renderings produces an artifact whose readers are wrong in a way that looks like
data.

That is not hypothetical. A live run wrote `- id:       [CG#1]` in one section of a
`code-grounding.md` and `- id: [CG#12]` in the next — column-aligned where a block's other keys
happened to be long, unpadded where they were not. Both are valid YAML, both read identically to a
person, and a `^  - id: \[CG#` scan matched only the second. It reported **140 findings as missing
that were on the page**: a false absence, which is the one class of wrong answer a grounding
artifact must never produce, because everything downstream treats an absent finding as a gap to be
filled rather than a record to be read.

So, canonically:

- **One space after every key's colon — never padding, never alignment**, whatever the longest key
  in that block happens to be. Alignment is a rendering choice made per block, which makes the
  bytes of a record a property of its neighbours.
- **One block per finding**, keys in the §2 table's order, every key of a block at the same
  indentation, and no blank line inside a block. `outcome` (§8) and any verification `notes` follow the
  §2 fields, in that order, where the run that wrote the block had them.
- **The field set is closed: §2's fields, `outcome` and `notes`, and nothing else.** A verifier
  returns more than the record keeps — `own_verdict`, `own_evidence`, `own_control`, `control_outcome`, `blind_disputed`, `blind_false_evidence` and its own re-derivation
  `commit` are how it reports to the caller, which **acts** on them (§8) rather than transcribing
  them. **`own_verdict` in particular is never a record field**, and writing it is not a harmless
  extra: `verdict` is what every downstream consumer reads, so a block carrying both states two
  verdicts at once and a reader can quote whichever half suits. Where a re-derivation moved the
  verdict, §8's `contradict` handling has already acted on it — on an own-run finding by replacing
  `verdict` and leaving a one-line note of what it was, on an on-file finding by superseding the
  block and appending a successor that carries the new verdict — so a correct record carries exactly
  one verdict plus its history, never a live disagreement. **`prior_verdict` is a §2 field and not
  an exception to this**: it appears only beside `verdict: SUPERSEDED`, so the block's one live
  verdict is still `SUPERSEDED`, and what it keeps is the history a supersession would otherwise
  erase. This is the same failure §2.1 exists to prevent, met at the field set rather than at
  the bytes: a writer free to add a field produces an artifact whose readers disagree about which
  value is the finding's.
  **A `contradict` whose return is incomplete writes no `outcome` at all**: where the finding it
  would write owes a control (§2.2) and the return carries no `own_control`, an own-run finding
  stops the verifying run before it writes any finding, and an on-file block keeps every field it
  holds, its earlier `outcome` included, the run reporting that finding as not verified by it (§8).
  Writing that `contradict` beside the verdict it contradicts would be exactly the live disagreement
  this bullet forbids.
- **`consumed_by` is written `none`, or as a flow list in the ladder's order** — `[PRD]`,
  `[ARD, specification]`, `[PRD, ARD, specification]` — with no duplicate and nothing else in it,
  whatever order the stamps came in, so two runs that drew on a finding in different orders write the
  same bytes.
- **A field that does not apply is omitted, never written empty** — `class` and `cites` on a
  `[CG#n]`, `cites` on a `[DG#n]` of class 1, 2 or 3, `commit` on a `[DG#n]` of class 1, 2 or 3,
  `prerequisite` on any finding whose `horizon` is `current`, `prior_verdict` on any finding whose
  `verdict` is not `SUPERSEDED`, and `control` on a finding that asserts no absence. On a finding record, an empty value asserts that the field applies and its
  value is unknown, which is a different claim from the field not applying — a reading this section
  fixes for finding records only, not for a register that borrows a field name and gives its own
  empty value a meaning of its own. §2's `cites` row said "empty otherwise" until this section was
  written; the two rules met head-on for forty-five lines, and §2 was the one corrected.

```
- id: [CG#12]
  claim: [BR#7] — the nightly export runs at 02:00 UTC
  verdict: CONFIRMED
  evidence:
    - scheduler/jobs.py:88
    - scheduler/config/nightly.yaml:12
  commit: 4f1c9ab0d2e7c35a91b8f6e04c2d7a5b9e13f860
  altitude: implementation
  horizon: current
  consumed_by: none
  outcome: agree
```

**A relation over these records fails when either side comes up empty.** A reader that resolves
findings against something else — an inventory, a directory listing, a section of another file — and
finds nothing on one side has learned that its read failed, not that the tree is clean. Report it as
a failure. This is the same rule `check-docs.sh` states for its own build-time checks, and it is
stated here because the runtime gates over these artifacts need it and had nowhere to cite: a gate
that counts findings is satisfied by zero findings, which is how a BRD with no design grounding at
all once passed `/brd-split`.

**The reading rule does not go away once the writer is fixed.** Findings already on file were
written before this section existed, and a hand-edited artifact is sanctioned everywhere else on
this route — so a reader still resolves an id **against the finding set it has parsed**, never by
matching a fixed column or a fixed run of leading spaces. That is this repo's "resolve against a
known set, never parse one out of free text" rule met at the one place the free text is an artifact
this family wrote itself. A count that disagrees with the file is reported as a parse failure, never
as an absence: a scan that cannot read a block has learned nothing about whether the finding exists.

### 2.2 `control` — the positive control on an absence

**An absence claim rests on a search, or a reading, returning nothing, and either returns nothing
for two different reasons.** Either the thing is not there, or the method could never have found it.
Those two are indistinguishable from the result, and only one of them is a finding. `control` is the field
that separates them, and it is a field rather than an instruction because the difference has already
been explained in prose and reproduced anyway: a run explicitly warned about this failure filed an
empty `grep` as evidence of absence in the same pass.

The canonical case is a Rails repository and the claim *"the record stores who approved it"*.
`grep 'associate_id'` returns nothing, and attribution **is** written — through the association,
which never spells the column name anywhere the grep could see. The empty result was true; the
inference from it was false.

**What `control` holds.** The same method, pointed at a case of the same kind that is known to be
present in this same source, and what it returned:

- **Same method.** The grep or reading that reached the absence, not a different or easier one.
- **Same kind.** A case of the shape the claim is about — another attributed field, another
  scheduled job, another frame carrying the class of element that is missing. A control that
  succeeds on an unrelated shape proves only that the tool runs.
- **Known present.** Established independently of this search — from a finding already settled in
  this run, or from a file the agent has read and can cite. Not assumed. For a surface a premise is about and the commit lacks, the case is the one §3's *Choosing the control's case* names.
- **Its result**, and it is written whichever way the control went. A control that fired names the
  `file:line` it matched. A control that matched nothing is a **failed control** and says so in the
  same field — `… — no match` after the method and the case it was pointed at — because a failed
  control is a finding about the search that the record has to carry. It does not become evidence by
  being reported, and it is never omitted for having failed: an omitted control and a failed one are
  the same bytes, and they mean opposite things.

**A failed control forecloses the absence, not the finding.** Where the control does not fire, the
search has established nothing about the source and the verdict may not rest on the absence: the
finding is `NOT-PROVABLE`, its `evidence` says what was searched, and its `control` records the
control that failed. That is a true and useful record — it says this method cannot see this class of
thing here — where a `REWRITTEN` on the same search would be a fabrication with a citation.

**Such a finding is correct, and nothing downstream may punish it for being honest.** A control that
failed once fails again — it is the same deterministic search against the same pinned source — so a
verifier re-running it reaches `failed` too. **That is agreement, not contradiction**, and §8 says so
explicitly: a `failed` control overturns a finding only where the finding's verdict **rests on** the
absence, which `NOT-PROVABLE` by definition does not. Without that scoping the rule would contradict
every finding that followed this paragraph, on every run, forever — the writer told to record a
failed control, and the verifier told to reject the record.

**Where it applies is the claim, not the verdict.** Any finding asserting that something is not
there carries it, whichever of §3's six verdicts it lands on, and wherever in the finding it says so:
in its verdict, or in the correction an `AMENDED` or `REWRITTEN` finding states. **Keying it to an
absence is deliberately the second half of `evidence`'s disjunction rather than the whole of it.** `evidence` is owed on a `NOT-PROVABLE`
finding *or* on one asserting an absence; `control` is owed on the second only. A `NOT-PROVABLE` finding that asserts nothing about the source — the behaviour the claim describes is decided by a system this repository only calls or feeds, whose code it does not contain, or by no code path here — has made no absence claim to control, and demanding one would ask a writer to demonstrate a search could find something they never said was missing. A premise about a surface this commit does not have is not such a finding, wherever else the surface may live: it asserts that the surface is absent here, owes the control, and takes the verdict §3's *A rule about a surface the commit does not have* gives it. A
`FALSE-FRIEND` carries one whenever the half being asserted is that the plausible name does *not* do
the thing.

**Nor does how an absence was reached change whether it owes a control.** An absence read off a
code path in full — a function, a handler, a request's route through the code, with no step that
does the thing — rests on that reading as an empty grep rests on the grep, and its control is the
same reading pointed at a path of the same kind known to do it, citing the line where that path does
it.

**A negative over a closed set handed to the agent owes no control, and that is the line — not
"positive versus negative".** A control exists to test whether a **search**, or a reading, could
have found the thing; where there is no search, because the set is enumerated in hand and the
question is a lookup, there is nothing to control for. This is the same rule this family applies everywhere: resolve an
identifier against a known set, never parse one out of free text. It settles the four `[DG#n]`
classes without appeal to what each one "asserts", which is the reading that gets them wrong:

- **Class 1** — a frame shows a field no requirement asks for. A negative, and over the `inventory`
  the caller **handed the agent**. Lookup, not search: **no control**.
- **Class 2** — a requirement asks for a field no frame shows. A negative over the **frame set**,
  which is read rather than enumerated — the field may be there in a detail view this export does not
  carry, named differently, or shown in a legend. That is a search, and it is the one design class
  that **owes a control**: another field of the same kind, found in these frames by the same reading.
- **Class 3** — a frame contradicts the requirement text. Both sides in hand: **no control**.
- **Class 4** — a frame implies a capture the code cannot perform. It owes none **of its own**,
  because the code half is not its own search: it cites a `[CG#n]`, and the control belongs to the
  finding that did the searching (§6.3).

**Three of the four owe no control, and a reader who works it out from "does it assert an absence?"
gets class 1 wrong** — that class is a negative over the requirement set, and on that test would owe
one. Stating the closed-set rule here, once, is what keeps the writer and the verifier from reaching
different answers about the same finding.

**A baseline finding (§4.1) owes no control either, on the same line.** Its "unmodified commit" is a
negative — no content diff, no line-count mismatch — but no search reached it: `baseline-integrity`'s
three commands are git's own report over every path in the checkout, not a pattern looked for, so
there is no case of the same kind they could have missed and nothing for a control to test.
Demanding one would turn every baseline finding into `contradict` (`control_outcome: missing`) on
every run.

**The verifier checks the control, and checks it the way it checks everything else — by
re-deriving.** `product-workflows:grounding-verifier` does not confirm that the control's cited line
exists; it runs the control itself, and it is handed `control` only in its compare step, never in
the blind one. **A control that does not reproduce falsifies the absence, not the finding**: it
forces `contradict` only where the finding's verdict rests on that absence, and a finding already
reading `NOT-PROVABLE` with its failed control recorded is agreed with. §8 owns the outcome
vocabulary and the exact rule.

```
- id: [CG#31]
  claim: [BR#12] — an approval records which associate approved it
  verdict: REWRITTEN
  evidence:
    - an approval records no approver at this commit — no column, association or writer under app/models matches approver attribution
    - searched `git grep -n 'approv' <commit> -- app/models app/services`
  control: same grep shape for `submitted` attribution, which BR#9 settled as written — app/models/request.rb:41
  commit: 4f1c9ab0d2e7c35a91b8f6e04c2d7a5b9e13f860
  altitude: implementation
  horizon: current
  consumed_by: none
  outcome: agree
```

And the same claim where the control **failed** — the shape carrying the subtle rule, so it is
written out rather than described. The verdict is `NOT-PROVABLE` because the search was never shown
capable, the failed control is recorded in the same field rather than omitted, and a verifier that
re-runs it and fails too **agrees** (§8):

```
- id: [CG#32]
  claim: [BR#12] — an approval records which associate approved it
  verdict: NOT-PROVABLE
  evidence:
    - no column, association or writer under app/models matches approver attribution
    - searched `git grep -n 'approv' <commit> -- app/models app/services`
  control: same grep shape for `submitted` attribution, which BR#9 settled as written — no match
  commit: 4f1c9ab0d2e7c35a91b8f6e04c2d7a5b9e13f860
  altitude: implementation
  horizon: current
  consumed_by: none
  outcome: agree
```

The two records turn on their control, which says opposite things about the **search**, and the verdict and its correction follow it. The first control shows that this method finds attribution where attribution is written, so the absence it reports is real; the premise says an approval records its approver, which it does not, so the premise is materially wrong and the finding is `REWRITTEN` (§3), its first evidence entry stating the correction. The second shows that the method finds nothing even where attribution is known to be there, so it has established nothing about the repository at all, and the verdict may not rest on the absence: `NOT-PROVABLE`. An omitted `control` is indistinguishable from either.

### 2.3 Free text is written for a reader with no plugin

**Every free-text value in a finding, and every line of prose a run writes into a grounding file, is
written so that a reader with no plugin installed can follow it.** That is an evidence entry's note,
`control`'s method text, `prerequisite` and `notes`, and the prose around the blocks: a file's
opening lines, a run's heading, the note saying design grounding was skipped, a supersession note, a
documentation-divergence entry, the derivation matrix's lead-in. On the BRD route
`grounding/code-grounding.md`, `grounding/design-grounding.md` and `grounding/baselines.md` go to the
customer in the review bundle as written (`product-workflows:bundle-packaging` §1.1), and that
bundle's plugin-free scan stops the package on any token of a class
`product-workflows:bundle-packaging` §1.2 tabulates. A token found there is found days after the run
that wrote it, in a record the operator then has to edit by hand. The idea route bundles nothing, and
the rule holds there too: the same agents write both routes.

So neither a finding's free text nor the prose around the blocks ever carries:

- a command, agent or skill name — `/prd-ground`, `grounding-verifier`, `workflows-core:grounding-format`;
- a section or rule number of a plugin reference, or a phase or step number of a command — `§2.2`,
  `§4.1 rule 4`, `Phase 4.5`;
- an agent's return-field name — `own_verdict`, `own_control`, `blind_disputed`;
- a reference file's name or path, or a decision-row id such as `D12`;
- the model a run, a pass or a tool of the operator's ran on, by its id or its family's name —
  `claude-opus-5-5`, `Opus` — and the plugin's own record of a tier, the tier a finding was ground or
  verified at included;
- a local filesystem path — a directory of the machine the run worked on, recognised by its value
  and never by its shape: the checkout a repository was read in, the specs repository's own
  directory, the documentation root the run resolved, a scratch or a home directory it worked in.

**The last two describe the operator's environment, not the record.** They tell the customer which
tooling and which machine produced the file, and their reviewer can do nothing with either: the
reviewer's checkout is somewhere else, which is why the three pin commands are written
`git -C "<repo>"` (§4), and the tier a corpus was ground at is the operator's evidence about the
run, which `/product-workflows:prd-ground` reports in its own Final report and writes into no
grounding file. A verifier note that read *I re-ran the three git commands against
/workspace/e2e/bookstore* should have said *I re-ran the three git commands against the checkout*.
**A path the customer's own material names is not a local path in this sense, whatever its shape**:
a path or a route the repository's code or configuration names — `/tmp/update.json` in a script it
carries, `/api/v1/ratings` — or one the customer's documents give stays, quoted as they give it,
save where it is, or lies under, one of this machine's own to the letter — the checkout's, the specs
repository's or the documentation root's path — which `/product-workflows:prd-ground`'s Phase 8
replaces wherever it sits, by the exact value it scans for. A path inside the repository is written
from the repository's root, as every evidence `path` is, and stays too. **Nor is a model the
customer's own material names the operator's**: a model id or a model family's name that the
customer's own requirement, code, configuration or documents name stays, quoted as given — a
requirement that summaries be written by `claude-sonnet-4-6`, the configuration line that sets it.
It is quoted where the record shows whose it is: in the `claim`, beside the requirement id or the
path — a code file's with its line, or a frame's — it is quoted from, or as what a command run
against the repository searches for —
never loose in a sentence's own words, since `product-workflows:bundle-packaging` §6.3 tells it from
the operator's only by those positions.

**Say what the rule requires, never where it is written — and a token they cannot resolve is not
fixed by deleting it.** A sentence that cited a rule leaned on it, so the sentence is what has to
change. Three notes a verified run wrote, and what each should have said:

| Written | Plain |
|---|---|
| *under §2.2 the control is owed and missing* | *it says something is absent, and nothing in the record shows the search could find it where it does exist* |
| *a documentation page is never evidence for a [CG#n] (/prd-ground Phase 4.5)* | *repository documentation is not evidence about the code; only the code is* |
| *a baseline finding, so it owes no control (§2.2, §4.1 rule 4)* | *git reported on every file of the checkout, so nothing was searched for and there is no search to test* |

**What stays.** Identifiers — `[BR#n]`, `[CG#n]`, `[DG#n]` and the rest — which the bundle carries the
files to resolve, and which are how a reviewer cites a finding; a path and line in the code
repository or a frame set, wherever a finding records it — an evidence entry, a note, `control`'s
result — and a command run against the repository (`git grep …`), which a reviewer holding it can
run again; a documentation page's path; a class-1 finding's field label as the frame shows it; and
the record's own field names and values, which are the record being read. A section
of the customer's own document is written `source/<basename> › § <n>` — its captured path, then the
section — never a bare `§ <n>`, which reads as one of the plugin's (`product-workflows:bundle-packaging`
§6.3 rule 1). What stays may still match a class there — a `references/` directory of the customer's,
a `§` inside the requirement a `claim` quotes, a model id their configuration sets — and it stays all
the same, since rewording it would break the record. The package's scan stops on such a token, save
two it puts to the operator to rule on as the customer's own (`product-workflows:bundle-packaging`
§6.3): a model id quoted where the record shows whose it is, and a route or a path through a
`references/` directory that its scanner cannot tell from the plugin's own; so the run that writes
such a token reports it rather than leaving it to be found at packaging.

**Who holds a writer to it.** `product-workflows:code-grounder`, `product-workflows:design-grounder`
and `product-workflows:grounding-verifier` each carry the rule for the fields they return.
`/product-workflows:prd-ground`, which writes the files, scans what it is about to write against
`product-workflows:bundle-packaging` §1.2's table, and for its own local paths — each checkout's,
`$SPECS_PATH`'s and its documentation root's — by their literal value, and rewrites a sentence that
hits before writing it, a local path among them replaced rather than reported. A rewritten sentence changes nothing a
reader acts on — no id, verdict, file or line an evidence entry names, control result or outcome — so the run makes
it without dispatching anything again. A finding already on file is not rewritten by a later run; a
hand edit to its free text is sanctioned (§2.1) and touches none of those fields either.

### 2.4 The lineage frontmatter

`code-grounding.md` and `design-grounding.md` each carry a lineage record (`workflows-core:document-lineage` §1): an `upstreams:` block naming what the run that last wrote the file grounded — on the BRD route the slice's `brd/brd-inventory.md` and each frame-set index (§6.2) it read, on the idea route the folder's `prd.md` — and an `accepted:` block where an operator went on past a moved one. `/product-workflows:prd-ground` stamps it after its last write to the file, in a `---` frontmatter above the file's first line, with `document-lineage`'s script; nothing else writes it, and a consuming command's `consumed_by` write leaves it as it stands. It is not a finding: readers find findings by their `id:` field (§2.1), and a frontmatter holds none. A file written before product-workflows 3.72.0 carries none, and a consumer's lineage check asks about it once (`document-lineage` §3).


## 3. Verdicts

Exactly six:

| Verdict | Meaning |
|---|---|
| `CONFIRMED` | The premise holds, with evidence |
| `AMENDED` | Partly true; the finding states the correction |
| `REWRITTEN` | The premise is materially wrong; the finding replaces it |
| `FALSE-FRIEND` | A name, field or constant appears to support the premise and does not |
| `NOT-PROVABLE` | Cannot be established from the repository — a valid, final answer |
| `SUPERSEDED` | Replaced by a later finding; the ID is retained, and the verdict it carried is kept as `prior_verdict` (§2) |

### `NOT-PROVABLE` is a destination, not a defeat

Write this plainly, because it is the single most valuable line in this document: **where a claim
cannot be proved from the repository, the finding says so rather than inferring.** `NOT-PROVABLE`
is not what an agent reaches for after failing to find evidence — it is the correct verdict for a
premise the repository genuinely cannot settle, and landing there on a well-searched claim is the
system working as designed, not a shortfall to apologize for or paper over.

The failure it prevents is the one named in §1: an agent under pressure to produce findings, unable
to confirm a premise outright, reaches instead for the nearest plausible-looking line and files a
`CONFIRMED` or `AMENDED` against it. That finding is worse than no finding at all, because it reads
as settled and nobody re-checks a settled question. `NOT-PROVABLE` closes that path: it is a
complete, legitimate, terminal answer, and a package carrying several `NOT-PROVABLE` findings is
not a weaker package than one with none — it is a package that told the truth about the limits of
what the repository can say. A `NOT-PROVABLE` finding still carries `evidence` (§2): what was
searched, and why it fell short of settling the claim.

### Why `FALSE-FRIEND` earns its own verdict

An absent mechanism is easy to be honest about — nothing is there, so the finding says
`NOT-PROVABLE` or `REWRITTEN` (or `AMENDED`, for a rule that only restricts a surface the commit
lacks — *A rule about a surface the commit does not have*, below) and a careful reader keeps looking
if they need to. A
**plausibly-named** constant, column, or field is more dangerous than an absent one, because it
gives the reader a place to stop. A configuration key called `AUTO_APPROVE_THRESHOLD` reads as
though it supports a BRD premise about automatic approval; if it is in fact unused, or gates an
unrelated batch job, or is read by code that was deleted, a reader who finds it stops looking and
treats the premise as supported. `FALSE-FRIEND` exists precisely to catch that reader before they
stop: it says, in one verdict, "this name looks like your answer, and it is not" — something a
`REWRITTEN` or a `NOT-PROVABLE` finding, both silent about the decoy, would not surface on their
own.

### A claim that restricts a value

**A claim that restricts a value — to a range, a set or a format, to one per something, to never
changing once written — holds only where the restriction holds on every path that writes the
value**, and a `[CG#n]` that answers one is held to it. A guard runs only where it is called, so it
covers only the paths that call it: a check in a setter, a validator or one form settles nothing
about a writer that never reaches it.

So a `CONFIRMED` on such a claim names each writer of the value the repository holds, and shows the
restriction applied on it:

- every way the record holding the value is created — a constructor, a factory, an insert;
- every way the value is set or changed afterwards — a setter, an update, a patch;
- every input the value is taken from — a request, a message, a file read in — **including one that
  leaves the value out, and the value it is then stored with**: the default the language, the
  framework or the storage gives it;
- any other writer — a script, a migration, a direct write to the store, a second service in the
  repository writing the same store.

**Before writing `CONFIRMED`, look for the write that would break the claim**, not only for the guard
that supports it. A writer the restriction is not shown to reach makes the verdict `AMENDED` —
`REWRITTEN` where the verdict table makes the premise materially wrong — and the finding names that
writer and what it can store. Where the repository also holds the client that sends the request, the
finding says whether that client can send it without the value.

**Listing the writers found is evidence, not an absence claim, and owes no control.** A finding that
also says no other writer exists asserts an absence, and §2.2 applies to that sentence as it does to
any other. So does the `AMENDED` this subsection mandates: naming a writer the restriction does not
reach states that something is not there on that writer's path — no step on it applies the
restriction — and owes §2.2's control like any other absence read off a path, the same reading
pointed at a write path of the same kind known to apply such a restriction, as a writer of the same
value the finding shows applying it is.

The failure this prevents is §1's, met at the claim rather than at the line: a range check in a
setter cited as the whole support for "the value is always within the range", while a request that
leaves the value out builds the record without calling the setter and stores the type's default,
outside the range. The guard is real; it is not the whole answer, and a grounder and a blind
re-derivation that both read the line showing the gap can both cite the guard.

### A rule about a surface the commit does not have

**A premise that restricts or conditions a surface without asserting that the surface exists is
`AMENDED` where the pinned commit has no such surface**, with the correction `the surface does not
exist at <commit>; the rule is a requirement on new work`. "A not-for-sale book is never suggested",
ground against a commit with no suggestions feature, is the case: nothing violates it, so it is not
materially wrong, and nothing enforces it, so it is not `CONFIRMED`; it is true only vacuously,
which is the partial truth `AMENDED` records.

Two limits hold it in place:

- **The absence is an absence claim and owes §2.2's control.** Where the control fires, the verdict
  is `AMENDED` as above; where it fails, the search was never shown to work, and the verdict is
  `NOT-PROVABLE` with the failed control recorded, exactly as §2.2 says for any absence.
- **A premise that asserts the surface exists is not this case.** "The nightly export runs at 02:00
  UTC", ground against a commit with no export, states that something is there, and it is not: that
  premise is materially wrong and stays `REWRITTEN`. The test is the premise's own verb — one that
  says how a surface behaves where it occurs restricts it; one that says it occurs asserts it.

**Choosing the control's case.** The control on the surface's absence, whether the premise restricts the surface or asserts it, is the same search pointed at a surface of the same kind as the absent one — the sort of thing the premise is about: a list shown to a user for a suggestion list, a scheduled job for an export, an endpoint for an API call. Its case is chosen in this order, so that a grounder and a blind re-derivation, choosing apart, each reach a case that is present wherever the commit has one:

1. a surface of that kind the claim's own text names, where this commit has it — "never suggested or shown in search results" names the search results;
2. otherwise, the first surface of that kind that a search of this commit for the kind itself finds — for its ordinary names and for the construct the code uses for it, a route table for an endpoint, a scheduler's registration for a job — taken in the order `git grep -n` prints its matches, path then line, and read to confirm it is a surface of that kind before it is used.

Which case of the kind is chosen does not move the verdict; whether the commit has one does. So a control is never recorded as failed for want of a case until that search for the kind has been made.

**A commit that holds nothing of the surface's kind at all is a case of its own.** A rule about a screen, ground against a repository that holds only database migrations, leaves the control no case to point at: the search for the kind finds none, so the search for this surface was never shown able to find one. The verdict is `NOT-PROVABLE`, its control recording the search for the kind and that no surface of that kind exists at this commit, ending `— no match` as a failed control does (§2.2). That keeps it apart from this subsection's rule, where the commit builds surfaces of that kind but not this one, the control fires and the surface's absence is settled: here this repository is not where surfaces of that kind live, and the finding says that much and no more. It is `NOT-PROVABLE` because its control could not fire, never on the ground that the rule is about another system.

**Where a run grounds several repositories, each finding answers for its own commit, and the rule applies in each unchanged.** A claim is ground once per repository, and the surface its premise is about may live in one repository of the run and not in another. The second worked example is that case: "A not-for-sale book is never suggested", ground against a run's storefront, which builds suggestions, and its back office, which builds none. In the back office the search for a suggestion surface finds none, and the same search pointed at a surface of the same kind that the back office does build — its catalogue listing — finds that one, so the control fires and the finding is `AMENDED`, with the correction above; the storefront's own finding on the same requirement says whether the rule holds where suggestions are built. **The back office's finding is never `NOT-PROVABLE` on the ground that the rule is about another system**, or that the surface could live in a repository this one does not contain. That ground says nothing about the search, which the fired control has shown sees surfaces of this kind here, so a `NOT-PROVABLE` resting on it would say the repository cannot settle what it has settled: that the surface is not at this commit. A premise that asserts the surface exists is `REWRITTEN` there, on the same terms. The correction speaks for this commit alone — the rule binds new work here, should the surface be built here — and names no other repository: the finding rests on this repository's search alone, so it holds no evidence of where the surface lives, and the finding of the repository that has the surface is the record of that. `NOT-PROVABLE` stays the verdict on its own grounds: a control that fails — a commit with nothing of the surface's kind, which leaves it no case, among them — or a repository that holds the surface while the behaviour the claim describes is decided by code it does not contain — a service it calls, a store another system writes.

The worked pairs are the reason for this subsection. Of four such restricting premises on one live run, the grounder classed all four `AMENDED` while the blind re-derivation classed two `AMENDED` and two `REWRITTEN`, and §8's `contradict` branch rewrote the two — so one corpus carried two verdicts for one shape of premise, decided by which side ran last. On another, one slice ground against seven repositories, the two sides split wherever the surface lived in another repository of the run, one writing `AMENDED` and the other `NOT-PROVABLE` — *this repository is not the system the rule is about* — and the same branch rewrote several hundred findings, most of that slice's contradicts. `code-grounder` and `grounding-verifier` both apply this rule as written here, the order the control's case is chosen in and the several-repository case included, so the two sides read the rule alike rather than racing on it.

## 4. Baseline integrity

Before any finding is written, every repository grounding reads is pinned and proven clean **in
content, not merely in `git status`**.

### Entry point: `baseline-integrity`

Run once per repository, before the first finding against it:

```bash
git -C "<repo>" rev-parse HEAD                      # record in baselines.md
git -C "<repo>" diff --ignore-cr-at-eol --stat      # must be empty
git -C "<repo>" status --porcelain                  # any entry -> line-count comparison
```

1. **`rev-parse HEAD`** pins the commit every `file:line` in the package will cite. Record it in
   `baselines.md` — in the same write as the findings pinned to it, never before them, so a run that
   stops after this procedure and before its findings are written leaves the previously recorded
   pin standing (`product-workflows:prd-ground` Phase 3). **An entry names its repository by slug**:
   the last path segment of the clone's `origin` remote URL — what follows its last `/`, `:` or `@`, once any trailing `/` and then a trailing `.git` are stripped — the identifier
   `product-workflows:prd-ground` Phase 1 resolves a named repository by — or, for a clone with no
   readable `origin`, which Phase 1 reaches only through an absolute path (its zero-match
   escalation's *Specify a different absolute path* option, or a path `--repos` or its repo prompt
   gave), the basename of that clone's directory, the one name a typed run and `product-workflows:brd-split`'s
   *Ground now*, which passes the bare path, both have for it — save where an earlier entry
   records that clone under another name, a renamed directory's or one a run before
   `product-workflows` 3.33.3 wrote, and the operator confirms it at that command's Phase 3
   (*A clone with no readable `origin`, renamed*): the entry's name is then the slug, so one
   repository is never recorded under two. Otherwise never a directory name, and never a path: a slug
   is the same in every clone of a repository and at every mount point, so an entry still names its
   repository after the clone moves, and two entries name one repository exactly where their slugs
   are equal. Every reader that compares entries, or an entry with a resolved repository, compares
   slugs.

   **An entry is one block, in exactly this layout**, appended at the end of the file and never
   edited once written — later runs and `/brd-interview` parse it, and a layout each run improvises
   is a pin a reader misparses:

   ```
   - date: 2026-10-26
     repo: bookstore-api
     commit: 4f1c9ab0d2e7c35a91b8f6e04c2d7a5b9e13f860
     integrity: clean
     finding: [CG#3]
   ```

   `date` is the run's date; `repo` the slug above; `commit` the full SHA `rev-parse HEAD` printed,
   never abbreviated — the pin itself, which the baseline finding's own `commit` field records too,
   so a reader comparing the two compares equal strings; `integrity` is `clean`, or one line saying what steps 2–3 reported; and `finding`
   is the baseline `[CG#n]` minted for this pin (§4.1). Keys in this order, one space after each
   colon, as §2.1 fixes for a finding. An entry written before this layout existed is read by these
   fields wherever it carries them, and reported where it lacks one, never rewritten.
2. **`diff --ignore-cr-at-eol --stat`** must produce no output. `--ignore-cr-at-eol` is not
   optional: without it, a checkout can report hundreds of modified files that differ only in line
   endings, and a gate that fires on every line-ending checkout trains its own operators to ignore
   it.
3. **`status --porcelain`** — any entry it reports still needs a line-count comparison against the
   pinned commit before the repository is trusted, even when step 2 came back empty. `--porcelain`
   surfaces untracked and renamed paths that a `--stat` diff against `HEAD` would not.
   **Take the path for that comparison from `git -C "<repo>" status --porcelain -z`, never from the
   form printed above.** `--porcelain` wraps a path carrying a space, a `"`, a `\` or a non-ASCII
   byte in double quotes and octal-escapes the non-ASCII bytes — `workflows-core:specs-repo-git`
   §2.1 states the same hazard for its own classifier — and `git show <sha>:"<quoted path>"`
   resolves to nothing, so the comparison is silently skipped for exactly the paths a person is
   likeliest to have left lying about. Under `-z` each record is NUL-terminated and the path is
   emitted raw. The block above keeps the readable form deliberately: it is what the customer's
   reviewer runs and reads by hand (`product-workflows:brd-package` Part 4).

**Four files carry this triad, so a change to it here is a change in four places — `grep -rln --exclude=CHANGELOG.md 'ignore-cr-at-eol' plugins/`, run from the repository root and less this file, is the recipe rather than a list to keep in step; the exclusion is not cosmetic, since the release record that states this recipe put the token into a changelog in the same commit — and two of the three that execute it diverge deliberately rather than by oversight:** `product-workflows:prd-ground` Phase 3, `product-workflows:brd-package` Part 4 and `product-workflows:grounding-verifier` step 1 each write the three commands out, and only `/prd-ground` takes step 3's `-z` path read, because it alone goes on to read a reported path — `/brd-package` prints the block for the customer's reviewer to run by hand, and `grounding-verifier` compares `HEAD` against a pinned commit and reads no path at all. The fourth executes nothing: `/prd-ground`'s own documentation page states the same three commands with the same flag, so it moves with them.

**The failure this prevents:** without this check, every `file:line` this package produces is a
citation into an unidentifiable snapshot — a reviewer, or the customer's own reviewer, cannot tell
whether the line a finding names is the line that exists on disk today. Baseline integrity is what
makes a citation checkable at all.

The outcome is recorded as **a `[CG#n]` finding**, the same prefix as any other code-grounding
output — a verified fact about a code repository at a commit is exactly what `[CG#n]` denotes, and
baseline integrity is not exempted from the record it protects by inventing a prefix of its own.
The same three commands are handed to the customer's reviewer in the delivery prompt, so the
customer can re-run them against their own checkout rather than take the package's word for the
pin.

### 4.1 A baseline finding differs from a claim finding in four ways, and each has a consequence

Sharing the `[CG#n]` prefix is deliberate (above), but a baseline finding is an answer about a
**repository**, not about a requirement row. Four rules follow, so that a consumer written against §2's
record does not treat it as one:

1. **Its `claim` is not a requirement premise** — not a `[BR#n]`, and not an `[AC#n]`/`[FR#n]`/`[US#n]`
   either. It reads "baseline integrity: `<repo>` is pinned at a
   verified, unmodified commit". Anything that resolves a finding back to the requirement it answers
   finds none, and that is correct rather than a missing link.
2. **Its `evidence` carries command output, not `file:line`.** The three commands' results *are* the
   evidence, and §2's never-blank rule is satisfied by them. A consumer expecting a path list gets
   none.
3. **It is never `consumed_by` anything, and `none` on it does not mean "unconsumed".** There is
   nothing for a PRD, an ARD or a specification to draw *from* it — it asserts that a commit is
   identifiable, which is a precondition of every other finding rather than content of its own. So
   **a report that lists what is still `consumed_by: none` excludes baseline findings**, and says it
   excludes them. Counting them would put one permanently-open item per repository into every such
   report, on every run, with no action that could ever close one — a gap that cannot be closed
   trains its reader to skim the list that also carries the real ones.
4. **It owes no `control`** (§2.2). Its "unmodified commit" reads as an absence, so a consumer that
   settles owed-ness by asking whether a finding asserts one demands a control, finds none, and
   overturns every baseline finding on every run.

**Verification is unchanged and is not an exception.** `grounding-verifier` re-derives a baseline
finding by re-running `baseline-integrity` against the commit it was handed, which its blind
step does first for every batch that rests on code — so the re-derivation *is* that re-run,
and the outcome its comparison returns is a real outcome, not a courtesy.
Its `own_evidence` for such a finding carries the same command output the finding does, in
place of the `path`/`lines` shape a claim finding uses. A baseline finding with no outcome
blocks `/brd-split` exactly like any other (§8); none of this section excuses it from the
gate.

**A run that mints a baseline finding supersedes that repository's earlier baseline findings — each
`[CG#n]` an earlier `baselines.md` entry for it records, resolved against the blocks parsed (§2.1)
and never matched out of a `claim`, that does not already read `SUPERSEDED`.**
`product-workflows:prd-ground` assigns a fresh baseline id on every run that grounds code, so
without this each re-run would leave one more live finding asserting the same repository's pin.
Each earlier block takes `verdict: SUPERSEDED`, its verdict as `prior_verdict`, and a note naming
the fresh finding, every other field — its `outcome` included — as it stood: the supersession §2
and §8 define. An earlier entry that records no id, or an id no block carries, supersedes nothing,
and the run reports it rather than searching the file for a block that looks like a baseline.
Nothing re-verifies a block retired this way; the run that retires it verifies its successor.

**A downstream's lineage check leaves baseline findings out** (`workflows-core:document-lineage` §2): it names them by the `finding:` ids `baselines.md` records, never by their `claim`, so a re-run that only re-pins a repository is no move for the decision register or any specification.

## 5. Horizon

Every finding carries one of two horizons:

| `horizon` | Meaning |
|---|---|
| `current` | True of the pinned commit, and no declared prerequisite's decisions change it |
| `will-change` | True of the pinned commit, but a prerequisite decision makes it false once built |

**A `will-change` finding names the prerequisite decision that overturns it.** Naming the
prerequisite BRD alone is not enough — a prerequisite can carry many decisions, and only one of
them is the one that overturns this particular finding; the finding names that specific decision.

Grounding reads only a prerequisite's **frozen** decisions, never speculation, a draft position, or
an interview answer still open for revision. **"Frozen" is a field, not a judgement: it means
`status: decided`**, the second of the five statuses `product-workflows:decision-register-format` §3
fixes, and nothing else qualifies — `open` and `reopened` may not be consumed downstream at all,
`superseded` and `withdrawn` describe a position no longer held, and an `[AS#n]` never reaches
`decided` (§7 there). A reader that weighed how settled a record *sounds* instead of reading its
status would be inferring the one thing the register records outright. **A prerequisite whose
decisions are not yet frozen
contributes no `will-change` horizons at all** — there is nothing stable enough to name, so every
finding that touches it stays `current`, and that absence is itself reported rather than silently
assumed. A `will-change` finding is not deleted once its prerequisite ships and the code catches up
— it stays as a true record of what the pinned commit showed; what changes is that a *later*
finding supersedes it (§3, `SUPERSEDED`) — at a *later* commit once the code has caught up, or at
the same commit where a grounding run's horizon pass sees the naming decision ship.

**A finding's `horizon` and `prerequisite` are never moved in place once the finding is written.** A
decision taken on a finding records its id, not its horizon, so a horizon rewritten under that id
would leave the decision standing on ground it was never taken on — the same failure §8's
`contradict` handling avoids for a verdict. Where a grounding run would move either field on a
finding already written, it supersedes the finding instead: the block takes `verdict: SUPERSEDED`
with its verdict as `prior_verdict` (§2) and every other field as it stood, and a successor with the
next id in its prefix carries the same `claim`, `commit`, `altitude`, `verdict`, `evidence` and
`control` — and, on a `[DG#n]`, its `class` and any `cites` — the new `horizon` and `prerequisite`,
`consumed_by: none`, and a note naming the id it supersedes — or, where
the run cannot give a successor what its verifier needs, none, the note then naming the horizon it
would have written and why no successor can be placed, so that no stale horizon is left standing.
The run produced that successor, so it is unverified until §8's verifier re-derives it like any
other of the run's own findings. A finding the run itself produced and has not yet written takes its
horizon directly. `product-workflows:prd-ground`'s *Horizons* phase holds the full procedure.

The motivating shape: a finding says a mechanism does not exist, and a prerequisite BRD has already
decided to build exactly that mechanism. The finding is not wrong — it is true of the code under
review — but a decision built on it is standing on ground that is about to move. `horizon` exists so
that shape is visible to whoever writes the decision, not discovered later when the prerequisite
ships and the assumption quietly stops holding.

## 6. Design grounding

### 6.1 Where frame sets live

**`design/` is a reserved subdirectory of any folder under `specifications/`** — a BRD folder, a PRD
folder, or an Epic folder alike. Each of its immediate subdirectories is **one exported frame set**:
screen or report images plus **an index file** naming what each frame depicts.

```
<any-specs-folder>/design/<frame-set-name>/   <images…> + an index file
```

**The index is not optional, and its absence is recovered only by writing one.** `design-grounder`
returns `NO_INDEX` rather than reading the directory, because a filename is not a reliable statement of what
a frame shows, and a finding citing a frame the agent cannot actually identify is worse than no
finding. The index may be named by whatever the frame-set convention uses — a manifest, a captions
file, a README enumerating the frames — but something must map frame to subject.

**The way out is `/workflows-core:frames <ADDRESS>`**, which looks at the frames of every set in one
resolved folder and writes the index this section requires; an index a person writes by hand, in any of
the forms above, serves as well. Any command or agent that reports
`NO_INDEX` to a human names it: a refusal whose remedy is not stated reads as a dead end, and the
hand-export it fires on is the ordinary way a frame set arrives.

**The location is stated here once and cited, never restated.** A command that re-derived it would
be a second copy of a path rule, which is how the copies drift.

**A frame set's name is read back from the tree, so a reader holds it to
`${CLAUDE_PLUGIN_ROOT}/references/addressing.md` §2's class before any command is built from it.**
A command that lists a `design/` folder's subdirectories tests each name — as text for a `'`, then
with that section's program, or inside a program that builds no command from a name — and a set
named outside the class is one it reads nowhere: it is named by its position, with its remedy, as
§2's *A folder refused by its name* says, `<P>` the `design/` folder's path, and an agent with no
shell is handed only a set its caller has tested. `/frames` indexes no such set,
`/product-workflows:prd-ground` records it `refused: name` in its census and grounds it nowhere, and
`/product-workflows:brd-split`'s design gate stops on it.

**Defining the location is not the same as consuming it.** `design-grounder` is dispatched by
`/prd-ground` and by nothing else — `/frames` indexes a set on any route; it never reconciles one.
`/prd-ground` now reads a `design/` folder as a frame set on both routes: the BRD route's `[BR#n]`
inventory, and — in this same increment — the idea route's PRD-level `[AC#n]`/`[FR#n]`/`[US#n]`
inventory. A PRD folder on the `/idea` route holds one whenever an image that idea's source reaches
— directly or through a page it links — was taken by `/idea`'s link walk and read by
`figure-reader`. Grounding it is optional on that route — nothing gates on it — so a set
`/prd-ground` has not yet been run against is not a gap in this section: it is a run nobody has
asked for yet, which `/prd-ground` settles the moment an operator invokes it.

**Two commands WRITE a frame set's index, and §6.2 is the one format both write.** `/idea` Phase 4.5
copies the images it actually read into `<PRD-folder>/design/idea-sources/` and indexes that set;
`/frames` (re)builds the index of **every** `design/*/` set of one resolved folder, whatever kind of
folder that is. **Writing images into a set without its index was never an option**: the paragraph
above makes a missing index a refusal, so images dropped into a frame set with no index would
be a directory `design-grounder` refuses on sight. That is also the state a human produces by
exporting frames and dropping the folder in, and it is exactly what `/frames` exists to repair — the
requirement above is strict *and*, until that command, had no recovery but hand-authoring an index.

**Writing an index is not consuming one, on either route.** Neither writer dispatches
`design-grounder`, produces a `[DG#n]`, consults an index as evidence, or reaches a verifier — `/idea` Phase 4.5
stops at the index exactly as `/frames` does. The index makes the frame set *readable* — it does not
make anything read it. **`/frames` is not that capability and must not be read as it having
arrived**: it describes frames so that a set *can* be read, and reconciles nothing against any
requirement. Indexing makes frames readable; grounding makes them `[DG#n]` findings, and only
`/prd-ground` does the second — on both routes now, since it takes its inventory from a BRD's
`[BR#n]` rows or, on the idea route, a PRD's `[AC#n]`/`[FR#n]`/`[US#n]` rows. This paragraph exists
to foreclose the mistake of reading `figure-reader`'s transcriptions, `frame-describer`'s
descriptions, or either writer's index as itself being that reconciliation: a frame set becomes
evidence only once `/prd-ground` grounds it, never at the moment it is written or indexed.

**Reading a picture is not design grounding, and the family's picture readers do the first without
the second.** `product-workflows:figure-reader` transcribes the images an idea source or a
customer's BRD links, directly or through a page it links, for `/idea` and `/brd-intake`;
`frame-describer` reads the frames of a set being indexed. Each returns an account of what it saw,
and neither account is evidence: `frame-describer`'s, and `figure-reader`'s on the `/idea` route,
are **context** for a description or a grill, and `figure-reader`'s on the BRD route is the plugin's
reading of the customer's own image, from which requirements are extracted
(`product-workflows:brd-format` §1.2). Neither agent produces a `[DG#n]` or reaches a verifier, so
none of this section's *finding* requirements applies to them: the index rule above exists because a
*filename* is not a reliable statement of what a frame depicts, which is the right standard for a
finding someone will act on and the wrong one for an account whose whole job is to say what an image
the operator or the customer handed over shows. What the two index writers, `/idea` and `/frames`,
inherit from this section is the index obligation alone — because that one is about the directory,
which they create or repair, rather than about a finding, which neither makes. `brd/brd-figures.md`,
which `/brd-intake` writes from `figure-reader`'s transcriptions, is not a frame-set index and sits
in no `design/` directory, so that obligation does not reach it.

### 6.2 The frame-set index

**The format §6.1 makes mandatory is fixed here, once, and every writer cites it.** It lived in
`product-workflows:idea-format` while `/idea` was its only author; `/frames` is a
second author, and one format with two authorities is the defect family this plugin family keeps paying for.
That file now states only what `/idea` contributes to a row and cites this section for everything
else. It belongs here rather than there because it is the *satisfaction* of §6.1's requirement, and a
requirement and its satisfaction drift apart the moment they live in different files.

`<any-specs-folder>/design/<frame-set>/index.md`:

```markdown
---
kind: frame-set-index
key: <the resolved folder's own key, read from its frontmatter, never parsed from its name>
frame_set: <the frame-set directory's own name>
written_by: <the command that last wrote this file>
---

# Frame set: <frame-set>

Every frame this set holds. The set accumulates across runs and across commands, so a row may well predate the run that last wrote this file. Each description is the describing agent's own account of what the frame shows — **context, not evidence**: what somebody drew, not what anything does.

| Frame | Linked from | What the frame shows |
|---|---|---|
| `toggle-01.png` | `attachments/dark-mode.md` | <the description, verbatim> |
```

**The paragraph under the heading is one line, and a writer copies it as one line.** An index is an
artifact a person reads, so `workflows-core:prose-formatting` governs it — never hard-wrap prose —
whatever the wrap of this reference around it; the template carried the paragraph wrapped at this
file's width until 1.7.1, and a writer copying it verbatim wrote hard-wrapped prose into every index.

**`index.md` is the name a *writer* writes.** §6.1 lets a *reader* accept whatever name the frame-set
convention used, because a set exported elsewhere may already carry a manifest under another name. A
writer has no such excuse, and picks one name so that two writers never leave two indexes disagreeing
in one directory. A run that finds an index under another name **reads it as §6.1 already permits any reader to, adopts every row it can resolve into the `index.md` it writes, and still never edits the original.** The two halves are separable and both matter: a writer that rewrote that file would be fixing a shape it never defined, which is what this rule has always forbidden — but a writer that *ignored* it threw away an operator's curated descriptions and re-emitted every frame as `_no description on record_`, so a set that already had a hand-written manifest came out worse for being indexed. Adoption is not a new tolerance; it is the reader tolerance §6.1 already grants, finally used by the one participant that had been declining it.

**What adoption carries, and what it does not.** A row is adopted when its image resolves to a file in the set's own listing and it carries a description; that description is preserved **verbatim**, under the same rule §6.2 step 2 applies to a row in a real `index.md` — a writer preserves what it did not produce and does not judge it. A row naming an image the listing does not hold is **not** adopted and is reported, because the frame it describes is not in this set. A file the run cannot parse into rows at all is reported and nothing is adopted from it — never a partial guess. The original stays byte-for-byte as it was, and the report names both files so the operator can retire the older one deliberately.

**`key` is read, never parsed** — `${CLAUDE_PLUGIN_ROOT}/references/addressing.md` §4, the same rule
every resolver follows. **`written_by` names the command that last wrote the file**, so it changes when
a second writer rebuilds an index the first one authored; it is a record of authorship, never a claim
of ownership, and no rule anywhere keys off it.

**`Linked from` is provenance, and it is frequently absent.** Where the frame arrived through a link —
`/idea` vendoring an image that an idea source, or a page it links, pointed at — it names the file
that carried that link by a path **relative to the folder holding `design/`**: the copy the writer
vendored of that file (`attachments/dark-mode.md`), or the file itself where it already sat in that
folder. A writer never writes a path on the operator's machine, which resolves for nobody else who
reads the record. Where nothing linked the frame — a human exported the frames and dropped the
folder in — or the file that linked it has no copy in the folder, it is `—`. **A row written under
the older rule** — `workflows-core` 1.7.0 and earlier, when this column held the linking file's
original path — may name an absolute path on the operator's machine; step 2 keeps it as it stands,
as it keeps every described row whose frame is still there.

#### The reconciliation contract

**The index is rebuilt from the frame set as it stands on disk, never from the list of images the run
itself produced.** A set accumulates, so from the second run onward "what this run touched" and "what
the set holds" are different sets — and writing the smaller one leaves every earlier frame sitting in
an indexed directory that identifies none of them: the state §6.1 makes a refusal, reproduced at row
granularity and silently. Nor can the run repair it from its own inputs, because a run holds no
description for a frame it never looked at.

Every writer runs exactly these steps, **after** whatever files it was going to add have landed:

1. **List the images actually in the directory** — every file carrying one of the **frame
   extensions**: `.png`, `.jpg`, `.jpeg`, `.gif`, `.svg`, `.webp`, case-insensitive. `index.md` is not
   a frame and is never a row.

   **This set is defined here and nowhere else, and every writer lists by it.** Two writers of one
   index listing by two vocabularies is not a difference of taste: a file one includes and the other
   does not is a row the second writer drops at step 5 and reports as an image that is no longer
   there, while it sits in the directory — reproducing at row granularity the exact failure that moving
   this format into one authority was meant to end. The set is the extensions a reader can actually
   open, because a frame nothing can render can never carry a description and would hold a permanent
   placeholder that rejoins the describe set on every run, defeating convergence. A file in the
   directory outside this set is **not a frame and never a row**; a writer that finds one names it once
   in its own report so it is visibly not indexed rather than invisibly missing.
1a. **A set that once held frames and now holds none is reported as stale, not silently left.**
   Step 6 forbids writing an index where the listing is empty, and step 5 requires dropping every row
   whose image is gone; on an all-gone set those pull against each other, and the resolution is step 6
   — nothing is written and nothing is removed. That leaves an `index.md` every row of which is, in
   step 5's own words, a promise that resolves to nothing, and because an index is *present*
   `design-grounder` will not return `NO_INDEX`: it will try to read frames that are not there. So the
   writer **names that set explicitly as stale** — the index path, its row count, and that every row's
   image is gone — rather than folding it into "skipped for holding no image". Nothing is deleted here:
   an operator who moved frames out temporarily has not asked for their descriptions to be destroyed,
   and the descriptions are the expensive part.

2. **Preserve every existing row whose image is still in that listing, verbatim** — the frame, its
   `Linked from`, and its description exactly as they stand. A run cannot reproduce a description it
   never received, so a row it cannot reproduce is a row it must not rewrite. **One exception, and it
   is that reason read forwards**: a row whose description is step 4's literal `_no description on
   record_` holds no description to preserve, so a writer that *can* obtain one replaces that row
   instead of preserving it. A writer that cannot leaves it exactly as it stands. Without this
   exception the placeholder would be permanent, and step 4 would convert every cap into a frame
   nothing could ever describe.

   **The exception is keyed on that one literal, and step 4's other placeholder is deliberately
   outside it.** A row reading `_could not be read: <reason>_` records a describer that *looked* and
   failed, not a run that never looked, so it is preserved like any real description and does **not**
   rejoin the describe set. Retrying it costs one read per run to reproduce the identical failure,
   forever, while consuming budget a frame that could succeed would have used — and it never
   converges, which is the property the cap's own recoverability argument rests on. A live run met
   exactly this: three oversized exports returned to the describe set on every future run, with
   nothing about the set having changed.
3. **Append one row per frame this run accounts for and the index does not, in run order**, after the
   rows already present, built from that frame's description — **transcribed verbatim, never
   invented** — and its `Linked from` as defined above. A writer that holds no link for the frame
   writes `—` there; `/frames` holds none for any frame, so every row it appends reads `—`. What a
   run "accounts for" is the one thing that differs per writer, and the table below is where each
   writer's answer is recorded.
4. **A frame in the listing the run accounts for in no way still gets a row** — `—` in `Linked from`,
   and one of **two** literals in the last column. Something the run cannot speak for put that frame in
   the set, or a cap or a failed read stopped the run from looking at it. Omitting it would rebuild the
   exact defect this contract exists to prevent, and inventing a description for it is the inference
   §6.1 forbids. **Report it**, with the run's reason where it has one, so the operator knows a re-run
   has work left.

   Which literal is decided by **whether a re-run would do anything different**, and nothing else:

   - **`_no description on record_`** — the run **never looked at this file**: the cap bit before it,
     the frame is accounted for nowhere, the describing agent failed for the whole set rather than for
     this file, or it rejected the *entry* without ever opening the file. A re-run reaches it with a
     fresh budget, so step 2's exception puts it back in the describe set and the set converges.
   - **`_could not be read: <reason>_`** — the describing agent **opened this file, or tried to, and
     could not read it**. Nothing about a re-run changes that, so step 2 preserves the row and the
     frame is not retried. The reason goes inside the literal because it is the operator's whole
     remedy: an oversized export is re-exported smaller, a mislabelled file is taken out of the set.

   **The test is whether the file was reached, not whether a reason came back**, and the two are easy
   to conflate. A describer that rejects a malformed *entry* — a path where a basename was expected —
   has said nothing about the file, which it never opened; that is the caller's input shape, and a
   corrected re-run is exactly what should retry it. Only a reason that is a fact **about the bytes**
   puts a row in the second group.

   **A preserved failure is not a permanent one, and the report says how to clear it.** Once the file
   itself is fixed, the way back into the describe set is to delete that row — the frame then has no
   row at all, and step 3 appends and describes it. That is one line for an operator who has just
   replaced the file, and it is the only thing keeping "do not retry" from meaning "never again": a
   writer cannot tell a replaced file from the original, because nothing in the set records what it
   read last time.
5. **A row whose image is no longer in the listing is dropped**, and reported. The index states what the
   set holds, and a row naming a frame that is not there is a promise `design-grounder` would resolve to
   nothing. Nothing is restored and nothing is re-copied: this step reconciles an index with a directory,
   it never manages the directory.
6. **Write the index whenever that listing is non-empty** — not only when the run added something. A
   re-run that added nothing writes it too, and, with every row preserved and none appended, writes back
   exactly the file that was there. Where the listing is empty, or the directory does not exist, **write
   nothing and create nothing**: an empty index is a claim about a set that does not exist, and an empty
   `design/<frame-set>/` is a directory `design-grounder` would open for nothing.

**The index is written whole or not at all.** Steps 1–5 resolve every row before step 6 writes the file
once, so a run stopped by a cap, an unreadable frame, or an image nothing could describe still leaves a
**valid and complete** index — every frame in the listing carries a row — rather than a half-written
one. What such a run leaves behind is step 4's placeholder and a report saying so; step 2's exception is
what lets the next run finish the job for the frames a re-run can actually reach, and step 4's second
literal is what stops the ones it cannot from making every future run report unfinished work it can
never finish.

**What each writer accounts for.** The steps above are identical for every writer; only this differs:

| Writer | The frames it accounts for | Where a new row's description comes from |
|---|---|---|
| `/idea` | each image it copied into `design/idea-sources/` this run | `idea-reader`'s per-image `description` — `figure-reader`'s `depicts` sentence for that image |
| `/frames` | each frame `frame-describer` read for the set this run | that agent's per-frame `description` |

Neither invents one. An image `/idea` never had transcribed is not copied, so it reaches step 4
only as a copy an earlier run or a person left in the set **without a row** — one with a row is
preserved at step 2 — and this run accounts for that copy nowhere; a frame `/frames` could not
describe, or did not reach before its cap bit, is accounted for nowhere either. Both land on step 4,
and both are reported.

### 6.3 The four reconciliation classes

`design-grounder` reads an exported frame set — screen or report images plus an index — and
reconciles it against the requirement inventory it was handed — a BRD's `[BR#n]` rows, or a PRD's
`[AC#n]`/`[FR#n]`/`[US#n]` rows — in exactly four classes:

1. **A frame shows a field no requirement ever asks for.** The design carries more than the
   requirement asked for; the finding names the field and the frame. There is no requirement to
   name, so its `claim` is `none — frame-only: <field>`, `<field>` being that one field's label
   exactly as the frame displays it: one finding per field, so two unasked-for fields on one frame
   are two findings told apart by that token (`product-workflows:design-grounder` writes it,
   `product-workflows:brd-interview`'s successor test matches on it).
2. **A requirement asks for a field no frame shows.** The inventory names something the design
   never surfaces; the finding names the requirement id and the frame set that was checked.
3. **A frame contradicts the requirement text.** The design and the requirement disagree about the
   same behaviour — for instance, a synthetic BRD requiring a single combined status column while
   the exported frame shows the same information split across two separate columns.
4. **A frame implies a capture the code cannot perform.** This class is why design grounding
   exists: it is where "the report shows who approved this record" meets "no write path in the
   pinned commit records an actor." **This class always cites a `[CG#n]`** — whether the code can
   perform the capture is a code-grounding question, and `design-grounder` answers it by pointing
   at the finding that settled it, never by re-deriving the code answer itself. A `[DG#n]` of this
   class carrying no `[CG#n]` citation is incomplete.
   **A citation that is present and wrong is worse than one that is absent, so the requirement is
   not only that a `[CG#n]` is named but that it is the right one: the cited finding's `claim`
   names the same requirement id as the citing `[DG#n]`'s own `claim`.** An absent citation is
   visibly incomplete and a reader stops; a citation that resolves sends the reader to a real
   finding about a different requirement, which they have no way to detect. Both values sit in
   the two records, so this is checkable wherever both are on hand — `product-workflows:bundle-packaging`
   §6 is the first consumer to check it, at the point the findings are copied in front of a customer.
   **A class-4 finding's standing is derived, not its own, and that is the half a resolving citation
   hides.** Every other finding stands or falls on a search its own writer ran; this one stands on a
   conclusion another finding reached, so it goes stale when that finding moves while its own record
   shows nothing — the ids still match, the citation still resolves, and the correctness test above
   passes on a pair that now disagree. **Wherever a cited `[CG#n]`'s `verdict` is replaced — in
   place, by §8's `contradict` handling of an own-run finding, or by a supersession, which a
   re-grounding run writes, and §8's `contradict` handling of an on-file finding and §5's horizon
   rule write too — every
   class-4 `[DG#n]` citing it is re-derived or superseded alongside it, never left standing.** A
   class-4 finding
   outliving its own foundation is the one way this class reads as settled while resting on nothing,
   and a reader cannot detect it: they follow a citation that resolves.
   **A class-4 finding answers for one commit: that of the `[CG#n]` it cites.** Where a run grounds several repositories, findings on the same requirement come from more than one of them, told apart by their `commit`, and a capture one repository does not perform another may perform; and the design pass is not always handed them all, since an on-file finding a run did not ground again is not among them. So a class-4 finding says that the capture is not performed at that commit, and never that the code — every repository of the run — cannot perform it, even where every other repository's finding it was handed says the capture is absent there too: those findings are not yet verified when the design pass runs, verification may rewrite any of them, and the rule above re-derives a class-4 finding only when the finding it cites moves, so a claim resting on them could go stale with nothing to catch it. Each repository's own finding on the requirement is the record of what that repository performs. A class-4 finding that claims more than its cited finding's repository is the cross-repository form of a wrong citation: it sends a reader to a real absence in one repository as though it were the whole system's.

## 7. The derivation matrix

Optional (`--derivation-matrix`); one row per data element the BRD asks to display or store, under one `## Derivation matrix` heading in `code-grounding.md` — its heading, lead-in and table, never a `- id:` block after the table, which is a finding — that each run writing a matrix **reconciles row by row**, never appending a second: a row the run derives again unchanged is left byte for byte, so a re-run that derives the same rows changes nothing, and `workflows-core:document-lineage` §2 reads the section at implementation altitude. This
is what converts a vague reporting or data requirement into a build list — naming, for each
element, the physical source it would actually come from. Always **implementation-altitude**: even
a BRD requirement written at product altitude decomposes here into implementation facts about where
each element lives.

Seven classes:

| Class | Meaning |
|---|---|
| `EXISTS` | The element is already captured and stored, unchanged |
| `DERIVED` | Computed from data that already exists, not stored directly |
| `NEW-CAPTURE` | Nothing today records it; a new capture point is required |
| `NEW-CONFIG` | Not data at all but a configuration value that must be introduced |
| `PARTNER` | Sourced from a partner or external system, not this codebase |
| `DEFERRED` | Deliberately not resolved by this grounding pass; named as future work |
| `DEPENDENCY` | Available only once a named prerequisite decision ships (§5) |

## 8. Verification

**A finding is not evidence until independently re-derived by a different agent.** `grounding-verifier`
runs as a separate pass of two dispatches — a blind re-derivation, then a comparison — on a
different agent from whichever wrote the finding it is checking.

**The verifier does not check citations.** Confirming that a cited `file:line` exists and contains
what the finding says proves only that the citation is real — it does not prove the citation
answers the claim. Instead, `grounding-verifier` independently re-derives the claim **from whatever
source the finding rests on**, starting from the requirement premise — a `[BR#n]` on the BRD route,
an `[AC#n]`/`[FR#n]`/`[US#n]` on the idea route — rather than from the finding's evidence, and
returns one of four outcomes, each with its own evidence, decided in the comparison step from the
blind re-derivation's result and the original.

**Independence is structural, not a discipline the verifier keeps.** The step that re-derives is handed the requirement premise and the source the finding rests on, and nothing of the finding's answer — not its `verdict`, its `evidence`, its `control`, or a class-4 `[DG#n]`'s `cites`, and not the specs repository's files or history, which can name them. An agent cannot un-read text in its own context, so a re-derivation whose input carried the answer is anchored to it however carefully it was told not to look. Verification is therefore two steps, each its own dispatch: a blind re-derivation, which refuses an input carrying any of those fields, then a comparison, which is handed the original beside the blind result, runs the original's control, and decides the outcome without revising the blind result. `product-workflows:prd-ground`'s *Verify* phase dispatches both; `product-workflows:grounding-verifier` owns each step's inputs.

**Which source that is follows from the finding, not from the verifier's convenience.** Which
finding rests on what, and which anchor inputs are therefore required of a caller, is the table in
`product-workflows:grounding-verifier`'s Inputs section — the single owner of that matrix, including its
fail-closed treatment of an absent or unreadable `class`. It is not restated here. What this
section fixes is the consequence that makes the matrix necessary: demanding a commit of a
design-only finding would leave it permanently unverifiable, and a finding that can never carry an
outcome can never become evidence by the rule below.

| Outcome | Meaning |
|---|---|
| `agree` | Independent re-derivation reaches the same verdict |
| `extend` | The claim holds, but the blind re-derivation surfaces evidence the original finding missed |
| `contradict` | Independent re-derivation reaches a different verdict. The caller rewrites an own-run finding in place and supersedes an on-file one (below) |
| `unprovable` | The verifier could not settle the claim either way, independent of what the original finding concluded |

**What a `contradict` writes turns on whether the finding is already on file.** An **own-run
finding** — produced by the run verifying it and not yet written — is cited by nothing outside that
run, so the caller rewrites it in place: same id, the re-derived verdict and evidence, and a
one-line note of the verdict it replaced. An **on-file finding** — written before the verifying run
began, as every inherited finding is (below), from an earlier run of this workflow or from another
team's report alike — may already be cited by a decision, and rewriting it in place would leave that
decision standing on a verdict it was never taken on, with nothing reading `SUPERSEDED` to tell any
reader so. The caller supersedes it instead: the block takes `verdict: SUPERSEDED` with its on-file
verdict as `prior_verdict` (§2), every other field of it as it stood, and a successor with the next
id in its prefix carries the same `claim`, `commit`, `altitude`, `horizon` and `prerequisite`
(§5: a horizon is never moved in place) — and, on a `[DG#n]`, its `class` and any `cites` — the
re-derived `verdict` and `evidence`, a `control` wherever that re-derived finding owes one (§2.2),
taken from the verifier's own and never merely because one was returned, `consumed_by: none`,
`outcome: contradict`, and a note naming the id it supersedes. **On a `[DG#n]`, either write keeps
every frame citation the replaced evidence carried beside the re-derived evidence** — each its frame
set holds (§2, *A cited place that is not there is never written*): a class-4
finding is re-derived against the repository and may come back citing code alone, and a design
finding that cites no frame can no longer be placed in its frame set. Citations into the old id
still resolve, to a finding reading `SUPERSEDED`, exactly as after a re-grounding run.
**Neither write carries a re-derived evidence entry the comparison found false**, nor does an `extend`'s: the comparison lists each entry whose lines do not show what its note says, and the caller leaves every listed entry out of what it writes and says so in the notes. Where it would leave none, nothing true stands behind the re-derived verdict, which the comparison's flag on a blind result (below) covers, and **no `contradict` is ever written with no evidence**: where a second blind re-derivation settles the finding and the write it would make carries no entry, the outcome is `unprovable`, and a `contradict` that no second re-derivation reaches is re-derived once, then written only where an entry survives. **Nor is one written with no place it cites there**: where §2's check (*A cited place that is not there is never written*) leaves a `contradict`'s block, or an `extend`'s, with no entry that cites a place, whatever statements of what was searched it holds, nothing of the re-derivation is written and the outcome is `unprovable` — the finding keeps the verdict, evidence and control it held before, and an on-file one is superseded by nothing. **A `contradict` the control route (below) forced is the exception**, since the verdict it held rests on an absence its control did not show a search could find, which written again would be a fabrication with a citation (§2.2): an own-run finding is written `NOT-PROVABLE`, the verdict for a claim the source cannot settle, keeping its control as it held it, failed or none, with one evidence entry with no `path` naming each missing place, and `outcome: unprovable`; and an on-file one is superseded by nothing and keeps every field it holds, its earlier `outcome` included, the finding reported as not verified by this run.
**A `contradict` whose finding owes a control and whose return carries none is incomplete, and
it writes nothing.** The verifier's own control is the only one the re-derived finding can carry,
so neither write above can be made honestly: on an own-run finding the caller stops before writing
any finding, and on an on-file finding it supersedes nothing and appends no successor, and the block
keeps every field it holds — its `verdict` and its earlier `outcome` included — with the finding
reported as not verified by this run. Recording `outcome: contradict` on either would put a
contradiction beside the verdict it contradicts, which §2.1 forbids.
`product-workflows:prd-ground`'s *Verify* phase holds the full procedure, its edge cases included.

**A disputed `contradict` gets a second blind re-derivation.** The comparison never revises a blind
result: it has seen the original, so anything it re-derived would not be independent. It does flag
a blind result whose own evidence does not establish its own verdict — a listed false entry that verdict cannot stand without, and a result every entry of whose evidence it lists, among them — and never one merely because
the original's verdict differs. Where a `contradict` rests on a flagged blind verdict, and not on
the control route below, the caller re-derives that finding blind once more, and only once: a flag on that second result takes no third. **A `contradict` the
control route forces takes no second re-derivation, even where the blind verdict also differs and the comparison flags it**: that route
takes precedence, and it is deterministic, since the same control against the same pinned source
gives the same result on every run; such a `contradict` stands, save where it would write no evidence (above), and is reported as still disputed by the comparison. Where the two blind verdicts agree, the `contradict` stands, unless no entry of the second's evidence survives its comparison;
there, and where the two disagree, the outcome is `unprovable`, the finding keeps its verdict and evidence, and
its notes record why rather than either comparison's argument.
`product-workflows:prd-ground`'s *Verify* phase holds the procedure.

**`agree` and `extend` both assert the verdict holds, so a differing re-derived verdict falsifies the
outcome rather than qualifying it.** The verifier returns its own re-derived verdict alongside every
outcome, `agree` included. Where that verdict differs from the finding's while the outcome reads
`agree` or `extend`, the two halves of the return contradict each other — this table defines `agree`
as reaching *the same verdict* and `extend` as the claim *holding* — and the caller **normalises the
outcome to `contradict`** and acts on that branch, which is the one that believes the re-derivation.
The normalisation is recorded, never silent. **`unprovable` is never normalised on this ground**:
its re-derived verdict is `NOT-PROVABLE` and therefore differs from the finding's by definition,
while the outcome means only that the verifier's own search settled nothing — which is not the same
as the finding being wrong, and normalising it would rewrite every inconclusive finding into a
contradiction nobody reached. The control route below is the one exception, and it is not this rule
bending: there the verifier has established that the **original** search was incapable, which is a
fact about that search rather than about the verifier's own, and an inconclusive re-derivation does
not rescue an absence that rested on nothing.

**The control is a second, independent route to `contradict`, and it opens only after owed-ness is
settled.** The verifier decides first whether this finding owes a control at all — §2.2's closed-set
rule, applied by the verifier itself and never inferred from the field being absent — then, where it
does, **runs** it rather than reading it, returning `control_outcome` alongside the four outcomes
above:

| `control_outcome` | Meaning | Effect |
|---|---|---|
| `not-owed` | The finding owes no control: it asserts no absence, it is a baseline finding (§4.1), or it is a `[DG#n]` of class 1, 3 or 4 | None. An ordinary clean result |
| `fired` | It owes one, carries one, and the control reproduced | None |
| `failed` | It owes one, carries one, and the control did not reproduce | `contradict` — **unless** the verdict is `NOT-PROVABLE` |
| `missing` | It owes one and carries none | `contradict` |

**`failed` on a `NOT-PROVABLE` finding is agreement, not contradiction**, and the exception is
load-bearing rather than lenient: §2.2 *instructs* a writer whose control failed to record
`NOT-PROVABLE` with that failed control attached. The control is deterministic against a pinned
source, so the verifier re-running it necessarily gets `failed` too — it is reproducing the finding's
own result. Without this row the rule would overturn, on every run and forever, every finding that
followed §2.2 correctly.

Everywhere else a `failed` or `missing` control forces `contradict` **including where the verifier's
own search or reading also found nothing**: two searches or readings sharing one blind spot is
exactly the state the control exists to expose, and an `agree` between them would launder it into
evidence.

`control_outcome` is a return field, never a record field, on the same terms as `own_verdict`
(§2.1) — the caller acts on it and writes `verdict` and `outcome`, never a third column of its own.

A finding without a verifier outcome is not evidence and cannot be recorded as `consumed_by`
anything. **Findings inherited from another team's report, or from an earlier run of this
workflow, are unverified by definition** — a verifier outcome attached to a different commit, a
different repository state, or a different finding's evidence does not carry forward; each finding
is re-derived against the commit it is currently pinned to.
