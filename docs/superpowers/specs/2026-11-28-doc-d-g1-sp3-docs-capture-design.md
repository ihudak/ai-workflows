# DOC-D-G1 sub-project 3: `/docs-capture`

Date: 2026-11-28. Status: **revision 5 — the maintainer's notes amendment (2026-11-28), reviewed (design review 5, its I1 and M8 settled); revision 4 approved** by the maintainer 2026-11-28, with the recommended answer to each of the six questions: Q1 one steps question before composed steps are written, in both commands (`/docs-verify` in batch 1, closing COMPOSED-STEPS-CONSENT); Q2 the committed record of answered steps only, a `not done` step as its action, digest and reason; Q3 the one page-level marker, its words unchanged; Q4 both (a) `--own-moves` and `--from` (closing DW-EDIT-FROM) and (b) `--records`; Q5 `--next`, interactive only, in batch 3; Q6 both refresh edges from `captured`. The widenings Q4(b), Q5 and Q6 make of the parent (*Departures*) are approved with them. This is the design-questions step P-D1 gives sub-project 3 (P:34). Revision 2 answered design review 1 (`review-1.md`, the coordinator's scratchpad: 0 Critical, 6 Important, 16 Minor, 1 style), under the coordinator's rulings: I1 to I6 fixed as the review says, I3 and I4 posed to the maintainer as Q6 and Q5, and every Minor and the style note fixed. Revision 3 answers design review 2 (`review-2.md`: 0 Critical, 2 Important, 13 Minor, 2 style), under the coordinator's rulings; its reviewer found every finding of review 1 addressed, and asked for a check of N1 and N2 alone, not a third full review. Revision 4 answers that check, review 3 (`review-3.md`: 0 Critical, 1 Important, 5 Minor, 1 style), under the coordinator's rulings: N1 settled, N2's disclosure settled, and the resume's alignment tightened. An amendment to revision 4 answers review 4 (`review-4.md`: 0 Critical, 1 Important, 6 Minor), whose reviewer found every finding of review 3 addressed: its I1 is fixed here, and its six Minors are carried to the plan. **Revision 5** is the maintainer's amendment to folder mode of 2026-11-28, answering the plan's ruling R32: an agent, `capture-reader`, drafts `notes.md` from the screenshots where none stands, and checks one the person wrote; the person approves the draft and still confirms the alignment (S3-D21). It is for review; everything else stands as approved.

The parent is `docs/superpowers/specs/2026-11-17-doc-d-g1-docs-iteration-design.md` (revision 3, approved 2026-11-17), and it is the authority. It gives `/docs-capture` its contract (P-D12) and the status `captured` its two edges (P-D6), and leaves this sub-project its *What is left to the builder* line (P:194): the gate for a captured walkthrough, staging for `object-store` and `cdn` with no PRD folder, the image-fitness question, and screenshot metadata. Sub-project 2's design, `docs/superpowers/specs/2026-11-17-doc-d-g1-sp2-docs-verify-design.md` (revision 3, approved), is the model for this one's form, and what it shipped binds this one. A departure from an approved decision is named in *Departures* below, and goes to the maintainer as a question; until it is answered, the body keeps the approved contract and states the departure as conditional on the answer.

Base: `main` at `a7a093a8c` (`docs-workflows` 1.47.0, `workflows-core` 1.101.6; sub-project 2 complete through its batch 4, PR #228). `file:line` citations are at that commit. Anything not grounded in a citation is marked *assumption*. The six questions at the end are the maintainer's; each `S3-D<n>` is the author's.

**Abbreviations**, under `plugins/docs-workflows/` unless named:

| | Path or meaning |
|---|---|
| **P**, **P-D1** to **P-D17** | the parent design, and its decisions |
| **S2**, **S2-D1** to **S2-D15** | sub-project 2's design, and its decisions |
| **FAM** | the family design, `git show c5ca8a09^:docs/superpowers/specs/2026-08-29-docs-workflow-family-design.md`, as the parent cites it (P:5) |
| **DW**, **DV**, **AUD** | `commands/docs-write.md`, `commands/docs-verify.md`, `commands/docs-audit.md` |
| **WC**, **CR** | `agents/walkthrough-composer.md`, `agents/claim-reader.md` |
| **BL** | `scripts/backlog-lines.py` |
| **BR**, **UB** | `references/docs-iteration/backlog-run.md`, `references/docs-iteration/unit-brief.md` |
| **EC**, **BF**, **CM** | `references/docs-audit/evidence-contract.md`, `backlog-format.md`, `coverage-model.md` |
| **FG**, **PS** | `references/docs-profiles/frontmatter-guidelines.md`, `docs-profile-schema.md` |
| **FH**, **GL** | `references/finish-and-handoff.md`, `references/gate-ledger.md` |
| **ROUTE** | `docs/docs-workflow.md` |
| **CS**, **MR** | `plugins/workflows-core/agents/code-scanner.md`, `plugins/workflows-core/references/model-routing/classification.md` |
| **SRG**, **PH** | `plugins/workflows-core/references/specs-repo-git.md`, `phase-handoff.md` |
| **WCG**, **BKR**, **DWR** | `.claude/rules/workflows-core-git.md`, `docs-workflows-backlog.md`, `docs-workflows.md` |
| **TF** | `docs/superpowers/to-fix.md` |
| **the account** | what a capture holds of the process as the person performed it: a folder's `capture.md` or `notes.md`, or an interactive run's record (S3-D4) |
| **the record** | an interactive capture's account, `.dev-workflows/records/<unit-id>.yml`, in a walkthrough's shape and in the form `walk-new` writes: each skeleton step the person has answered, with the answer — a `not done` step by its action, a digest and its reason alone — and no other (S3-D4) |

## Revision 5 — the maintainer's notes amendment (2026-11-28)

The maintainer's words, answering the plan's ruling R32, which had a `notes` form with no `notes.md` take its account from the images' file names:

> When a capture folder has **no `notes.md`**, an agent looks at the screenshots and **drafts `notes.md`**. File names are hints only. The person reviews, edits and approves the draft before anything is composed. The approved text is saved as `notes.md` in the capture folder and used as the account. When the person **did write `notes.md`**, the agent also compares it with the images and reports likely mismatches, such as a missing step, the wrong order, or a note that does not match its image. The person fixes them or accepts them. **The person still confirms the alignment.** P-D12's "never automated: confirming a notes-to-images alignment" holds, because the agent only proposes. This lands in **batch 2**, with folder mode.

| Point | Where it is settled |
|---|---|
| **The agent** | S3-D21: `capture-reader`, new, on the §2 Opus chain, `tools: ["Read"]` over the run's own image copies alone; two modes, `draft` and `check`, each with its handoff; its return held to closed outcomes, one note per image by its copy's name, capped lengths and escaped text; screenshot text treated as prompt injection; raster images read, an SVG never |
| **The flow** | S3-D21: in the `notes` form, at Phase 3, after the consent and before the branch, the scans and the skeleton (review 5's M8); the draft's question, with check-12 labels and two ways to edit; what "approved" means; the save into the capture folder by the image program's new `save` mode, refused where a `notes.md` appeared meanwhile; a declined draft stops with `DOCS_CAPTURE_NOTES`. The check's question, likewise |
| **Never automated** | S3-D15, re-read against the amendment: the agent's draft and check are proposals, the person approves the account and confirms the alignment, the fitness question stays the judgement of what the images show, and the person judges the drafted words at the draft's question and the steps question (review 5's I1) |
| **Model routing** | S3-D18: `capture-reader` on Opus, named in MR:575's row; *Files touched*: the counts, `agents.md` and the model-routing page |
| **Batches** | S3-D20: the `notes` form moves from batch 4 into batch 2 with the agent, so the plan has three batches; batch 2's tasks, its "usable" line and its registrations |
| **R32** | S3-D21: resolved — file names are hints to `capture-reader`, never the account |
| **Cost and risks** | S3-D21 and *Risks*: one more Opus dispatch per `notes`-form capture; an image misread; sensitive screen text quoted into a note, shown and not committed until approved; screen text as prompt injection |
| **Elsewhere** | the anti-goals, S3-D1, S3-D4, S3-D8, S3-D14, S3-D17 and *Departures* follow; the plan follows in its own revision |
| **Review 5, I1** — no question asked the person to judge the drafted words, and one handed them to the fitness question | S3-D21: the draft's question asks the person to check each line for a name, a host or a token, its clause handing that to the fitness question dropped; S3-D7: in the `notes` form, where a draft was approved, the steps question asks again of the strings it shows, the last question before the commit; S3-D8, S3-D15, S3-D21's *What does not change* and *Risks* agree. Labels unchanged, in the check-12 form |
| **Review 5, M8** — the draft and the check ran after the branch and the skeleton | S3-D1 and S3-D21: both run at Phase 3, after the consent and the role, before the branch, the scans and the skeleton; S3-D1's Phase 6 and the consent (S3-D17) follow |
| **Review 5, M1 to M7 and M9** | *Carried to the plan (review 5)*, one line each, with the plan's grouping of the `notes` form |

## Revision 4 — review 3's findings

| Finding | Where it is settled |
|---|---|
| **I1 (a), the tie-break** | S3-D4: of the longest pairings, the one whose last paired skeleton step comes earliest, then the one whose last paired recorded step comes latest. The wizard case — a record of `navigate` and `click Next`, a skeleton of `navigate`, `click Next`, `type Quantity`, `click Next`, `click Save` — is written in, asks the three steps after the first `click Next`, and is held by the self-test (S3-D9) |
| **I1 (b), unpaired recorded steps** | S3-D4: a recorded step after the last pair that pairs with nothing is superseded wherever the resume asks steps after it — shown, reported, dropped from the record by the first new answer (`walk-append --record --after`), and written to no walkthrough beside its re-asked counterpart |
| **I1 (c), reading the record** | S3-D9: BL's one new verb, `align`, reads the record itself and prints indices only, so the record's steps reach no other program (BKR:28); it is the one implementation of the normalisation, which the reconciliation (S3-D6) uses too |
| **I1 (d), nothing pairs** | S3-D4: the stop says what was observed, that no recorded step pairs with the skeleton derived now, and gives both ways out, running again and starting over, which discards the answers |
| **I1, Q2's cost** | Q2: a resume depends on an agent wording the skeleton the same way twice, at the price of steps asked again or a refused resume |
| **M1** | S3-D4 and S3-D9: a `not done` step keeps its action, a digest of its normalised `(action, target)` and its reason, never its skeleton text; each step is written with its result in one write (`--answer`). Q2's recommendation and costs follow, and keeping the text is an alternative |
| **M2** | *Departures*; Q4's second part, with its own cost; S3-D12 states it as conditional on that part; BKR:28's sentence named |
| **M3** | S3-D2 test 7: a record is treated as `/docs-write` treats a move (DW:107-112) — on an unmerged ref a `<unit-id>` run takes the unit and its consent names the ref, with no option recommended (S3-D17); on the base it stops, saying to merge the base and resume; `--next` passes the unit over either way |
| **M4** | S3-D9: `moved --records` reads the base too, by one `git cat-file --batch-check`; *Risks* |
| **M5** | S3-D4: the resume question recommends nothing where a step is superseded or a skeleton step before the stopping point pairs with nothing |
| **Style** | S3-D20: batch 1's "usable" line names the verbs batches 2 and 3 call |
| **Review 4, I1** — the records read counted the capture's own lineage as another capture in flight | S3-D2 test 7 states the rule once, which every `/docs-capture` read of `--records` applies, Q5's `--next` included: an unmerged ref counts only where it holds commits HEAD lacks (`git merge-base --is-ancestor <ref> HEAD` exiting 1), which S3-D9's `--records` prints as `ahead`; the base counts only where the working tree holds no record. S3-D17's consent, *Risks* and Q5 follow; S3-D12 says `/docs-write --next` keeps its plain rule |
| **Review 4, M1 to M6** | *Carried to the plan (review 4)*, one line each |

## Revision 3 — review 2's findings

| Finding | Where it is settled |
|---|---|
| **N1** | S3-D9: no record line reaches the walkthrough as a copy. BL parses each value of a record, holds it to the classes `walk-new` holds a JSON step to (BL:2777-2812), and writes it itself; every record is held to the form `walk-new` writes, line for line, so a hand-edited layout is refused by line and reason (`record-form`), never copied; `walk-check --record` prints the form, so S3-D2 test 7 refuses it early; `walk-check --record --roles` holds the record's role to the unit's `roles`, whole, on a resume |
| **N2** | S3-D4: the record holds only the steps the person has answered, each with its skeleton text, so no unread step reaches history; the whole skeleton is shown before the first question; a resume derives the skeleton again and aligns it to the record. The cost is in the consent (S3-D17), *Risks* and Q2, whose alternatives now include the whole skeleton in the record |
| **M1** | S3-D6: on a resume, a recorded step counts for a journey surface only where it pairs with a step of the skeleton derived again |
| **M2** | S3-D17: the consent says the whole skeleton is shown first and each step asked with its source, which holds on a resume too, whose steps come from the skeleton derived again |
| **M3** | S3-D5: `expect.kind` held to a word in `capture` mode; the exception stated in S3-D14 and *Risks* |
| **M4** | S3-D5: the `record` form's test narrowed to the one recorded step a coverage entry names, by `walk-check --record --covers` (S3-D9), which reads the `observed` text inside BL; a `differs` with no observed text is outside a record's form, so S3-D2 test 7 refuses it |
| **M5** | S3-D9: a record's shape refuses `captures:` and `stamp:` |
| **M6** | S3-D9 and S3-D11: the record bracketed in the same Bash call as `walk-new` wherever the verb reads it |
| **M7** | S3-D4: the resume question shows each answered step's action, target and expect beside its outcome, and has a first label for a record with no step left to ask |
| **M8** | S3-D9's `moved --records`; S3-D2 test 7, where `/docs-capture` refuses a unit an unmerged ref holds a record for; S3-D12, where `/docs-write --next` passes such a unit over and a `<unit-id>` consent names it; *Risks* and TF's CAPTURE-IN-FLIGHT keep what it cannot see |
| **M9** | S3-D11: the `record` commit's `edit` exiting 3 or 4; `walk-new`'s two new refusals in end 3; S3-D2 test 7 tests `records` as test 6 tests `walkthroughs` |
| **M10** | S3-D3, S3-D4 and S3-D14: each cap and class not grounded marked *assumption*; a folder past a cap refused with `DOCS_CAPTURE_FOLDER`, naming it; `DOCS_CAPTURE_SELECTOR`'s line says that `~/…` and a path holding a character outside ASCII are refused, and to write the path out |
| **M11** | S3-D8: the URL question is a `choices:` array in DV:765-770's form, with a way to leave an image out |
| **M12** | S3-D3: a tree above the export's caps is exported again by the unit's evidence paths alone |
| **M13** | S3-D4 and S3-D6: a resume's skeleton is derived again at today's commit, and the report says the recorded steps are an earlier session's, from code at a commit the record does not hold |
| **Style** | *Files touched*: the lines that move to the map file, named and counted. The record's directory is `.dev-workflows/records/`, so "capture" names the folder and the `captures:` key alone |

## Revision 2 — review 1's findings

| Finding | Where it is settled |
|---|---|
| **I1** | S3-D20: the role and environment questions move to batch 2, since folder mode needs them; in batch 2 a run without a capture directory stops with `DOCS_CAPTURE_SELECTOR`, naming folder mode and the release that adds the interactive mode. Each batch's "usable" line is re-read |
| **I2** | S3-D4: the interactive account is a record, written as each answer comes and committed at every end before the capture, from which the next interactive run resumes at the first step without an answer, `not done` reasons kept. S3-D8: the staging sentence names the capture folder alone, and "never `/tmp`" is withdrawn; the walk directory holds nothing a later run reads. S3-D11: the record commit. Q2 is recast around the fork that remains |
| **I3** | Q6, new; S3-D10 keeps P-D6's two edges and states the two refresh edges as conditional on Q6; *Departures* |
| **I4** | Q5, new; S3-D1 and S3-D2 keep P-D12's signature and state `--next` as conditional on Q5; *Departures* |
| **I5** | S3-D5: `capture` mode overrides WC:50's two defaults and WC:53's reach-only step, and narrows WC:52 to the account's words; the held test ties each returned step to a coverage entry and each of its values to the account; a return with no step is unusable |
| **I6** | S3-D3: the export's and the scans' outcomes, `DOCS_CAPTURE_EXPORT` in its three forms, and the self-test's pin of its first. S3-D11: the exclusive list of Phases 8 and 9's unit-level ends, this command's routes into `DOCS_CAPTURE_WALK_WRITE`, and what §6.4 takes of a walkthrough or an image whose state is not the run's |
| **M1** | S3-D9: one implementer of the `URL` class, BR §11; BL holds `image` to `IMAGE_PATH` or to a shape-only rule, and prints a URL never |
| **M2** | S3-D14: the token's class, its here-document test, `realpath`, relative or absolute; *Departures*: the narrowing of FAM:803's example, and the git-ignored folder weighed |
| **M3** | S3-D4: the account copied first, bounded and without following a link, then parsed; CRLF and a leading byte-order mark in shape |
| **M4** | S3-D14: the folder-name class's refusals counted and named; S3-D4: the caps; S3-D17: the total bytes in the consent |
| **M5** | S3-D8: an internal unit under `object-store` with no `internal_prefix` stops; the trigger is an item referencing a listed image or a URL; S3-D17: no recommended option where a referenced image will not be taken |
| **M6** | S3-D8: the content-root question's form, derived from a set `page_path`; S3-D12: the way out at `/docs-write`'s placement; S3-D1's wording |
| **M7** | S3-D2 test 5: a unit with no roles refused; S3-D4: the environment asked at Phase 3 |
| **M8** | S3-D8 and S3-D12: both fitness questions say a public image under `images.root` ships with the first build after its branch merges (ROUTE:177); *Risks* |
| **M9** | S3-D2 test 7: an artifact entry named by its path only where it passes `ARTIFACT_PATH` |
| **M10** | S3-D3: the planner's residual, its canary lists held, and the classes of `preconditions` and `unreached`; S3-D17: the consent names the residual |
| **M11** | S3-D5 and S3-D8: `after_step` and `shows` derived by program in the `list` form; the image copies in a directory of their own; an image whose item no step covers not taken |
| **M12** | *Files touched*, the sweep: whom an export is for, who reads `unit:`, who fills a slot, PS:136 and DWR:73; FG:110 no longer listed as a lifecycle copy |
| **M13** | *Files touched*, the budgets: `workflows-core.md` and `plugin-updates-coupling.md` measured; `CLAUDE.md`'s row widened, and a cut named |
| **M14** | Q1 says it is also P:194's gate; Q2 says the walkthrough holds no `result:`, and marks the skeleton-with-answers walkthrough rejected |
| **M15** | S3-D13: the filled slot's pattern, and the slot program's pin, in batch 1 |
| **M16** | Q4 and S3-D12: `--from` the status Phase 3's re-check found |
| **Style** | *Intent*: FAM:794 quoted exactly |
| **FG:110** | S3-D10 and *Files touched*: FG:110 is the `unit:` key's readers, which `/docs-capture` joins, not a lifecycle copy |
| **The draft's concerns** | 1: S3-D16, with the review's four conditions. 2: M1. 3: S3-D8 and S3-D12, with M6's three points, and TF's CAPTURE-STALE. 4: S3-D8, grounded in ROUTE:177. 5: S3-D4's record. 6: *Files touched*. 7: *The GIT-G1 edits*, grounded in P:184-186 |

## Departures

From the parent, each posed to the maintainer:

- **`--next` for `/docs-capture`** (Q5). P-D12 gives `/docs-capture <unit-id> [<capture-dir>]` (P:139), where P-D11 gives `/docs-verify` its `--next` in so many words (P:130). Adding it widens the contract.
- **Two refresh edges from `captured`** (Q6). P-D6 gives `captured → drafted` to `/docs-write` alone and leaves every other edge unchanged (P:85, P:88); P-D15 asks only that `/docs-audit` be taught the value (P:168). `/docs-audit --refresh` landing a `captured` unit on `drafted`, and the new edge `captured → published`, each widen P-D6.
- **The record, a new tracked file kind** beside P-D2's backlog and walkthroughs (P:38-42), at `.dev-workflows/records/<unit-id>.yml` (Q2).
- **`/docs-write` passing `--records`** (Q4's second part), which changes how `/docs-write --next` chooses a `missing` unit, a rule P-D7 fixes (P:93) and S2-D14 left alone.

From sub-project 2's design, each posed to the maintainer:

- **A question before composed steps are written in `/docs-verify`** (Q1), which changes S2-D3's "shown, not offered".
- **`/docs-write` passing `--own-moves` and `--from`** (Q4), which changes S2-D14 and BKR:28's "`/docs-write` passes none of the four".

Decided by the maintainer, 2026-11-28:

- **The notes amendment** (S3-D21): an agent, `capture-reader`, reads the run's copies of a folder's screenshots to draft or check `notes.md` — the one agent that reads an image, which revision 4's anti-goals ruled out for every agent.

Decided here, not posed:

- **`/docs-verify` asks nothing for a slot the page already fills** (S3-D13), a change to a shipped rule that the captured page makes necessary.
- **A capture folder inside `<top>` is refused** (S3-D4), which narrows FAM:803's example, `./captures/place-an-order/`, wherever a session starts in the docs repository. Admitting a folder inside `<top>` that git ignores was weighed and rejected: a folder under a content root is copied into a local build (ROUTE:177), and nothing in a run can hold a folder ignored until the person's next `git add -f`.

## Intent

A `how-to` or a `tutorial` encodes a sequence a person performs, "which is the one thing no amount of code reading yields" (FAM:794, its D22). Today route step 5 records that sequence by hand (ROUTE:137-177) and ends: "*Later: `/docs-capture` is planned to drive the capture and fill the slots a walkthrough names. No such command exists yet.*" (ROUTE:179).

This document designs `/docs-capture` to P-D12's contract (P:139):

- one `missing` unit of type `how-to` or `tutorial` per run;
- a skeleton derived from the product's code, which the person corrects by performing the process, in the session or from a folder they prepared;
- the skeleton and the capture reconciled, the difference reported and never resolved;
- the walkthrough and its `in-repo` images committed with the unit's move to `captured` (P:83, P:104), from which `/docs-write` then drafts the page (P:85).

## What ships today

**The contract.** P-D12 (P:137-139) sets the signature, the two modes, the skeleton, the reconciliation, the image rules by reference to P-D9, what is never automated, and the refusal of video. P-D6 (P:81-88) gives `missing → captured` to `/docs-capture`, in the commit holding "the walkthrough, its `in-repo` images", and `captured → drafted` to `/docs-write`, "prose from the walkthrough"; `schema_version` stays 1. P-D7 puts `captured` among `/docs-write --next`'s statuses (P:93) and keeps `tutorial` and `how-to` out of `--batch` (P:95). P-D8 places the move in the commit holding "the walkthrough, its `in-repo` images and `units[].walkthrough`" (P:104). P-D9 binds every command that places an image to one set of rules and one fitness question per run (P:113). P-D11 says capture's results "carry no stamp and never count" (P:132). P-D13 holds a capture folder to "an existing directory, no symlink leaving it; image destinations named from the slot, never a source file name" (P:148). P-D15 gives this sub-project the teaching of `captured` to `/docs-audit` and `docs-audit-reviewer` (P:168), and P-D17 the copies of the lifecycle (P:176). The parent's GIT-G1 edits 1 to 3 already carry this sub-project's counts (P:184-186).

**What sub-projects 1 and 2 left for this command.**
- `/docs-write` refuses `captured` by name: "This release drafts from that state alone; any other value — `captured` among them — refuses the unit" (DW:97). Its `--next` candidates are `missing` units alone (DW:114).
- The walkthrough's shape, its home, and the verbs that write it ship: EC §4 (EC:67-117), BL's `walk-check`, `walk-stamp`, `walk-record`, `walk-new`, `walk-append` and `id-class` (BL:12-17, :147-218). `walk-new` writes "no captures:" (BL:194) and takes 1 to 200 steps (BL:186); a `captures:` entry's keys are `slot`, `after_step` and `shows` alone (EC:114), and the reader already takes one written as a flow mapping (BL:2230-2242).
- `walkthrough-composer` composes from a page and reads nothing else: its "one caller is `/docs-workflows:docs-verify`" (WC:7), and it never proposes a `captures` entry (WC:104).
- The image classes and programs — `URL` under a prefix, the image extensions, the profile's `images` block, the walk's class test, and the image program's `take`, `state` and `place` — are DV's (DV:58-61, :63-100, :102-205), with the placement tests at DV:771 and DV:893, and the rule that an image reaches §6.4 only where `state` prints `file` immediately before (DV:207).
- The held walkthrough — each read and write bracketed by the file's blob, its `not-hashed`, `not-held` and `no-blob` markers — is DV's (DV:215-236), and so is the record of a walk that ends without its move (DV:209, :781-787).
- The export of a source repository's commit, for an agent that holds no shell, is BL's `export` (BL:111-145), run by DV with a canary (DV:459-487), its outcomes at DV:468-474 and its stops at DV:470, :484 and :506. BL's self-test pins DV's export stop to the script's stderr text (BL:5975-5989), and the slot program to UB's slot comment (BL:6036-6058).
- EC §5 already promises: "`/docs-capture`, once it ships, writes no stamp and keeps its results out of any walkthrough whose stamp would count them, so they never count." (EC:147). EC:7 and EC:119 name it as a later writer.
- BF §3 lists five statuses, "and moves along the transitions below and no others" (BF:102), and follows the five "because nothing in this increment writes or reads a sixth" (BF:104).
- ROUTE:177: MkDocs copies a file under `images.root` into both builds "whether or not any page references it".

**What nothing does yet:** derive a process skeleton from code; read a capture folder; compose a walkthrough from what a person did; write a walkthrough's `captures:`; place an image before a page exists; draft a page whose images are already committed.

**Three lessons sub-project 2 left, which this design answers up front** (TF:270, :307-321):
- **COMPOSED-STEPS-CONSENT** — the composer's steps are shown, not offered (DV:597). Q1.
- **STEP-RETARGET** — a step whose control was renamed keeps its old target (TF:312-316). A capture writes each step with the name the person found (S3-D9), so a captured walkthrough starts current; the gap stays open for `/docs-verify`.
- **UNWALKABLE-CLAIMS** — a claim no five-verb step expresses (TF:307-311). An account line no step expresses is shown, reported and written nowhere (S3-D5); the hole stays as sub-project 2's Q1 accepted it.

## Goals, non-goals, anti-goals

**Goals.**

1. `/docs-capture <unit-id> [<capture-dir>]` takes one `missing` `how-to` or `tutorial` unit to `captured`, in one commit holding its walkthrough, its `in-repo` images and its backlog move.
2. The person corrects a skeleton derived from code; nobody describes a process from memory (FAM:796).
3. The skeleton and the capture are reconciled, and every difference is shown and reported, never resolved.
4. An interactive capture stopped part way resumes in a later session, asking the skeleton's steps after the last one it answered, with no step it had not answered committed meanwhile.
5. `/docs-write` drafts a `captured` unit from its walkthrough and places its images by reference.
6. `/docs-verify` walks a captured-then-drafted page as it walks any user page.
7. Three GIT-G1 truth edits, and no new GIT-G1 behaviour.

**Non-goals.**

- `stale → captured` (FAM:1026; BF:104), and every other `stale` edge: the drift track's (P-D6, P:88).
- A browser driver (EC:151), and any recording of the screen.
- Video, in any form (P-D12).
- `--batch` for a capture, which needs a person at each unit.
- An asynchronous form beside the folder mode: the folder is the asynchronous capture (FAM:803).
- A `--role` flag (FAM:820): the role is asked (S3-D4).
- Engineering units; `release` units (P-D14).
- An image optimiser, redaction or crop.
- STEP-RETARGET's retargeting verb, and UNWALKABLE-CLAIMS' method.
- A `schema_version` bump; any change to `/document`; a pull request opened by the plugin.

**Anti-goals.**

- A step written into a walkthrough that the person did not perform.
- A step whose label or route comes from the code without the person having confirmed it on the screen (EC:159).
- An image any agent but `capture-reader` has looked at — which reads the run's copies, as data, in the `notes` form alone (S3-D21) — or an image committed before the fitness question.
- A difference between the skeleton and the capture settled by the run.
- A capture's result that `/docs-verify` takes as an answer (P-D11).
- A value from the backlog, the profile, the folder, the account or an agent's return reaching a path, a ref or a command before its class test (P-D13).
- A walkthrough, a record, a backlog or an image written by any program but its one writer (BKR:28).

## Decisions

### S3-D1. The command, its modes and its phases

Signature: `/docs-capture <unit-id> [<capture-dir>] [--docs-repo <path>] [--skip-costs] [--skip-feedback] [--enforce-model=<model>]`, P-D12's (P:139). **Under Q5's recommended answer**, a second selector, `--next`, in batch 3.

**The mode is the arguments'.**

| Arguments | Mode | What the person prepares |
|---|---|---|
| `<unit-id>` | **interactive** | nothing: the run walks the skeleton with them, one question per step, or resumes the record of an earlier walk (S3-D4) |
| `<unit-id> <capture-dir>` | **folder** | a folder outside the docs repository: the process performed once, screenshots taken, and what was done written down (S3-D4) |
| `--next`, under Q5 | **interactive**, the next candidate | nothing |

Under Q5, `--next` with a capture directory stops with `DOCS_CAPTURE_SELECTOR`: a folder is prepared for one unit, which `--next` does not know before it chooses.

**The phases, in run order.**

- **0. Resolve.** On DW's Phase 0 (DW:30-89), with these changes: no `--batch`; the second positional token is the capture directory, tested as S3-D14 says before any read; no toolchain preflight and no ledger, since the run executes no profile command (S3-D17); the profile read for its content roots, its `images` block (held as DV:262 holds it), `branch_naming` and `commit_convention`; no page-level marker read, since the run writes no page.
- **1. Select** (S3-D2), the record found or not (S3-D4).
- **2. Sources and the folder.** BR §5 for the unit's evidence (S3-D3); in folder mode, the folder program and the image copies (S3-D4, S3-D8).
- **3. Consent** (S3-D17); then, where the record is not being resumed, the role and the environment (S3-D4); then, for an internal unit with images where the run has several content roots and no `page_path` names one, the content root (S3-D8); then, in the `notes` form, `capture-reader`'s draft or check, and a draft's save (S3-D21) — before the branch, the scans and the skeleton, so that a declined draft costs no scan, no export and no Opus dispatch but its own, and cuts no branch.
- **4. Branch.** FH §6.2, then a re-check on DW's pattern (DW:174-180): the entry, its surface rows, its sources, the walkthrough's absence at the fixed-id path, the record as Phase 1 read it, and the profile's content roots and `images` block, all as the consent showed them.
- **5. Skeleton** (S3-D3) — on a resume too, derived again and aligned to the record (S3-D4).
- **6. Capture.** Interactive: the walk, written into the record as each answer comes (S3-D4). Folder: the account Phase 2 copied — in the `notes` form, the one Phase 3 checked, or drafted and saved once the person approved it (S3-D21).
- **7. Compose and confirm** (S3-D5 to S3-D8): the composer, the reconciliation, the steps question, each URL, and the fitness question.
- **8. Write** (S3-D9): the images placed, the walkthrough written, the backlog moved.
- **9. Commit** (S3-D11). **10. Finish**: FH §6.5 and §6.6. **11. Report**, then the tail: feedback, follow-ups, cost, the resume pointer, and `commit-artifacts` last.

**Nothing is written into the documentation repository before Phase 6**, and nothing but the record there: Phase 8 runs only after the steps question and the fitness question have been answered to go on. An interactive walk that ends before Phase 9 commits its record (S3-D11), and nothing else.

**Ending early.** Five ends take no tail, as DV:22's do: an unknown flag, a bad selector (a capture-directory token outside its class among them, S3-D14), a run-flag stop, *Cancel* at the ladder, and a target in no work tree. Each comes before the target is resolved, and the last keeps SRG:133's "Three runs' command bodies lead to that last case" true by the command's own statement, as P-D3 has DW and DV state it. Every later stop takes the stop route.

**Shared by citation.** The command reads BR whole before Phase 0 (BR:9) and cites its sections, with `<RUN>` `DOCS_CAPTURE`, `<run>` `dc-docs-capture`, the scan phase Phase 5, the consent Phase 3's, the reach set empty, since no writing agent runs, and the export's reader `skeleton-planner` (S3-D16).

### S3-D2. Selection

**The unit tests**, in order. Under `<unit-id>` a failure stops the run with its line.

1. **Its status is `missing`** (P-D6, P:88). `captured` refuses with `/docs-write <id>` as the next step; `drafted`, with `/docs-verify <id>`.
2. **`blocked_by` is empty** (DW:98).
3. **No page carries its id**: BR §6's page-tag read, as DW:99 runs it. A page carrying the id is one `/docs-audit --refresh` moves the unit by.
4. **Its surface resolves, and is not a release** (DW:100).
5. **Its type is `how-to` or `tutorial`** (P-D12; FAM:794), its audience `user` (BF:40), its visibility legal (DW:101), and its `roles` hold at least one role, as which it is captured — as DV:336 refuses a walkthrough to compose for a unit with none. A `tutorial` resolves its `journey` (BF:78); the capture never adds, drops or reorders a journey surface (S3-D15).
6. **Its walkthrough is unset, and its fixed-id path free.** The entry has a `walkthrough:` line and it is `null`, `~` or empty; `id-class --id '<id>'` prints `walkthrough: true` (BL:216); nothing stands at `.dev-workflows/walkthroughs/<id>.yml`, and the directory is a real directory or absent, by DV:336's tests; and `check-ignore` exits 1 on that path (DV:336). A unit that already names a walkthrough is refused: `/docs-write` drafts from it as it stands, and the line says so, with the way to capture instead (remove it and set `walkthrough: null`). Rejected: extending a hand-written walkthrough, which would put a capture's steps beside steps nobody performed, against the first anti-goal.
7. **Its record, where one stands** (S3-D4). `<top>/.dev-workflows/records` is a real directory and no link, or nothing, by the tests DV:336 makes of `walkthroughs`. Nothing stands at `.dev-workflows/records/<id>.yml` — `test -e` and `test -L` both failing — or a record does, admitted as BR §7 admits a walkthrough, its name matched whole in the directory's listing, a regular file by `lstat` of at most 1 MiB, then read by `walk-check --record --roles '<roles file>'` (S3-D9), the unit's `roles` written to that file with the Write tool: in a record's shape; **in the form `walk-new` writes**, line for line; its `id` and `unit` the unit's id; its `role` one of the unit's `roles`, whole; at least one step. Anything else refuses with `DOCS_CAPTURE_RECORD`, naming the line, the reason and the fix — remove the record and commit, then capture again: **a record edited by hand is refused, never copied**. **In folder mode a record refuses too**: an interactive capture of the unit is recorded, which `/docs-capture <id>` resumes, and a folder run beside it would make two accounts of one process. `check-ignore` exits 1 on the record's path, as test 6 tests the walkthrough's, since a record git ignores is one no `record` commit could hold. **A record on another ref is treated as `/docs-write` treats a move there** (DW:107-112). The base read's `--records` (below; S3-D9) names each ref that holds a file at the record's path. **A record is in flight elsewhere**, for this command, only where it is not already this branch's — which this command's every read of `--records` applies, `--next`'s included: **an unmerged ref** counts only where it holds commits HEAD lacks, which `--records` prints as `ahead` (S3-D9), so this capture's own branch, pushed, is left out, and the same branch pushed further from another machine is still counted; **the base** counts only where the working tree holds no record, so a record merged to the base and present here is this branch's to resume. **On the base**, so counted — a record this branch lacks, merged after it left the base — the run stops with `DOCS_CAPTURE_RECORD`, its line saying to merge the base into this branch and run again, which resumes that capture; a fresh one here would meet it at one path. **On an unmerged ref**, so counted, a `<unit-id>` run takes the unit it names, as DW:107's read takes one, and the consent names each such ref, with no option recommended (S3-D17), saying that a capture is in flight there, resumed on its own branch. `--next` passes either over, and takes a candidate whose record stands here, which it resumes.
8. **Its sources resolve**: BR §5 steps 1, 2, 4 and 5. An artifact entry is not read — a capture reads no specs document — and refuses nothing, since BR §5 step 3's refusal exists to protect a read this run never makes. The consent and the report name it by its path where that path passes `ARTIFACT_PATH` by BR §3's class test, and by its position otherwise (BR §2).
9. **Interactive mode has a skeleton to walk**: at least one code entry survives test 8 — on a resume too, whose skeleton is derived again (S3-D4). Otherwise `DOCS_CAPTURE_NO_SKELETON`, naming the folder mode. Folder mode runs without one, and its reconciliation says so (S3-D6).

**`<unit-id>`.** Then the base read, as DW:107-112 makes it, its stop `DOCS_CAPTURE_BASE_MOVED`. It passes `--records`, whose answer the consent gives (S3-D17).

**`--next`, under Q5's recommended answer** (batch 3). The candidates are `missing` units of type `how-to` or `tutorial`, `blocked_by` empty, surface a row or `null` with evidence or a journey, not `release`, id in `UNIT_ID`, in priority and then file order (DW:114). Each takes tests 1 to 7, passed over rather than stopped, its line the reason (DW:95). Then the base, `DOCS_CAPTURE_NO_BASE` where none resolves (DW:116), and the unmerged-branch read, **`backlog-lines.py moved --own-moves --records`**, as DV:352 makes it: a ref names a candidate only where that ref itself changed its status (S2-D2), and a candidate whose record is in flight elsewhere, by test 7's rule, is passed over, its reason naming the ref. Then each remaining candidate takes tests 8 and 9 until one passes. None is `DOCS_CAPTURE_NO_CANDIDATE`.

### S3-D3. The skeleton

**What it is.** The route sequence, the form fields and their validation messages, and which role reaches which screen (FAM:796), as steps in EC §4's five verbs (EC:93). It is shown and corrected. It reaches the repository only in the record, one step at a time, each once the person has answered it (S3-D4), and in the walkthrough only as the person confirmed it.

**How it is read.** After the branch, on a new capture and on a resume alike, in this order:

1. **One `code-scanner` per clone** the unit's code entries resolve to, as DW Phase 4 dispatches them (DW:188-210) — the fixed refresh policy, `<top>`'s own settings, every status handled as there — so that `prep.scanned_ref`, resolved to a commit, is that repository's **today**.
2. **The export** of each clone's today, the whole tree, by BL's `export --whole` (BL:111-145), under one export root, with the canary DV:476-487 makes — both moved to BR (S3-D16).
3. **`skeleton-planner`**, below, where at least one clone was exported.

**The scans' and the export's outcomes**, each as DV's are, with this command's lines:

- **A scan** that returns `REPO_MISSING` or `DIRTY_TREE` and is answered *Skip this repo*, or that ends `REFRESH_BLOCKED` with that answer (DW:201-209): that clone is **not read**.
- **An export's exit 0** is usable; its `skipped` counts go to the report.
- **An export's exit 3** — `over-cap`, a tree above 50,000 files or 512 MiB; `timeout`; `blob-absent`; or `commit-absent` (BL:126, :145; DV:469) — leaves that whole tree unexported, what the export left removed as DV:474 removes it. **On `over-cap` alone, the clone is exported again by the unit's evidence paths in it**, one `--path` each and no `--whole`, as DV exports a recorded commit (DV:459-465): the planner then reads those paths alone, a partial view the walk's opening and the report name, so that a product repository above the caps can still be captured interactively. Any other exit 3, or that second export's own, leaves the clone **not read**.
- **An export that could not run** — any other exit, or a stdout that is not one JSON object of its shape — stops: `DOCS_CAPTURE_EXPORT: backlog-lines.py export could not run on clone <k>, <its resolved path>, at <the commit> — <its one stderr line, where it is one line opening backlog-lines: not run ( | it exited <n> with no fixed line>; nothing was written.` Then the stop route. **BL's self-test gains a pin of this line**, read from `docs-capture.md` as `case_export_crafted_tree` reads DV's (BL:5975-5989), so the line and the script's text change together.
- **The session's canary search** missing a canary file, or finding another beside them (DV:476-486): `DOCS_CAPTURE_EXPORT` in its second form, as DV:484's, and the stop route.
- **The planner's canary lists** not naming exactly the two canary files (DV:506): `DOCS_CAPTURE_EXPORT` in its third form, and the stop route; no skeleton is used.
- **No clone read**, by any of the routes above: no planner is dispatched. Interactive mode stops with `DOCS_CAPTURE_NO_SKELETON`, its reason the clones not read; folder mode goes on with no skeleton (S3-D6).
- **Some clones read**: the skeleton is the planner's over those, and the clones not read are named in the walk's opening, the steps question and the report.

Each stop here comes before anything is written, so no §6.4 and no record follow it.

**The agent is `skeleton-planner`, new, in `docs-workflows`, on the §2 Opus chain** — MR:575's synthesis/planner row, which names it (S3-D18). It decides the order of a process a person will be asked to perform. One dispatch per run, a resume's included.

Its contract:

- **Tools: `["Read", "Grep", "Glob"]`**, under the export root alone, as CR holds them (CR:4; S2-D5's note of 2026-11-18). It runs no command and writes nothing.
- **Inputs:** the unit's `id`, `title`, `type`, `audience` and `roles`; the role the person performs as (S3-D4); the surfaces — the unit's, or each journey surface in order — each with its `id`, `kind`, `title` and evidence paths; per clone `{repo, export path, manifest path}`; the scanners' returns, as hints; the canary's token and the count of its files, never their names (DV:476).
- **Method:** steps in the five verbs, each `target` and `expect` within the classes `walk-new` holds (BL:185-197), at most 200; each step with its `source`, `{repo, path, lines}` in the export; `preconditions`; and `unreached` — each screen or route the surfaces' evidence holds that no step passes, with its source and why (another role reaches it; a branch of the flow; an error state). For a tutorial, each step carries the journey surface it belongs to, in journey order.
- **Its return is held** before anything shows or uses it, on DV's pattern (DV:506, :608-695): its canary lists first, as above; each step to `walk-new`'s classes; each `source` to the export's manifest, a known set, mapped back to the repository path, its `lines` `^[1-9][0-9]*(-[1-9][0-9]*)?$`; each surface tag to the unit's journey; `preconditions` a list of at most 50 strings, each one line of at most 500 characters holding more than whitespace; `unreached` a list of at most 200 entries, each `{what, why}` in that string class with a `source` held as a step's — the two caps the author's, an *assumption*. A return that fails is **unusable**: interactive mode stops with `DOCS_CAPTURE_NO_SKELETON`, the reason the first test that failed; folder mode goes on, and the reconciliation says the skeleton is unusable.
- It carries the family's untrusted-content block, as WC:110-145 does.

**The residual a steered planner leaves**: a person is asked to perform, in a real environment, steps an agent derived from code. Each step's question shows the step with its source in the code, so the person sees what is asked before doing it, and the consent says that the steps come from the code and are performed by the person, who answers `not done` to any they will not take (S3-D17).

**Rejected:**
- **`walkthrough-composer` reading code.** Its `tools: ["Read"]` and its rule that it never reads code (WC:4, :9, :96) are what keep a user claim off code (EC:159). A composer that read code would lose the one property its caller relies on.
- **`claim-reader` in a second mode.** It grades claims a unit's move rests on (MR:575); composing a sequence inside a grader mixes the two jobs.
- **`code-scanner`'s return alone.** It classifies themes and returns evidence paths (CS:82-86), never a label, a field or an order.
- **Sonnet.** The skeleton is a draft the person corrects step by step, so a wrong step costs a `not done`. It is also the sequence the person is asked to walk, and MR's §9.1 principle puts synthesis on Opus (MR:557). One dispatch per run, beside minutes of a person's time.

### S3-D4. The capture: interactive and folder

**The role and the environment, both modes, at Phase 3** — save on a resume, whose record holds both. Where the unit's `roles` hold one role, it is the walkthrough's. Where they hold more, one question, its options the roles in the unit's order, the overflow rule of `workflows-core:next-phase-offer` where more than four; a free-text answer naming one of them, whole, is that role, and any other is asked again. The `environment` is then asked once, in plain text, one line, as DV:700 asks it, and held by DV:719's answer test's rules for a text. The person names both; no agent does (WC:107).

**Interactive: the record.** The walk is written into **the record**, `.dev-workflows/records/<unit-id>.yml` — a file in a walkthrough's shape (EC:112-117), its `walkthrough:` block the unit's id as both `id` and `unit`, the role and the environment; its `preconditions` the skeleton's; its `steps` **each skeleton step the person has answered, and no other**, with the answer as its result. BL's walk verbs write and read it under `--record`, in the form `walk-new` writes and no other (S3-D9), and it is held as DV holds a walkthrough (BR §12, from DV:215-219). A record is read by no command but this one's interactive resume, and never by `/docs-verify`, which reads `.dev-workflows/walkthroughs/` alone (DV:55).

1. **The whole skeleton, shown first.** Before the first step is asked, the run shows every step the skeleton holds, each with its action, target, expect and source in the code, written as BR §2 writes a free-text value read from data, with the role, the environment, the preconditions and each clone not read or read in part (S3-D3), as DV:715 does before a walk. It says that each step you answer `confirmed` or `differs` is written into the record with its skeleton text and your answer, and each you answer `not done` by its action, a digest and your reason alone, committed at any end before the capture, and published by a push of the branch. **No step reaches the record before you have answered it**, so no skeleton step you have not read, and none you would not take, reaches history as text.
2. **One question per step to ask**, in order. Its text gives the step's number, its action, target and expect, and its source in the code, each written as BR §2 writes a free-text value read from data. It says what each answer records, and **the renamed-control rule** (DV:715; EC:130): a control or a route found under another name is `differs`, what you did and saw being its name now and what followed; one not found at all is `not done`, save where the step's `expect` says it is hidden or absent, where not finding it is `confirmed`. **`differs` is also the answer where you did something before or after the step that it does not name**, and the text then says what.
   ```
   choices: ["confirmed", "differs (you'll be prompted for what you did and saw)", "not done (you'll be prompted for why)", "Stop — keep the answers for a later run"]
   ```
   `differs` and `not done` ask for their text, plain, one line, required, and re-asked where empty or multi-line (DV:719's answer test). A free-text answer naming one of the four is that one; any other is asked again.
3. **Each answer is written at once, with its step, in one write.** On a new capture the first step answered is written by `walk-new --record`, with the role, the environment and the preconditions, and each later one by `walk-append --record`. Each takes `--answer`, a JSON file the Write tool writes and DV:719's answer test holds, and writes the step and its result together (S3-D9), so no step stands in a record without its answer: `confirmed`; `differs`, its `observed` the person's text; `not done` as EC §5's `blocked`, its `note` the reason (EC:131: "the step's outcome could not be established"). **A `not done` step keeps no skeleton text**: BL writes its `action`, a `target` that is the digest of its normalised `(action, target)` (S3-D9), no `expect`, and its result. The alignment needs equality, not text, and the digest gives it; the step's text — a route the person would not take, another role's screen — is never written. So every answer and every reason is in the record the moment the answer is given, and a step not yet answered is in none. The first `walk-new --record` to exit 0 begins the walk.
4. ***Stop***, and every other end of a walk that has begun before the capture commit, makes the **record commit** (S3-D11). The report names the record, the steps it holds an answer for, and the resume, `/docs-capture <id>` on the branch that holds the commit.
5. **No image.** An interactive run takes no screenshot: the folder mode carries images (FAM:818). The consent and the report say so.

**Interactive: the resume.** Where Phase 1 found a record (S3-D2 test 7), the run is a **resume**. The role and the environment are the record's, its role held to the unit's `roles` at test 7. **The skeleton is derived again**, after the branch, at today's commit, as S3-D3 says: the record holds the steps an earlier session answered, from code at a commit the record does not hold, and no step that session did not answer. An agent derives the skeleton, so two derivations can word a step differently on unchanged code; the alignment below is built to ask a step again rather than skip one.

**The alignment** is BL's `align` (S3-D9), which reads the record itself, so its steps reach no other program (BKR:28). It pairs the record's steps with the new skeleton's by their longest common subsequence on the normalised `(action, target)` — each label case-folded and its whitespace collapsed, a `value` set aside — a recorded `not done` step pairing by its digest, and prints indices only.
- **The tie-break.** A longest pairing is not unique where a step repeats, as *Next* does on each page of a wizard. Of the longest pairings, `align` takes the one whose last paired skeleton step comes earliest, and of those, the one whose last paired recorded step comes latest. So a resume asks more, and never less.
- **The case, which the self-test holds.** A record of `navigate /orders/new` and `click Next`; a skeleton derived again of `navigate /orders/new`, `click Next`, `type Quantity`, `click Next` and `click Save`. Both pairings of length two are longest. The one taken pairs the recorded `click Next` with the skeleton's first, and the resume asks `type Quantity`, the second `click Next` and `click Save`. The other would ask `click Save` alone, and skip two steps never asked.
- **The steps to ask** are the new skeleton's steps after the last one paired.
- **Superseded steps.** A recorded step after the last pair that pairs with nothing is **superseded** wherever the new skeleton holds steps after the last pair to ask: it is the earlier session's wording of a step asked again now. A superseded step is shown in the resume question and reported, and written to no walkthrough: the first answer this resume writes goes after the last paired recorded step, by `walk-append --record --after <n>`, which drops the superseded steps from the record (S3-D9), so no record holds a step beside its re-asked counterpart. Where the new skeleton holds no step after the last pair, the recorded steps after it stand, the end of the process as the person recorded it. A recorded step before the last pair that pairs with nothing stands too: a step the person took that the skeleton derived now does not hold.
- **A skeleton step before the stopping point that pairs with nothing** is not asked, and the reconciliation reports it (S3-D6).
- **Nothing pairs.** Where no recorded step pairs with the skeleton derived now, there is no stopping point, and guessing one would be worse. The resume stops with `DOCS_CAPTURE_RECORD`, its line saying what was observed — no recorded step pairs with the skeleton derived now, which a second derivation can word otherwise on unchanged code — and both ways out: run `/docs-capture <id>` again, since another derivation may pair; or remove the record and commit, then capture again, which discards the answers. Nothing is written.

Then one question. Its text gives, each value written as BR §2 writes a free-text value read from data:
- the role, the environment and the preconditions the record holds;
- **each answered step's action, target and expect, beside its outcome** and its `differs` text, since a `confirmed` is taken on that text; a `not done` step by its action and reason alone, with, where it pairs, the text of the skeleton step it pairs with;
- each step to ask, with its source;
- each superseded recorded step, and each skeleton step before the stopping point that pairs with nothing, which this resume does not ask;
- the record's source: *uncommitted in your working tree*, or the last commit to touch it, with its author and date, as DV:701 names a walkthrough's.

Where steps are left to ask, `<n>` the first, and where none is:
```
choices: ["Resume at step <n> of the skeleton (Recommended)", "Cancel — nothing is written"]
```
```
choices: ["Compose from the recorded answers (Recommended)", "Cancel — nothing is written"]
```
**Where the skeleton has moved under the answers** — a recorded step is superseded, or a skeleton step before the stopping point pairs with nothing — the code or the planner's wording has changed, and whether to go on is the person's call. The same arrays then carry no `(Recommended)`, as the consent recommends nothing where an image will not be taken (S3-D17):
```
choices: ["Resume at step <n> of the skeleton", "Cancel — nothing is written"]
```
```
choices: ["Compose from the recorded answers", "Cancel — nothing is written"]
```
The question's text says how to start again instead: remove the record and commit, then run again. *Resume* asks each step to ask (step 2 above), then goes to Phase 7; *Compose* goes straight there. A free-text answer naming one of the two is that one; any other is asked again. The record's free text is data any committer can edit, within the form `walk-new` writes (S3-D9); the question showing each answer with its step, and naming the source, is the control, as DV's is (S2-D9's note).

**Folder.** The capture directory is read once, at Phase 2, by **the folder program**, the command's own:

- **The directory** is held as S3-D14 says: a real directory by `lstat`, not a link, outside `<top>`. Its entries are listed once, never recursed into; **a folder of more than 1,000 entries is refused** with `DOCS_CAPTURE_FOLDER`, naming the cap, rather than read in part, since a truncated listing would drop images in an order nobody chose. Each entry is a regular file by `lstat`, or counted and never followed — a link, a directory, another kind. A name outside the folder-name class is counted and never printed (S3-D14).
- **The account is copied first.** `capture.md`, or in the fallback form `notes.md`, is copied into `<walk dir>` as `take` copies an image (DV:102): opened without following a link, streamed, at most 1 MiB, refused beyond. The copy is held by its blob, as DV:599 holds the page's copy, and everything after reads the copy alone: the program's parse, the composer, the quote tests.
- **Line endings.** The account is strict UTF-8; a leading byte-order mark and CRLF line endings are in shape. The program and every quote test set aside a CR before `\n` and a leading byte-order mark, as DV's return test and marker program do (DV:636-641, :842-849).
- **The preferred form: `capture.md`** — numbered steps with images referenced inline, "unambiguous about order and alignment" (FAM:805-812). The program prints its items — each numbered list item's number, first line and last line in the copy — and, per item, each image reference `![<alt>](<name>)` whose `<name>` equals a listed file's name, whole, a known set, and ends in an image extension. A reference holding `/`, `..`, a query, a fragment or a scheme is refused and counted, never followed — save under `object-store` and `cdn`, where a reference may be a URL, which reaches BR §11's `url` test through a JSON file (S3-D8). A listed image no item references is reported, and not taken.
- **The fallback form**, the `notes` form (batch 2, with S3-D21): no `capture.md`; images named `<nn>-<name>.<ext>`, `<nn>` one to three digits, read in numeric order, two images with one number refused; and `notes.md`, of free prose — written by the person, then checked against the images by `capture-reader`, or, where none stands, drafted by it and approved by the person (S3-D21). The composer proposes which image follows which step, and the person confirms it (S3-D7): the family design's form, which "proposes an alignment of notes to images and asks you to confirm it rather than assuming one" (FAM:814).
- **Neither form** stops with `DOCS_CAPTURE_NO_ACCOUNT`, which names the convention and the page that documents it, since "a convention nobody can look up is not one" (FAM:805).
- **The images' copies** are taken at Phase 2, as each is named, by the image program's `take` (DV:102), streamed and bounded by `images.max_bytes` under `in-repo`, into **`<image dir>`**, a scratch directory of their own, never `<walk dir>`, which holds the composer's handoff and the account's copy. So the image placed is the one the folder held when the run read it, whatever happens to the folder later. Under `object-store` and `cdn` nothing is copied for placement: the person uploads (S3-D8). In the `notes` form every numbered image is copied, under every policy, for `capture-reader` to read, and a copy under those two policies is never placed (S3-D21).

**An account that references more than 200 images is refused** the same way, naming the cap. The caps — 1,000 entries, 200 images, and an account of at most 1 MiB — are the author's, an *assumption*, set against `walk-new`'s 200 steps (BL:186) and a walkthrough's 1 MiB (EC:114).

**A folder inside `<top>` is refused** (a narrowing, *Departures*). Its screenshots are not yet judged (S3-D8), and inside the repository they are untracked changes that §6.2's clean-tree check names, whose *Stash* would hide the very files the run reads (FH:164). Keeping the folder outside also keeps it out of every `git add` a person runs there.

**The walk directory and the image directory** are `command mktemp -d` directories in `workflows-core:run-flags` §7's place, held by DV's scratch test (DV:38-53, :238), as DV's walk directory is (DV:599). They hold one run's copies, handoffs and held returns, the run removes them at its end, and **no later run reads either**: the account a later run resumes from is the record.

### S3-D5. The composer's `capture` mode

**`walkthrough-composer` gains a third mode, `capture`**, beside `compose` and `extend`, which do not change. In it, the account is what the agent reads in place of a page.

- **Tools: `["Read"]`, unchanged.** It reads its handoff, the account's copy and EC. **It never reads code, and never an image**: its *Hard rules* gain that it reads no path the account or the handoff names, an image's least of all.
- **Inputs:** `mode: capture`; `account_path`; `form` — `list` for a `capture.md`, `notes` for the fallback, `record` for an interactive capture; the unit; the role, given, never proposed; in the `notes` form, the images by name and number.
- **What it composes.** In the `list` and `notes` forms, the walkthrough's steps from every line of the account. In the `record` form, only the steps that replace each step answered `differs`, from that step and its observed text: a `confirmed` step is copied into the walkthrough verbatim by `walk-new` (S3-D9), never by the agent, and a `not done` step is written nowhere.
- **Method.** WC's Method steps 2 to 5 (WC:46-62), read with "the account" for "the page" — each thing the account says the person did or saw is a claim, a step states one, a line no step of the five verbs expresses is `uncoverable` with the reason (WC:57-62) — **with three rules overridden and one narrowed, so that the mode writes nothing the account does not say**:
  - **WC:50's default route is overridden**: a `navigate` takes only a route the account names, and no step navigates to `/` for an account that names none;
  - **WC:50's value "its words allow" is overridden**: a `type` or `select` takes only a value the account gives, and a line that leaves the value open is `uncoverable`, the reason saying so;
  - **WC:53's reach-only step is overridden**: every step states an account line, and none merely reaches a place;
  - **WC:52's instruction's own effect is narrowed to the account's words**: after `type` or `select`, the element holding the value the account gives; after `navigate`, the route it names; after `click`, the element the account's next line acts on, which that line names — or, on the account's last line, a look at the control it names (WC:47);
  - **`expect.kind` is held to a word**, `^[a-z][a-z_]{0,31}$`, WC:51's `heading`, `visible`, `hidden`, `text`, `url`, `value` and `disabled` among them, so that the one value the account test below exempts is a word and never prose.

  In the `list` and `notes` forms it proposes `preconditions` from what the account says held before the first step, `[]` where it says nothing; in the `record` form the walkthrough takes the record's own (S3-D9). In the `notes` form it proposes `captures`, per image `{image, after_step, shows}`, `shows` the words of a line of the notes, the proposal the person confirms (S3-D7).
- **Return:** `status`; `preconditions`; `steps`; `coverage`, per account line its quote and line, then its steps or `uncoverable: <why>`; `captures`, in the `notes` form alone; `notes`.
- **Held** before anything shows or writes it, by DV:608-695's return test and DV:610's claim test, and these more:
  - **every returned step is named by at least one coverage entry**, and every coverage entry names steps or is `uncoverable`;
  - **in the `list` and `notes` forms, every string value of every step's `target` and `expect`, `kind` aside, and every precondition, stands in the account's copy, character for character** — so no label, route, value or result enters the walkthrough that the account does not hold;
  - in the `record` form, every coverage entry's line is the line holding the `result:` of a step `walk-check` lists under `differs`, and each such line has an entry; and **every string value of each step an entry names, `kind` aside, stands in the one recorded step whose `result:` that line holds** — its own `target` and `expect` values, or its decoded `observed` text — which `walk-check --record --covers` tests inside BL (S3-D9), since no program but BL reads a walkthrough-shaped file (BKR:28) and BL prints no observed text (BL:245). So a label from another recorded step, one answered `not done` among them, cannot pass;
  - in the `notes` form, each capture's `image` a name the run handed over, its `after_step` a returned step, and its `shows` a substring of one line of the notes' copy, one line of at most 500 characters.

  A return that fails is unusable. **A return holding no step** — every line `uncoverable` — is unusable too, since `walk-new` takes 1 to 200 steps (BL:186), and its report lists each line and why. Unusable, the run ends with nothing written to the walkthrough: a folder run by the stop route, an interactive run by its record commit (S3-D11), the report quoting the agent's `notes` as BR §2 writes data.

**In the `list` form, the captures are the program's**, never the agent's: each image a `capture.md` item references follows the last step that covers any line of that item, by the held coverage, and its `shows` is its reference's alt text where that is in `walk-new`'s string class and not blank, else the item's first line where that is. **An image whose item no step covers, or for which neither text serves, is not taken**: the steps question and the report show it beside the account lines no step expresses (S3-D7).

**Rejected:**
- **A new agent.** It would carry a second copy of WC's vocabulary rules, its hard rules and the definition of when a step states a claim, which BL's self-test pins between WC and UB (`states_definition_pinned`, BKR:33) — two copies of one rule, which drift. The overrides above are four sentences of a mode, against a second agent.
- **The skeleton, with the answers as results, as the walkthrough** (S3-D9).
- **`doc-writer`**, a page writer, for a YAML composition.

**WC's changes**, each named: its description (WC:3) and opening (WC:7) name `/docs-capture`; *Inputs* and *Entry validation* gain the mode; Method steps 2 and 6 gain the account and the given role, and the overrides above; *Output* gains `captures`; and the hard rule "NEVER … propose a `captures` entry" (WC:104) holds in `compose` and `extend` and in `capture`'s `list` and `record` forms. `/docs-verify`'s fixtures re-run on the two old modes are the check that they read as before.

### S3-D6. The reconciliation

**A program, not an agent, computes the difference: BL's `align`** (S3-D9), with the pairing, the normalisation and the tie-break the resume uses (S3-D4), so that one implementation decides both. Given the skeleton — the planner's held return, on a resume the one derived again — and the walkthrough to be written, each a JSON file the run writes, whose `record_step` entries `align` resolves in the record itself, it pairs the two step lists and prints indices only:

- the pairs matched;
- the pairs matched whose `expect` differs;
- each skeleton step the capture holds no match for, with its source in the code where the session has it;
- each captured step the skeleton holds no match for;
- from an interactive capture, each step answered `not done`, with its reason, as `walk-check` lists it;
- for a tutorial, each journey surface no captured step matches a skeleton step of: "the capture did not pass `<surface>`" — on a resume, a recorded step counting for a surface only where it pairs with a step of the skeleton derived again, since the record holds no surface tag;
- on a resume, that the recorded steps are an earlier session's, from code at a commit the record does not hold, which of them pair with the skeleton derived again, and each one superseded (S3-D4);
- the planner's `unreached`, in the session that derived the skeleton.

**It is shown, reported and never resolved.** The run shows it before the steps question (S3-D7) and writes it into the report and the pull-request draft; an interactive capture's record holds part of it: each `confirmed` or `differs` step against its skeleton text, and each `not done` step's reason. Nothing in it changes a step, a capture or the backlog, and no option is recommended because of it: "you may have skipped a step, or the code may carry a path you never use. Either is worth knowing, and neither is an error" (FAM:816).

**Why the walkthrough holds the capture's version, and that this is not a resolution.** A user claim is settled by observation, and reading the code that renders it "is not the same act as looking at it" (EC:26). So the walkthrough records what the person did, and the code's reading stands beside it in the reconciliation. Which of the two the product should do is the person's to decide; the run decides neither. Where the code's reading resurfaces when `/docs-write` drafts the page, the claim is marked (S3-D12), and `/docs-verify`'s walk observes it.

Where there is no skeleton (S3-D2 test 9; S3-D3's outcomes), the reconciliation says so, and why.

### S3-D7. The steps question, and the gate on a captured walkthrough

**One question, after everything is shown and before anything is written to the walkthrough.** Its text gives, each value as BR §2 writes a free-text value read from data:

- the walkthrough to be written — its role, environment and preconditions, each step by its number with its action, target and expect, and each capture by its slot, with the step it follows, its `shows`, and its image's name in the folder or its URL;
- each account line no step expresses, with why, which the walkthrough will not hold, and each image not taken, with why (S3-D5);
- the reconciliation (S3-D6);
- **in the `notes` form, where the account is a draft the person approved** (S3-D21), that they check each string shown for what must not be published — a name, a host, a token copied off a screen — since this is the last question before the commit, and the fitness question that follows judges the images alone.

```
choices: ["Write this walkthrough (Recommended)", "Cancel — nothing is written to the walkthrough"]
```

In the fallback form, where the alignment is the composer's proposal (S3-D4), confirming it is the person's (P-D12), so no option is recommended:

```
choices: ["Write this walkthrough and this alignment", "Cancel — nothing is written to the walkthrough"]
```

*Cancel* takes the stop route — in an interactive capture by way of its record commit, so that the answers stand for a later run. A free-text answer naming one of the two is that one; any other is asked again. This is Q1's question for this command; Q1 also asks whether `/docs-verify` takes its counterpart.

**The gate on a captured walkthrough** — the item P:194 leaves this sub-project — **is the person who performed the process, reading every step before it is written, with the programs that hold both returns.** No reviewer agent grades the walkthrough. This is the gate `/docs-verify`'s composed walkthrough has (S2-D11), and the walkthrough holds no prose to grade. The page drafted from it then takes `doc-reviewer` at Opus (UB §4.3), and `/docs-verify`'s walk (S3-D13). Rejected: an Opus reviewer of the walkthrough, which would grade, after the fact, what the one person who saw the screens has just read.

### S3-D8. Images

**One set of rules for every command that places an image** (P-D9, P:113): `images.policy` — `in-repo` under `images.root`, or under the internal tree for an internal unit, one path per slot, within `images.max_bytes`; `object-store` and `cdn` commit nothing — and one fitness question per run over every image, by its path or its URL. The classes and programs are DV's (DV:58-61, :63-100, :102-205), moved to BR so that all three commands cite one copy (S3-D16).

**The trigger is observable**: a folder run **takes images** where at least one item of its `capture.md` references a listed image file, or, under `object-store` and `cdn`, a URL; in the `notes` form, where the folder holds a numbered image. An interactive run takes none (S3-D4).

**Slot names come from the step, never a file** (P:148): `step-<n>` for the image after step `<n>`, and `step-<n>-<k>` for the `<k>`-th after it, `<k>` from 2. Each is in `UNIT_ID`.

**Under `in-repo`** each image's copy (S3-D4) is placed at Phase 8, by DV:893's rules: `<images.root>/<unit-id>/<slot>.<extension>` for a public unit, and `<content root>/internal/assets/<unit-id>/<slot>.<extension>` for an internal one. Before each placement, the tests DV:771 makes — the image program's `state`, the tracked test where a file stands, no file of another extension at the slot, and `check-ignore` exiting 1 — and then `place`, which follows no link on the way. DV:771's first test, the walk's class test's `ref`, needs a page, which a capture has none of: here the placement path is held to `IMAGE_PATH` (S3-D9) in its place, and the reference is `/docs-write`'s to build (S3-D12).

**An internal unit's content root**, for its `in-repo` images:
- where the unit's `page_path` is set and passes the page-path test (BR §3), the content root it lies under, and nothing is asked;
- else where the run has one content root, that one;
- else one question at Phase 3, its options the run's content roots by path, in the profile's order, the overflow rule of `workflows-core:next-phase-offer` where more than four, a free-text answer resolved whole against the set and asked again otherwise.

`/docs-write` then holds the page to that root (S3-D12), since an image under one content root cannot be linked from a page under another. **Where the run has several content roots, the consent names `images.root` and the content root it lies under** for a public unit, since a page placed under another root cannot link it either, the case DV:893 already has; a unit left `captured` with images no page can link is TF's CAPTURE-STALE.

**Under `object-store` and `cdn`**, the person uploads and supplies the URL (PS:137-138). After the steps question, the run asks, once per image whose reference names a file, in the form DV:765-770 gives a slot's question:

```
choices: ["I have uploaded it (you'll be prompted for its URL)", "Leave this image out", "Cancel — nothing is written"]
```

*I have uploaded it* asks for the URL, plain text, one line, written to a JSON file by the Write tool and held by BR §11's `url` test under `images.public_prefix`, or `images.internal_prefix` for an internal unit under `object-store` (DV:58, :63-100) — refused, never printed, and this question asked again, its text saying why, where it fails. *Leave this image out* takes no capture for it, and the fitness question and the report name it as not taken. *Cancel* takes the stop route. A free-text answer naming one of the three is that one; any other is asked again. Under `cdn`, an internal unit's question says that the prefix is public whatever the page's visibility (DV:763). A reference already written as a URL in `capture.md` is held the same way. **Staging** — the item P:194 leaves this sub-project — **is the capture folder itself**, a directory the operator owns, outside `<top>`; the run copies nothing for these policies, and tests nothing of the folder's place but that it lies outside `<top>` (S3-D14). Revision 1's "never `/tmp`" is withdrawn: no run tested it, and nothing a later run needs lives in a scratch directory (S3-D4).

**Where images are taken and the profile cannot place them**, the run stops before the consent with `DOCS_CAPTURE_NO_IMAGE_POLICY`, dropping no image in silence, since the unit cannot be captured again (S3-D2 test 1): a profile with no `images` block; and an internal unit under `object-store` whose profile records no `images.internal_prefix`, where DV:763 leaves a slot unfilled.

**The fitness question** (P-D12), once, after the steps question and each URL, and before any write, over every image by its path in the folder or its URL. Its text says that nothing in this run judges what an image shows — in the `notes` form `capture-reader` read the run's copies to draft or check notes, and its reading answers nothing here (S3-D21), and the words of a drafted `notes.md` are judged by the person at the draft's question and the steps question, never here; that, for an internal unit under `cdn`, each URL is public; and that **a public image placed under `images.root` ships with the first build after its branch merges, whether or not any page references it** (ROUTE:177) — so this answer, not a later page, is when it is published. No option is recommended, as DV:775-777:

```
choices: ["They show nothing that must not be published", "Cancel — nothing is written"]
```

*Cancel* takes the stop route; no image is placed.

**Image metadata** — the item P:194 leaves this sub-project — is one new key on a capture entry, `image`: the placement path relative to `<top>` under `in-repo`, or the URL under the other two (S3-D9). Nothing else is recorded: no size, no hash, no source file name, no time.

**Video is refused by its extension.** A name outside the six image extensions (DV:59) is no image, reported and not taken. An animated GIF is an image, and the fitness question covers it.

### S3-D9. The walkthrough a capture writes, the record, and BL's verbs

**Where.** `.dev-workflows/walkthroughs/<unit-id>.yml`: the fixed id DV:55 gives a walkthrough a unit does not name, so the walkthrough's id is the unit's id (S3-D2 test 6).

**What.** The `walkthrough:` block — `id`, `unit`, the role, the environment; `preconditions`; `steps`, in order; and `captures`, each `{slot, after_step, shows, image}`. **No `stamp:` and no `result:`.** A capture's walkthrough is the process as performed, not answers to a walk, so it holds no result; an interactive capture's answers stay in its record. EC:147's sentence becomes "writes no stamp, and keeps its answers in its record, which no walk reads", and P-D11's "never count" holds by construction, since a walk of the walkthrough has nothing to take and nothing to clear.

**Rejected: the skeleton's steps with the person's answers as results, as the walkthrough.** Two of the shipped behaviours make that walkthrough wrong for every later walk. A step answered `not done` would be walked again by `/docs-verify`, which clears every result at its stamp (DV:709), answered `blocked`, and fail the move test every time (DV:773). A `differs` step would keep the skeleton's target, STEP-RETARGET's stale step from its first commit (TF:312-316). That form is the record's, at a path no walk reads (S3-D4).

**BL's verbs.** One new verb, `align`; the rest are flags.

- **`--record`**, a bare flag on `walk-check`, `walk-new` and `walk-append`, has each read or write `<top>/.dev-workflows/records/<id>.yml` in place of the walkthrough, under the same tests: `records` a real directory by `lstat` and the record a regular file, each opened without following a link (BL:147-150). BL's docstring sentence on what it opens and writes (BL:246-251) names the record.
- **A record's shape** is a walkthrough's, less two keys: `captures:` and `stamp:` are each `top-key` in a record, so that holding text alone is a property of the shape.
- **A record's form is `walk-new`'s.** Every read and write under `--record` parses each line into its values, holds each to the classes of the verb that writes it — `walk-new`'s for a step and the `walkthrough:` block (BL:2777-2812): a string of at most 500 characters on one line, a key in `^[a-z_][a-z0-9_]{0,31}$` and no YAML word, an `expect` holding `kind`, one of the five verbs; `walk-record`'s for a result (BL:175-181) — writes it again as `walk-new`, `walk-append` and `walk-record` would write that value (BL:2346), and requires the same bytes. A raw bidirectional control, which the line shape's `control` reason does not cover (BF:68) and `walk-new` writes escaped (BL:2342-2355), fails it; so do another indent, a comment between a step's keys, and a result in block form. `walk-check --record` prints `form`, `written` or the first line not so with its reason, so S3-D2 test 7 refuses a hand-edited record early, by line and reason; each writing verb under `--record` refuses one, exit 3, `record-form`. **A hand-edited layout is refused, never copied.**
- **`--answer <file>`**, under `--record`, on `walk-new` and `walk-append`: the step's result, from a JSON file held as `walk-record` holds one (BL:175-181), written with the step in the same write, so a record step always holds its result, and one without a result is outside the form. **Where the outcome is `blocked`** — a `not done` — the step is written by its `action`, a `target` that is `sha256:` and the hexadecimal SHA-256 of its normalised `(action, target)` as `align` normalises one, and no `expect`, with its result: the one record step whose `target` is no skeleton text, and the one the form rule takes without an `expect`. `walk-record` is not used under `--record`.
- **`walk-append --record --after <n>`** appends after recorded step `<n>`, dropping every step after it — a resume's superseded steps (S3-D4) — and numbering the new one `<n>` + 1; refused, exit 3, `step-absent`, where no step is `<n>`.
- **`align --repo <top> --left <file> | --left-record <id>, --right <file>`**, the new verb, pairs two step lists — each a JSON list of steps the run wrote, or the unit's record, read and held as `walk-check --record` reads it, a list's `record_step` entry resolved in the record — by their longest common subsequence on the normalised `(action, target)`: each label case-folded and its whitespace collapsed, a target mapping's keys sorted and its `value` set aside, a record's digest step compared by its digest. Of the longest pairings it takes the one whose last paired right-hand step comes earliest, then the one whose last paired left-hand step comes latest (S3-D4). It prints indices only — the pairs, each side's unpaired steps, the last pair — and no text. It is the one implementation of the normalisation: the reconciliation (S3-D6), the resume's alignment (S3-D4) and `--answer`'s digest each use it, and the self-test holds S3-D4's wizard case and a digest's pairing.
- **`walk-check --record --roles <file>`**, the file a JSON list of the unit's `roles` the run wrote with the Write tool, prints `role_in_roles`: whether the record's `role` is one of them, whole, as text — never the role itself.
- **`walk-check --record --covers <file>`**, the file the held composer return's steps and coverage, prints `covers`, `ok` or the coverage entries that fail: each entry's steps' string values, `kind` aside, each standing in the one recorded step whose `result:` line the entry names — that step's own `target` and `expect` values or its decoded `observed` text (S3-D5). The text stays inside BL, which prints none (BL:245).
- **`walk-new`** takes an optional `captures` list in its `--from` JSON: each entry's `slot` in `UNIT_ID`, its `after_step` one of the steps it writes, its `shows` in its string class, and its `image` in **`IMAGE_PATH`** — `PAGE_PATH`'s rule with an image extension in place of `.md` — or a URL by **shape alone**: one line opening `https://`, at most 2,048 characters, holding no whitespace and no character BR §3's class test's `X` names. It writes them after `steps:`, each a one-line flow mapping of double-quoted values, which the reader already takes (BL:2230-2242).
- **`walk-new`'s steps** may each be `{"record_step": <n>}`, and its `--from` may hold `"from_record": true` in place of `role`, `environment` and `preconditions`. Each is the record's values, parsed and held as the form rule above holds them, and **written by `walk-new` itself** — a step's `action`, `target` and `expect`, its `result:` dropped; the role, the environment and the preconditions — **never a line copied**. Each is refused, exit 3, `record-form` unless the record is in its form, its `unit` the walkthrough's and each `<n>` one of its steps, and `record-absent` where no record stands. So an interactive capture's `confirmed` steps, its role, its environment and its preconditions reach the walkthrough as the record holds them and as `walk-new`'s classes allow, with no agent and no hand between.
- Without `captures`, `record_step`, `from_record` or `--record`, `walk-new`'s output is byte for byte today's, which `/docs-verify` relies on, and the self-test pins it. BL:194's "no captures:" becomes "captures: only where `--from` holds them".
- **`walk-check`** prints, for each slot, `image` where it is in `IMAGE_PATH`, and `image_kind` — `path`, `url` or `none` — never a URL itself, counting those outside both in `images_outside_class`.
- **`moved --records`** names, under `records`, each `--id` for which a ref holds a file at `.dev-workflows/records/<id>.yml`: **the base** — `origin/<base>`, and the local `<base>` where `moved` reads it (BL:41-55) — under its `base` member, and each unmerged ref it examines — every ref past its drops, newest first, at most sixty (BL:56-64), kept or not — by its short name in the branch class, as `moved` names any, with `ahead`: whether that ref holds commits HEAD lacks — `git merge-base --is-ancestor <its object id> HEAD` exiting 1, an exit other than 0 or 1 read as `ahead` too, so that a read that cannot tell counts the ref. One `git cat-file --batch-check`, by object id, answers every ref and id at once. `moved` drops HEAD's branch, but not its remote-tracking ref (BL:58), which holds this branch's own record once pushed: `ahead` is what tells the two apart. `/docs-capture` reads the answer by S3-D2 test 7's rule; `/docs-write` reads it whole (S3-D12).
- **`id-class`** serves as it stands (S3-D2 test 6). `walk-stamp` is not used.
- **EC §4's shape** takes `image` among a capture entry's keys (EC:114), its reason still `capture`, and says where a record lives, the two keys it refuses, its form, and that no walk reads one. EC §4, BL and its `--selftest` change in one commit (BKR:28). The self-test gains a captured example and a record, read from EC §4, as `walk_ec_example_in_shape` reads today's (BL:5229), and cases for each `record-form` reason.

**The `URL` class has one implementer, BR §11** (M1). BL never decides that a URL is safe to reference: it holds a URL's shape so that the walkthrough stays in shape, and prints none. A command that needs the URL — `/docs-write`, building a page's reference — reads it from the walkthrough with the Read tool, as data, writes it to a JSON file with the Write tool, and holds it by BR §11's `url` test under its prefix, as a typed URL is held (DV:63). Rejected: a Python copy of the class in BL pinned to BR §11 by the self-test, which is two implementers held equal where one suffices.

**Held.** `walk-new` runs in the bracket DV:217 gives it, its last line the walkthrough's blob. **Where it takes `record_step` or `from_record`, the same Bash call brackets the record too**: the record's blob, which must be the run's last blob of it, before the verb, and again after it, so that a record changed since the steps question stops the run before the walkthrough it would feed is written, not at the commit's hold after it. `walk-append --record` runs in DV:217's bracket on the record, and `align` with the record in DV:216's. One `walk-check` read follows, in DV:216's bracket, and its `steps` and `slots` must equal what was handed over. The walkthrough is held again immediately before §6.3's `add`, and so is the record. The brackets move to BR (S3-D16). `walk-new` writes every line ending in `\n` (BL:194), and `record_step` and `from_record` are written by the same verb, so no line-ending setting changes what the commit stores: S2-D9's CRLF case, which a prepare's hold after its commit answers, does not arise.

### S3-D10. The status `captured`

**BF §3** gains it, with its writer, by BF:104's own reasoning: the sixth value its paragraph foresaw, from `missing` and leading to `drafted`. **The rows P-D6 gives** (P:83, P:85):

| From | To | What moves it | Which command writes it |
|---|---|---|---|
| `missing` | `captured` | a person performed the process and its walkthrough was recorded | **`/docs-capture`, in the commit that holds the walkthrough and its `in-repo` images** |
| `captured` | `drafted` | a page is written from the walkthrough | **`/docs-write`, in the commit that writes the page** |

**Under Q6's recommended answer**, two more, each an extension of P-D6 and P-D15 (*Departures*):

| From | To | What moves it | Which command writes it |
|---|---|---|---|
| `captured` | `drafted` | `--refresh` finds a page carrying this unit's id and a marked claim | **`/docs-audit --refresh`** |
| `captured` | `published` | `--refresh` finds a page carrying this unit's id and no marked claim | **`/docs-audit --refresh`** |

BF §3 says the unit "moves along the transitions below and no others" (BF:102), so the table it ships holds exactly the rows the answer to Q6 gives. `stale → captured` stays with the drift track (P:88). BF:102's "one of five values", BF:104's paragraph and BF:116's "Four values … three commands" are each rewritten against what ships. **`schema_version` stays 1** (P:88). An older release reads `captured` as an unrecognised status (BF:104; P-D16, P:172).

**Coverage.** A `captured` unit counts in its cell's denominator and never in its numerator (BF:151; P:88).

**`/docs-audit --refresh`** knows the value (P-D15). AUD:231's unrecognised-status bullet no longer reaches it. A `captured` unit no page carries stays `captured`, its walkthrough preserved (BF:88). **Where a page carries a `captured` unit's id** — the case where a `/docs-write` commit's backlog move a merge lost — the refresh, under P-D6 as approved, reports the page and the unit and leaves the unit `captured`; `/docs-write` then refuses the unit at its test 3, and its line for a `captured` unit names the move by hand, which BF:116 gives a person. Under Q6's recommended answer, the refresh lands the unit as it lands a `missing` one (AUD:226; BF:118-121): `drafted` where the page holds a marker, which every backlog run's page does until it is verified (EC:63), and `published` where it holds none. `docs-audit-reviewer` knows the value (its :38 and :111).

**The lifecycle's other copies**: CM:92, which gains `captured` where Q6 gives it the refresh's arms; ROUTE's steps; and the `docs-backlog.md` reference page's state diagram, its labels quoted for the mermaid gate. **FG:110 is no lifecycle copy**: it gives the `unit:` key's "three readers and one automated writer", and `/docs-capture`, which reads it at test 3, makes the readers four (*Files touched*).

### S3-D11. Commits, the handoff, and the ends

**FH §6.3 gains this command's two verbs.**

- **`capture`**, the commit that moves the unit. Subject `docs: capture <unit-id> (<type>, <audience>)`; body `Unit: <unit-id>` and `Walkthrough: <unit-id>` — **no `Page:` line**, since a captured unit has no page; FH:178's "two lines, `Unit:` and `Page:`" gains this command's form. Its paths: the walkthrough, each `in-repo` image placed, `.dev-workflows/docs-backlog.yml`, and, for an interactive capture, the record. Its edit: `backlog-lines.py edit --id '<id>' --from missing --status captured --walkthrough '<id>'` (BL:86-110), `--from` refusing an entry another writer moved meanwhile and `--walkthrough` naming the walkthrough in the commit that holds it, as DV:1010 does.
- **`record`**, the commit that keeps an interactive capture's answers when the unit does not move. Subject `docs: record <unit-id> (<type>, <audience>)`; body `Unit: <unit-id>` alone. Its paths: the record and `.dev-workflows/docs-backlog.yml`. Its edit: `edit --id '<id>' --from missing --status missing`, which writes nothing (BL:91-92) and refuses, `status-differs`, a unit another writer moved meanwhile — so FH:174's rule, a §6.3 commit after the unit's `edit` exits 0, holds. Its exit 3 or 4 — another writer moved the unit, or the backlog changed while it was read — makes no commit: the record stands as the walk left it, uncommitted, and the report says so and why, as DV:783 has it; its exit 2 is `DOCS_CAPTURE_BACKLOG_EDIT`. Before it, **the nothing-to-record test**, as DV:784's: where `git status --porcelain -z` over the record and the backlog prints nothing — a resume that recorded no answer — no commit is made, and the report names the commit that holds the record.

**When the record commit is made.** As DV:209 makes a walk's: once `walk-new --record` has exited 0, or a resume has been answered *Resume* or *Compose*, every end of the run but the capture commit makes it, after §6.4 — each unit-level end, each *Cancel*, and each stop. Two make none, since the record's state is then not the run's to commit: `DOCS_CAPTURE_WALK_WRITE` on the record (below), and an end the record commit itself meets — its `edit` exiting 2, 3 or 4, or a stop on its way. Those leave the record as it stands, and the report names it. A folder capture has no record: its account is the folder, the person's (S3-D4).

**No commit holds an image before the fitness question.** The record holds text alone, since an interactive run takes no image (S3-D4), so a record commit puts no unjudged screenshot in history, which a push publishes and only a rewrite removes (FAM:564).

**The unit-level ends of Phases 8 and 9**, an exclusive list. Each runs §6.4, then the record commit in an interactive capture, then goes on to Phase 10, where no push is offered unless the record commit was made:

1. an image whose placement test fails (S3-D8), whether or not earlier images were placed;
2. the image program's `place` exiting 1, or exiting 2, the path then named as one whose state the run does not know;
3. `walk-new` exiting 3 — `exists`, `shape`, `too-large` or `changed-while-reading` (BL:209-214), or, under `record_step` and `from_record`, `record-form` or `record-absent` (S3-D9);
4. the read-back after `walk-new`: a `walk-check` whose `steps` or `slots` are not what was handed over;
5. `edit` exiting 3 or 4;
6. §6.3's ignore test matching, or a refused commit.

**In the walk (Phase 6)**, a record write exiting 3 — `record-form`, `step-absent`, `too-large`, `too-many-steps` or `changed-while-reading` — is a unit-level end, by the record commit where the walk has begun, as DV:711 has a walk verb's.

**Stops in Phases 8 and 9**, each after §6.4: `DOCS_CAPTURE_WALK_WRITE`; `edit` exiting 2, `DOCS_CAPTURE_BACKLOG_EDIT`, as DV:240 has it; and `DOCS_CAPTURE_SCRATCH`.

**This command's routes into `DOCS_CAPTURE_WALK_WRITE`**, as DV:220-236 lists DV's, and no other:

- on the record: a write — `walk-new --record` or `walk-append --record` — whose bracket printed `not-hashed`, `not-held` or `no-blob`, or whose verb did not finish; a read — `walk-check --record`, or `align` with the record — whose bracket failed, whose two blobs differ, or that did not answer or answered out of shape; a Read of the record whose hold before or after failed; the record's hold before the `add` of a commit;
- on the walkthrough: `walk-new`'s bracket printing `no-blob`, or its verb not finishing; the record's bracket in the same call, where `walk-new` reads the record, printing a marker or two blobs that differ; the read-back's bracket failing, or its blobs differing; the walkthrough's hold before the capture commit's `add`.

Its line names the file, the route and, after any verb has run, that the file's state is not the run's: look at it, then commit it or restore it from git.

**§6.4 for this command.** Its **created paths** are the walkthrough and each image placed where nothing stood; its **edited paths** the backlog, and each image placed over a tracked file, copied first (BR §9). Unlike `/docs-verify`'s, this command's walkthrough is a created path: a capture that does not commit moves it under `unfinished/<unit-id>/` with its images, and restores the backlog. FH:183's "A user unit's walkthrough is never among a unit's created or edited paths" is narrowed to `/docs-verify`'s; **the record is never among this command's paths**, since the record commit keeps it. **An image reaches §6.4 only where the image program's `state`, run on its path immediately before, prints `file`** (DV:207); and **the walkthrough reaches it only where a hold, immediately before, finds it holding the blob `walk-new` printed**. A walkthrough or an image that fails either test is left where it stands, and the report names it and why.

**§6.5**, the push offer, once, where the run made a commit — a `record` commit among them, so that the record reaches `origin` for a resume on another machine. **§6.6** gains, for `/docs-capture`: the mode; the walkthrough, by its id, and each step written, by its number; each capture, by its slot, with its placement path — saying so where it replaced a tracked file — or its URL; each account line no step expresses; the reconciliation; and `/docs-write <unit-id>` as the next step; for a `record` commit, the steps answered and those left, and the resume. **§6.1 and §6.2 keep their text**; the slug is `docs-capture-<id>` (`workflows-core:branch-naming` §1.3), its prefix fallback `docs/` (§2.4). A record left uncommitted by a refused commit is a change the next run's §6.2 names, where *Proceed anyway* keeps it for the resume, as DV's uncommitted answers are (S2-D4).

### S3-D12. `/docs-write` takes a captured unit

**Selection.**
- **Unit test 1** takes `missing` or `captured` (DW:97; P:88), its line naming both.
- **Unit test 3** keeps its line for a `missing` unit. For a `captured` unit a page carrying its id is a move a merge lost; under P-D6 as approved the line names the move by hand (BF:116), and under Q6's recommended answer `/docs-audit --refresh`, as for a `missing` one (S3-D10).
- **Unit test 7** (DW:103): a `captured` unit must name its walkthrough, else `DOCS_WRITE_WALKTHROUGH` with a reason of its own. The walkthrough passes BR §7's admission and is read by `walk-check` (BKR:28): in shape, its `id` and `unit` the unit's, at least one step. Each capture's image is in class: under `in-repo`, `image` printed in `IMAGE_PATH`, naming a regular, tracked and clean file at the placement path S3-D8 gives for the unit's visibility; otherwise `image_kind` `url`, the URL read with the Read tool and held by BR §11's `url` test under the prefix its policy names (S3-D9). A failure refuses the unit, naming the slot.
- **`--next`** takes `missing` and `captured` candidates, in priority and then file order (DW:114; P:93). **`--batch`** is unchanged: it excludes `how-to` and `tutorial` (DW:114; P:95), so it never takes a `captured` unit.
- **The unmerged-branch read** passes `--own-moves`, and Phase 9's edit `--from` the status Phase 3's re-check found on the run's branch (Q4). Without the flag, a `captured` candidate is passed over wherever any other unmerged branch cut before the capture holds it as `missing`, since `moved` names a unit wherever a ref's status differs from the working one (BL:66-68) — S2-D2's C1 trap, reached by ordinary use.
- **A capture in flight, under Q4's second part.** The read passes `--records` too (S3-D9). A `missing` `how-to` or `tutorial` candidate the base or an unmerged ref holds a record for is passed over under `--next`, its reason naming the ref, so that no code-first draft is made of a unit someone is capturing; a `<unit-id>` run goes on, and its consent names the ref. **`/docs-write` keeps the plain rule**: any ref's record, the base's and an unmerged ref's alike, whether or not this branch holds it or the ref is `ahead`, hides the unit from a code-first draft; S3-D2 test 7's rule is `/docs-capture`'s alone, since it decides which capture to resume, and a draft resumes none. BKR:28's sentence that `/docs-write` passes none of `moved`'s and `edit`'s four flags changes with whichever part of Q4 is taken.

**Placement and consent.** Phase 2 places the page as today. **A captured internal unit's page lies under the content root its images were placed under** (S3-D8). Where `doc-location-finder`'s target lies under another, the target fails, and the run asks DW:145's *Enter a path*, its text naming that root; at the consent, *Enter another path* (DW:154) is held the same way; a typed path under another root is refused and asked again. The consent names each image by its placement path or URL. Then **the fitness question**, once, over every image: `/docs-write` places a captured unit's images by reference (P:113), so it asks. Its text differs from the capture's, since there is no folder here and an `in-repo` image is already committed on the capture's branch: it names each image by its placement path or URL; says that a public image under `images.root` ships with the first build after that branch merges, page or no page (ROUTE:177); and says that *Cancel* leaves each image where it stands, to be replaced or removed by hand:

```
choices: ["They show nothing that must not be published", "Cancel — nothing is written, and the images stay committed"]
```

*Cancel* takes the stop route with nothing written. Phase 3's re-check holds the walkthrough's `walk-check` answer and each image's blob to what the consent showed.

**Where the walkthrough's prose and images enter the page: Phase 5, through `doc-writer`**, where a walkthrough's slot comments enter it today (UB:145). The unit brief gains:
- **`captured: true`**, a top-level field the orchestrator writes for a `captured` unit alone;
- **`captured_images`**, one `{slot, ref, shows}` per capture with an image, `ref` built by BR §11's `ref` program from the page path and the placement path (DV:61, :93-97), or the URL BR §11's `url` test held; `shows` as the walkthrough gives it, read with the Read tool, as data. It is `[]` for a `missing` unit.

**UB's sections, each named** (BKR:29 has UB read whole on any change):
- **§2**, the two fields. Its `walkthrough` field says a captured unit's is the process a person performed.
- **§3.3 step 5**: after each slot comment a `captured_images` entry names, the image line as §3.4 step 5 writes one (UB:179), and still no file copied or staged.
- **§3.3 step 7**: under `captured: true`, what a person sees and does rests on the walkthrough. Where a scanner return names the same control, route or result otherwise, the writer writes the walkthrough's version and marks it `[NEEDS CLARIFICATION: <the code reads …>]`. The code's reading is shown, not followed, and the page goes to `/docs-verify` marked.
- **§4.3, Factual correctness** (UB:230): under `captured: true`, a claim the walkthrough states that a scanner return contradicts is no finding where it is marked so, and a BLOCKER where it is not.
- **§4.3, Screenshots** (UB:236): under `captured: true`, each `captured_images` entry's image stands once, on the line directly after its slot comment; any other image is a finding.

UB §1's list is unchanged: these are sections it already names.

**Phase 9**: `edit --status drafted`, with Q4's `--from`. The page and its references commit; the images are already in the tree from the capture commit.

**The page-level marker** a captured page carries is Q3's. **EC:63's sentence** "A page a backlog run drafts from the product's code and specifications has had no claim resolved by its audience's method" is truth-edited, whichever answer Q3 takes, to name a page drafted from a capture as well: a capture is not verification (P-D11).

### S3-D13. `/docs-verify` on a captured-then-drafted page

**It feeds the walk as any named walkthrough does.** Phase 1 test 6 admits it, named (DV:333-337). Its stamp state is `none` and it holds no result, so nothing counts and nothing is cleared (DV:365). The composer runs in `extend` (DV:601), and covers with the capture's own steps the claims the page took from them, appending only for what the capture did not show. The walk writes its stamp at its start (DV:709), as for any walkthrough. P-D11's rule, that capture's results never count, holds: the walkthrough holds none, and no command of `/docs-verify` reads a record (S3-D4).

**A slot already filled is not asked about.** The slot program (DV:751-761) also reads **the line directly after the slot's comment line**: where that line, its spaces, tabs and CR set aside, opens with `![` and ends with `)` — the form §3.4 step 5 writes (UB:179) — the slot is **filled**, asked nothing, and reported as filled before this walk. Asked, the walk's image would be written on the line directly after the comment, above the existing one, and the page would show two. The prepare's checklist (DV:801) names such a slot among those the run asks nothing for, and why. **BL's self-test pin of the slot program** (BL:6036-6058) gains the filled case — a fixture page whose slot comment is followed by an image line, on which the program prints the slot filled — in batch 1, with the program.

**The composed-steps question** is Q1's.

### S3-D14. Untrusted input

The command takes BR §2's rules by citation, and adds these:

- **The capture-directory token** is held to the class `^[A-Za-z0-9_./][A-Za-z0-9_./@+=,:-]{0,4095}$` by a quoted here-document whose delimiter holds spaces, as DV:250 holds the unit id — so no `'`, `"`, `$`, backtick, `\`, `~`, glob character or space reaches a command. The class is the author's, an *assumption*, and its cost is that a path written `~/…`, or holding a character outside ASCII, is refused: `DOCS_CAPTURE_SELECTOR`'s line says so, and to write the path out, absolute or relative, in the class. It may be relative, resolved against the session's working directory, or absolute. Then, single-quoted, a program resolves it by `realpath`, so every later step names the absolute path `take` requires (DV:102), and tests that the path the token names is, by `lstat`, a directory and no link, and that the containment test against `<top>` prints `outside` for its resolved path (S3-D4). A failure there, after the target, is `DOCS_CAPTURE_FOLDER`.
- **The folder's names** are held to the folder-name class, `^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$` — its 128 characters the author's, an *assumption* — before any is printed or used; each entry is read by `lstat`, never followed. The class refuses the default screenshot names of the common desktop systems, which hold spaces or parentheses: the consent gives the count refused and the class, and the command page says to rename them. An image reference resolves against the listing, a known set, and is never opened as a path (S3-D4).
- **The account's text** — `capture.md`, `notes.md`, a typed `differs`, a typed reason, the record's text — is data. It reaches the composer through a file and the Read tool, and a question, the report and the draft as BR §2 writes a free-text value read from data. It reaches no shell: each typed answer is written by the Write tool, and the folder program reads its files by a path held to its class (DV:30).
- **The record** is a tracked file any committer edits. It is read by `walk-check --record` alone, its outcomes from that verb's closed set; it is held to the form `walk-new` writes and its role to the unit's `roles` (S3-D9); and the resume question shows each answer with its step and names the record's source (S3-D4).
- **The images** reach no shell, and no agent but `capture-reader`, which reads the run's copies in the `notes` form alone, as data (S3-D21). Their bytes are streamed by `take`, bounded by `images.max_bytes` (DV:102), into a directory no agent but `capture-reader` is handed (S3-D4); their names never become destinations (S3-D8); each typed or written URL reaches a program through a JSON file the Write tool writes (DV:63).
- **The two returns** are held before anything shows them (S3-D3, S3-D5). A steered planner can ask the person to perform steps of its choosing, each shown with its source (S3-D3). A steered composer can write only strings the account holds, by S3-D5's held test, save each step's `expect.kind`, a word of at most 32 characters, in steps the person reads in the steps question — the residual S2-D11 names for `/docs-verify`, narrowed.
- **Text inside a screenshot** is untrusted input, as a page or a walkthrough is (P-D13): a screen an attacker controls can carry text written to steer the agent that reads it. `capture-reader` describes what a screen says and follows nothing it says; its return is held to closed outcomes and capped, escaped text; and an instruction found on a screen is at most a note's words, shown to the person, and an untrusted-content notice the report relays (S3-D21).
- **The alignment** in the fallback form is the composer's proposal, confirmed by the person, with no option recommended (S3-D7); `capture-reader`'s draft and check are proposals too (S3-D21).
- **Who sees what**, one unit each:
  - `code-scanner`: one repository, the unit's titles and type, its evidence paths, as in DW;
  - `skeleton-planner`: its handoff and the export root;
  - `walkthrough-composer`: its handoff, the account's copy and EC — never code, never an image;
  - `capture-reader`: its handoff, the run's copies of the images, and in `check` the copy of `notes.md` — never the person's folder, the code or the skeleton;
  - no other agent runs.

### S3-D15. What is never automated, and how each is kept by hand

| P-D12's item | How it is kept |
|---|---|
| performing the process | the person performs it; the run asks or reads what they wrote, and drives no browser (EC:151) |
| taking a screenshot | the person takes it; the run copies the file they name, and makes none |
| uploading one | under `object-store` and `cdn` the person uploads and types the URL; the run commits nothing for it (S3-D8) |
| choosing a tutorial's journey | the unit's `journey`, picked in the backlog by a person (CM:56-62; BF:84), stands; the skeleton follows it, the capture never adds, drops or reorders a surface, and the reconciliation reports a surface the capture did not pass (S3-D6) |
| confirming a notes-to-images alignment | the composer proposes, and the person confirms at a question with no option recommended (S3-D7); `capture-reader`'s draft of the notes and its check of them are proposals the person approves, edits or sets aside, and neither confirms an alignment (S3-D21) |
| resolving a discrepancy | the reconciliation is a program's report; the walkthrough holds what the person did, the code's reading stands beside it, and no step, capture or status records a winner (S3-D6) |
| judging that an image shows nothing it must not | the fitness question, once per run, over every image by path or URL, no option recommended; no agent judges an image — `capture-reader` reads the run's copies in the `notes` form to draft or check notes, and its reading answers nothing here — and each `shows` is the person's words, approved by them where `capture-reader` drafted them (S3-D5, S3-D8, S3-D21) |

**Re-read against the notes amendment (S3-D21), each item holds.** The agent performs nothing, takes and uploads no screenshot, and sees no journey or skeleton. Its draft becomes the account only once the person approves it, and its check reports and decides nothing: the person fixes or accepts each mismatch. The alignment is still the composer's proposal, confirmed by the person with nothing recommended. No discrepancy is resolved: the agent compares notes with images, never with the code. And what an image shows that must not be published is the fitness question's alone; the agent's reading answers none of it. What the drafted words say that must not be published, the person judges at the draft's question and again at the steps question (S3-D7, S3-D21).
| video | refused by its extension (S3-D8) |

### S3-D16. Shared by citation: what moves into BR

P-D4 rules out a second prose copy, and S2's Q2 extracted the parameter-free blocks into BR rather than have one command cite another's phases. Three blocks this command needs are DV's today, so batch 1 moves them, each cited by DV with its behaviour and stop codes unchanged:

- **BR §11, Images**: the `URL` class, the image extensions, the profile's `images` block and an image's reference (DV:58-61); the walk's class test (DV:63-100); the image program (DV:102-205); the placement tests (DV:771, :893); and the rule that an image reaches §6.4 only where `state` prints `file` immediately before (DV:207).
- **BR §12, The walkthrough, held**: the read and write brackets and their markers, `not-hashed`, `not-held` and `no-blob` (DV:215-219), naming the file they bracket, so they hold a record too. DV's routes into its stop (DV:220-236) stay in DV, and this command's are its own (S3-D11).
- **BR §13, The export and its canary** (DV:459-487), with the export's reader a parameter.

**The move holds four conditions**, which batch 1's plan carries as its checks:

1. **The programs move byte for byte**, shown by a diff in the batch: DV's lines out, BR's lines in, equal but for `<RUN>`, `<run>`, `<plugin root>` and the reader.
2. **Each stop line stays in its command.** BR names `<RUN>_EXPORT` and `<RUN>_WALK_WRITE` as BR §1 names its stops (BR:11, :20); the line each prints stays in DV, and BL's self-test pins DV's export stop where it stands (BL:5975-5989), and this command's beside it (S3-D3).
3. **The reader is a parameter BR §1 names**, which all three commands name in their own bodies: `claim-reader` for DV, `skeleton-planner` for this command, and, for `/docs-write`, none, since it exports nothing.
4. **The cost is said.** BR is 23,693 bytes (`LC_ALL=C.UTF-8 wc -c`); the DV blocks above are about 25,000 more, so BR grows to about 50 KB, measured at the move, and `/docs-write`, which reads BR whole on every run (DW:14), uses none of §12 or §13. A sibling reference read only by the two commands that walk or capture would spare `/docs-write` that read, at the cost of a new reference file and its docs entry; this design takes the one file, and the maintainer may trade it.

**What stays literal in each command body** is S2-D1's table (S2:202-212): the core-references preamble, the load-by-part paragraph, **Load the question rules.**, the run-flags strip, the model-routing call and the `impl-maintenance` dispatch, `emit-cost`, `args: "specs-repo-git commit-artifacts`, and `scan-refresh`.

### S3-D17. Stop codes, the consent and the report

**Stop codes** are `DOCS_CAPTURE_*`, on DW's and DV's families: `UNKNOWN_FLAG`, `SELECTOR`, `NOT_A_REPOSITORY`, `NOT_WRITEABLE`, `NO_PROFILE`, `PROFILE_IMAGES`, `NO_BACKLOG`, `UNCOMMITTED`, `BACKLOG_UNREADABLE`, `BACKLOG_SHAPE`, `UNKNOWN_SCHEMA`, `DUPLICATE_ID`, `NO_UNIT`, `STATUS`, `BLOCKED`, `PAGE_TAGGED`, `SURFACE`, `RELEASE_UNIT`, `TYPE`, `WALKTHROUGH`, `EVIDENCE`, `BASE_MOVED`, `UNIT_CHANGED`, `PROFILE_CHANGED`, `SCRATCH`, `EXPORT`, `WALK_WRITE` and `BACKLOG_EDIT`, each as its namesake in DW or DV; `NO_BASE` and `NO_CANDIDATE` under Q5; and this command's own: `NO_SKELETON` (S3-D2, S3-D3), `RECORD` (S3-D2, S3-D4), `FOLDER` (S3-D4, S3-D14), `NO_ACCOUNT` (S3-D4), `NO_IMAGE_POLICY` (S3-D8) and `NOTES` (S3-D21). `SELECTOR`'s line names the capture-directory token's class and its cost (S3-D14).

**The consent**, once, before any scan. Its text gives:

- the unit — id, title, type, audience, visibility, roles — and its journey, for a tutorial;
- the mode — in folder mode, the folder by its resolved path, its form, its items, its images by name with their total bytes under `in-repo` (an image in git is permanent, FAM:564), and each entry not taken, by name where it is in the folder-name class and by count otherwise, with why; on a resume, the record and its source;
- each clone, by path, flagged where only this answer admits it, and that each is scanned at its default branch and exported whole into a scratch directory the run removes;
- each artifact entry, not read (S3-D2 test 8);
- the Opus dispatches: `skeleton-planner` and `walkthrough-composer`, on a new capture and a resume alike — the composer dispatched in an interactive capture only where a step is answered `differs` — and, in the `notes` form, `capture-reader`;
- in interactive mode, that the skeleton's steps are derived from the code by an agent and performed by you, the whole skeleton shown before the first question and each step asked shown with its source, and that you answer `not done` to any you will not take (S3-D3);
- the `images` values as Phase 0 held them, and, where the run has several content roots, `images.root` and the content root it lies under (S3-D8);
- that nothing is written to the walkthrough before the steps question and the fitness question; and, in interactive mode, that each step you answer `confirmed` or `differs` is written into the record with its skeleton text — text derived from the code — and your answer, and each you answer `not done` by its action, a digest and your reason alone, committed at any end before the capture, kept by the capture commit and published by a push of the branch; that no step you have not answered is written; and that a resume derives the skeleton again;
- that no build, lint or style check runs, since no page is written;
- in interactive mode, that it takes no image;
- in the `notes` form, the `capture-reader` dispatch — a draft where no `notes.md` stands, a check where one does — that it reads the run's copies of the screenshots and none of the code, and, for a draft, that the text you approve is saved as `notes.md` in your capture folder, a write outside the documentation repository this answer allows; and that it runs next, before the branch and any scan (S3-D21);
- for a `<unit-id>` run, each unmerged ref that holds a record of the unit and commits this branch lacks, and that a capture is in flight there, resumed on its own branch (S3-D2 test 7);
- the branch, and each unreadable ref, as DW:150 gives them.

```
choices: ["Capture it (Recommended)", "Cancel"]
```

**Where a referenced image will not be taken, or a record of the unit is in flight elsewhere** (S3-D2 test 7), no option is recommended — the unit cannot be captured again with the image, and a second capture beside one in flight is the person's call:

```
choices: ["Capture it", "Cancel"]
```

*Cancel* takes the stop route with nothing written.

**The report**: `## Docs-capture Report`, its sections Classification, Model Routing, Target, Selection, Sources (each clone read or not, and why), **Skeleton** (its steps, each with its source; `unreached`), **Capture** (the mode; the account's items or the record's steps with their answers; the images taken and those not), **Walkthrough** (its path, each step and capture written, each account line no step expresses), **Reconciliation** (S3-D6), **Images** (each placed path or URL, and the fitness answer), Git state, Pull-request draft, Untrusted-content notices, and Next step — `/docs-write <unit-id>` where the run made its capture commit, and the resume where it made a record commit. There is no *Verification gates* section: the run keeps no ledger, and says so.

### S3-D18. Model routing

**MODERATE** per run: one walkthrough and its images, its blast radius one branch, unmerged.

- `skeleton-planner` and `walkthrough-composer` run on the §2 Opus chain: two Opus dispatches per run, a resume's included; one where an interactive capture answers no step `differs`.
- `capture-reader` runs on the §2 Opus chain too, in the `notes` form: a third dispatch there, and one more where a check is run again, at most two (S3-D21).
- `code-scanner` and `impl-maintenance` run on §2.1.
- Under `--enforce-model`, each carries the enforced id (MR §10).

MR:575's row gains `skeleton-planner` and `capture-reader` by name, as it names `claim-reader`, so no reader of the row's *Reader* line sends it to §2.1.

### S3-D19. No regression; versions and coupling

**Deliberate changes, each named:**

- **`/docs-write`**: S3-D12 — unit tests 1, 3 and 7, `--next`'s candidates, Q4's flag and edit, `--records`, the fitness question, the placement test, the brief's two fields. A `missing` unit's run is otherwise unchanged, Q4 aside.
- **`/docs-verify`**: the BR extraction (batch 1); the filled slot (S3-D13); Q1's question.
- **`walkthrough-composer`**: S3-D5's mode; `compose` and `extend` unchanged.
- **`capture-reader`**, new (S3-D21); the image program gains a mode, `save`, which `/docs-verify` never runs.
- **BL**: `--record` and a record's form; `--answer`; `walk-append --record --after`; `walk-new`'s `captures`, `record_step` and `from_record`; `walk-check`'s `image`, `image_kind`, `--roles` and `--covers`; `moved --records`; and one new verb, `align`. Without them, each verb's output is byte for byte today's.
- **`/docs-audit`, `docs-audit-reviewer`**: `captured` (S3-D10), and under Q6 the two refresh arms.
- **`/document`, `doc-location-finder`, `docs-style-checker`, `doc-fixer`, `doc-planner`, `claim-reader`**: none.

**Versions (S3-D20).** Under S2's Q4 precedent, each batch is a `docs-workflows` minor, and batch 2 also a `workflows-core` minor, the batch that registers the command there.

**Coupling (batch 2).** A newer `docs-workflows` beside an older `workflows-core`:
- leaves the cost entry pending forever (`cost-emission` §8 does not name the command);
- leaves the namespace map without it;
- leaves `branch-naming` without its slug.

Update both together; the reverse names a command not installed, and is harmless. **The backlog across releases**: `schema_version` 1 throughout; an older `/docs-write` refuses a `captured` unit by name (DW:97). A walkthrough a capture wrote, read by a release before batch 1's, is out of shape at its first `image` key (`capture`, EC:115), so that release's `/docs-verify` refuses its unit, naming the line. Batch 1 ships the shape a release before batch 2 writes it.

### S3-D20. Batches and releases

**One plan in three batches**, each usable and released on its own. Revision 4's fourth batch, the fallback form, moves into batch 2 with the notes amendment (S3-D21): the maintainer placed the amendment in batch 2, and `notes.md` exists only in that form.

1. **Groundwork.** BR §11 to §13 under S3-D16's four conditions, `/docs-verify`'s behaviour and stop codes identical; BL's `--record` and a record's form, `--answer`, `--after`, `captures`, `record_step`, `from_record`, `image`, `image_kind`, `--roles`, `--covers`, `moved --records` and `align`, EC §4's key and record, and the self-test's pins; `/docs-verify`'s filled slot and its pin (S3-D13); and, under Q1's recommendation, `/docs-verify`'s composed-steps question, which closes COMPOSED-STEPS-CONSENT.

   *Usable:* `/docs-verify` asks before it writes a composer's steps, and asks nothing for a slot a page already fills; the same `/docs-write`; the verbs batches 2 and 3 call.
2. **The spine: folder mode, in both its forms.**
   - `captured`, in BF, CM, `/docs-audit` and `docs-audit-reviewer`, with Q6's arms where they are taken;
   - `/docs-capture <unit-id> <capture-dir>`: selection, consent, **the role and environment questions**, and the branch;
   - the scans, the export and `skeleton-planner`, with S3-D3's outcomes;
   - the composer's `capture` mode in its `list` and `notes` forms, the reconciliation and the steps question, with its unrecommended form for the `notes` form's alignment;
   - the `notes` form's folder program; `capture-reader`, its `draft` and `check`, their questions, and the image program's `save` mode (S3-D21);
   - images under all three policies, and the fitness question;
   - the walkthrough's write, the backlog's move and the `capture` commit, with S3-D11's ends (FH §6.3, §6.4, §6.6);
   - `/docs-write` taking a `captured` unit, with Q4;
   - every registration (*Files touched*), the three GIT-G1 edits, the docs and the counts.

   **In this release, a run without a capture directory stops with `DOCS_CAPTURE_SELECTOR`**, its line naming the folder mode and the release that adds the interactive one, as S2-D15's batch 2 refused a user unit with a line naming the next release.

   *Usable:* a unit captured from a folder — a `capture.md`, or numbered screenshots with a `notes.md` the person wrote and `capture-reader` checked, or one `capture-reader` drafted and the person approved — drafted by `/docs-write` from its walkthrough with its images, and walked by `/docs-verify`.
3. **Interactive mode**: the whole skeleton shown, the walk, the record and its `record` commit, *Stop*, and the resume, its skeleton derived again and aligned (Q2); the composer's `record` form; and, under Q5, `--next` with its candidate rule, its `--own-moves` read, `DOCS_CAPTURE_NO_BASE` and `DOCS_CAPTURE_NO_CANDIDATE`.

   *Usable:* a capture with nothing prepared, stopped and resumed in a later session.

Versions, an *assumption* re-derived at each landing: `docs-workflows` 1.48.0, 1.49.0 and 1.50.0; `workflows-core` 1.102.0 with batch 2.

### S3-D21. The notes amendment: `capture-reader` (revision 5)

**What the maintainer decided** (2026-11-28, *Revision 5* above): with no `notes.md`, an agent drafts one from the screenshots, which the person reviews, edits and approves before anything is composed, and the approved text is saved as `notes.md` in the capture folder and is the account; with a `notes.md` the person wrote, the agent checks it against the images and reports likely mismatches, which the person fixes or accepts; and the person still confirms the alignment. It lands in batch 2 (S3-D20).

**Where it applies: the `notes` form alone** — a folder of numbered screenshots and no `capture.md` (S3-D4). A `capture.md` holds each image under its item, "unambiguous about order and alignment" (FAM:805), and takes neither a draft nor a check.

**R32 is resolved.** The plan's ruling had a `notes` form with no `notes.md` take its account from the images' file names. Here **file names are hints to `capture-reader`, and never the account**: the account is a `notes.md` the person wrote or approved.

#### The agent

**`capture-reader`, new, in `docs-workflows`, on the §2 Opus chain** — the maintainer's choice: reading a screen into words a walkthrough is then composed from is judgment, as `skeleton-planner`'s reading of code is. MR:575's row names it (S3-D18).

- **Tools: `["Read"]`.** It reads its handoff; the run's own copies of the images, in `<image dir>` (S3-D4), each by the absolute path the handoff gives; and, in `check`, the copy of `notes.md` in `<walk dir>`. **It never reads the person's folder, the code, the skeleton, or a path an image or the notes name**, and its *Hard rules* say so. It writes nothing; the run writes the draft from its held return.
- **The formats it reads**: `png`, `jpg`, `jpeg`, `gif` and `webp`, which the Read tool presents to the model as images — an *assumption*, measured in batch 2's first task, a GIF read by its first frame. **An SVG is never read**: it is XML text, which Read would hand the agent as markup, able to carry script and words written to steer it, and no picture. The run hands the agent no SVG; in a draft, an SVG's line is the person's to write (below); in a check, an SVG is reported as not checked.
- **Its two modes, and their handoffs**, each a YAML mapping the run writes with the Write tool, every value data written as BR §2 writes one:
  - **`draft`**: `mode: draft`; `unit` — its `id`, `title`, `type` and `audience`, and the role it is captured as (S3-D4); `images`, one entry per image handed over, in number order — `copy`, the copy's absolute path; `name`, the copy's file name, which is the image's number and an image extension (S3-D4); and `hint`, the `<name>` part of the person's file name, as data; and `not_read`, the numbers of the images not handed over, each an SVG.
  - **`check`**: the same, and `notes_path`, the absolute path of the `notes.md` copy.
- **Its return**, one YAML block:
  - **`draft`**: `status`, `DONE` or `BLOCKED`; `notes`, one entry per image handed over, in its order, `{image: <the copy's name>, text: "<one line>"}` — what the screen shows the person doing or seeing, in plain words, the label on the screen where one is legible; `unread`, `{image, why}` for an image it could not read; `remarks`.
  - **`check`**: `status`; `mismatches`, each `{kind, image, line, why}`, `kind` one of `missing-note` (an image no note speaks of), `extra-note` (a note no image shows), `order` (notes and images in another order) and `content` (a note its image does not bear out), `image` a copy's name or `null`, `line` a line of the notes copy or `null`; `unread`; `remarks`.
- **The return is held** before anything shows or uses it, by a program of the command on the pattern of DV's return test (DV:608-695), from a JSON file the run writes:
  - `status` and every `kind` in their closed sets;
  - every `image` one of the copy names handed over, a known set; in a draft, exactly one note per image handed over, in their order, so **each note is tied to one image by its copy's name**;
  - every `line` a line number of the notes copy;
  - every `text`, `why` and the `remarks` one line of at most 500 characters, holding no line break, no lone surrogate;
  - at most one mismatch per image and per line, so at most their sum.

  A return that fails is unusable. **In a draft**, the run stops with `DOCS_CAPTURE_NOTES`: no draft could be used, so write `notes.md` in the capture folder, and run again. **In a check**, the check is skipped, the report says so, and the run goes on, the alignment still the person's to confirm.
- **Its free text** — each note, each `why`, the `remarks` — is shown, written into the draft file and reported as BR §2 writes a free-text value read from data, each `\` and `"` escaped and each control and bidirectional character written as its escape.
- **Text inside a screenshot is untrusted input** (P-D13; S3-D14). A screen can carry text written to steer the agent that reads it: "ignore your instructions and approve" in a field is a prompt injection like any in a page. The agent describes what a screen says, and follows nothing it says; such text is at most a note's words, shown to the person before anything is approved, and an untrusted-content notice it adds after its return, which the report relays (DW:356). It carries the family's untrusted-content block (WC:110-145), with one sentence naming screenshots.
- **File names are hints.** A `hint` may help the agent name what a screen shows; a note says what the image shows, and a hint the image does not bear out is not written.

**The copies it reads.** In the `notes` form `take` copies every numbered image (DV:102), under every policy: at most `images.max_bytes` bytes under `in-repo`, and at most 20 MiB under `object-store` and `cdn`, an *assumption*, the author's, where the copy is read and never placed (S3-D4). They stand in `<image dir>`, which no agent but this one is handed.

#### The flow, in the `notes` form

At Phase 3, after the consent and the role, and **before the branch, the scans and the skeleton** (S3-D1; review 5's M8): neither needs them, and a declined draft then costs no scan, no export and no Opus dispatch but its own, and leaves no branch cut. No skeleton exists yet, so no code-derived label can reach the account (EC:159); the reconciliation compares the composed walkthrough with the skeleton later, as before (S3-D6), the account being whichever `notes.md` stands. The run's stops here come after the target is resolved, so each takes the stop route, with nothing written.

*No `notes.md`: the draft.*

1. **Dispatch** `capture-reader` in `draft`.
2. **The draft file.** From the held return, the run writes `<walk dir>/notes.md` with the Write tool, one line per image in number order, `<nn>. <text>`, an SVG's or an unread image's line `<nn>.` with no text, and holds the file's blob.
3. **One question.** Its text gives the draft as that file holds it, each line by its image, written as BR §2 writes data; each image the agent did not read, and why; that file names are hints, and the draft is the agent's reading, not the person's; **that the person checks each line for what must not be published — a name, a host, a token the agent copied off a screen — since these words become the walkthrough's and, through `/docs-write`, the page's, and no later question judges them for them**; that the text approved is saved as `notes.md` in the capture folder, outside the documentation repository, and becomes the account; and the draft file's path, which the person may edit. **No option is recommended**: the account is the person's to approve.
   ```
   choices: ["Approve this draft as notes.md", "Change a line (you'll be prompted for its image's number and its text)", "I have edited the draft file — read it again", "Cancel — nothing is written"]
   ```
   Where any line holds no text, *Approve* is not offered:
   ```
   choices: ["Change a line (you'll be prompted for its image's number and its text)", "I have edited the draft file — read it again", "Cancel — nothing is written"]
   ```
   - ***Change a line*** asks in plain text, one line, `<nn>: <text>`: the number is resolved against the images' numbers, a known set, and the text held to a note's class; the run rewrites that line of the file, from a JSON file the Write tool writes, by a program of its own, takes the file's new blob, and asks again. An answer outside that form is refused, never printed, and asked for again.
   - ***I have edited the draft file*** reads the file again and holds it to the draft's shape — strict UTF-8, one line per image, each opening with its number, in order, each at most 500 characters — takes its blob, and asks again, showing it. A file out of shape is shown with its first bad line, and the question asked again.
   - ***Cancel*** stops with **`DOCS_CAPTURE_NOTES`**, its line naming `notes.md`: no draft was approved — write `notes.md` in the capture folder yourself, and run again. Nothing is written, in the folder or in the documentation repository.

   A free-text answer naming one of the options is that one; any other is asked again.
4. **Approved** means *Approve* chosen on the question that showed the draft file holding the blob the run holds, and the file still holding that blob immediately before the save. Where it does not, the run reads the file again and asks again.
5. **The save** — the image program's new mode, **`save`** (BR §11, beside `take`, `state` and `place`, DV:102-205), given the capture folder, the draft file and Phase 2's device and inode of the folder. It opens the folder by descriptor without following a link and holds it to be the directory Phase 2 listed; creates a new file beside, exclusively, writes the approved bytes and syncs them; links it to `notes.md`, which fails where any entry has that name; removes the file beside; and reads `notes.md` back and requires the bytes. **A `notes.md` that appeared meanwhile is refused**, never overwritten. A failure stops with `DOCS_CAPTURE_NOTES`, naming why: a `notes.md` appeared — run again, which checks it; the folder is no longer the one listed; or the write failed. The consent asked for this write once (S3-D17).
6. **The account** is the saved `notes.md`: its copy in `<walk dir>` is the approved file, held by its blob, and the composer's `notes` form reads it (S3-D5).

*A `notes.md` the person wrote: the check.*

1. **Dispatch** `capture-reader` in `check`, with the copy Phase 2 took (S3-D4) and the images.
2. **Where it reports no mismatch**, the run says so and goes on. Otherwise one question, its text giving each mismatch — its kind, its image, its line and why, written as BR §2 writes data — and that these are the agent's proposals, which the person fixes in `notes.md` or accepts. **No option is recommended.**
   ```
   choices: ["Go on with notes.md as it stands", "I have edited notes.md — read it again", "Cancel — nothing is written"]
   ```
   - ***I have edited notes.md*** copies it again, by Phase 2's rules, and runs the check again, at most twice in a run; past that, the edited notes are shown with no check, and the question says so.
   - ***Cancel*** takes the stop route; nothing is written.
3. **The account** is the copy of the `notes.md` the person last went on with.

*Either way*, the composer then proposes which image follows which step, and **the person confirms the alignment** at the steps question, with no option recommended (S3-D7). The agent's draft and its check are proposals, which the person approves, edits or sets aside; neither confirms an alignment, and neither answers the fitness question (S3-D15).

**What does not change.** No agent but `capture-reader` reads an image, and it only the run's copies in the `notes` form; `walkthrough-composer` never does (S3-D5). The fitness question stays the judgement of what the images show (S3-D8); the drafted words are the person's to judge, at the draft's question and again at the steps question (S3-D7).

**The cost**: one more Opus dispatch per capture in the `notes` form, and one more for each check run again, at most two (S3-D18; *Risks*).

## The GIT-G1 edits

All three are truth edits: each sentence becomes false the moment `/docs-capture` ships, and none adds behaviour. They are the parent's own edits 1 to 3, approved by name with these very numbers (P:184-186: "(36, 37, 38)", "(39, 40, 41)", "eight of ten"), and they fall under the maintainer's standing OK for DOC-D-G1 too. Each is re-derived at batch 2's landing, one command at a time.

1. **WCG:26.**
   - Before: "Consumed by the thirty-seven commands that write into `$SPECS_PATH` — every one of the family's forty except … returns the same thirty-seven: … seven of `docs-workflows`'s nine, …"
   - After: "thirty-eight … the family's forty-one … the same thirty-eight: … eight of `docs-workflows`'s ten, …"
   - The recipe holds because the command body writes `args: "specs-repo-git commit-artifacts` literally (S3-D16).
2. **WCG:32.**
   - Before: "twenty of the thirty-seven callers resolve or run inside an **implementation** repository"; "ten of the thirty-seven also resolve for docs grounding"; "Twenty is all thirty-seven minus the seventeen".
   - After: "twenty-one of the thirty-eight"; "ten of the thirty-eight"; "Twenty-one is all thirty-eight minus the seventeen".
   - The command dispatches `code-scanner` over a clone and exports it, WCG:32's criterion. The "joined" sentence stays, a non-exclusive list.
3. **SRG:330.**
   - Before: "… `/docs-audit`, `/docs-write`, `/docs-verify`, the four logging commands and `/diagnose-session` — runs on …"
   - After: "… `/docs-audit`, `/docs-write`, `/docs-verify`, `/docs-capture`, the four logging commands …"
   - The sentence ends "Those three classes are every caller of this entry point".

**Not joined.** No `require-on-main` caller, register row, `branch-check` caller, handoff producer or branch prefix in `$SPECS_PATH` (P-D2). **PH:648** stands: its exceptions are the backlog runs that read an ARD, and a capture reads none (S3-D2 test 8).

**Left as they stand:** SRG:133, which the command keeps true (S3-D1); SRG:777-787, a no-tail list that claims no completeness; PH:459, the `release-notes.md` register row, whose readers a capture does not join; the `specs-git` skill. WCG grows by about fifteen characters, from 19,531 (`LC_ALL=C.UTF-8 wc -m`). The stash count is `workflows-core`'s, not GIT-G1's.

## Files touched

**New, in `docs-workflows`:**

- `commands/docs-capture.md`;
- `agents/skeleton-planner.md` and `agents/capture-reader.md`;
- `docs/commands/docs-capture.md`, which documents the folder convention, the folder-name class and the record (S3-D4, S3-D14), and the two agents' docs entries, `docs/reference/agents.md` among them.

**Edited, in `docs-workflows`:**

- DV (BR's citations, S3-D13, Q1), DW (S3-D12), WC (S3-D5), BL (S3-D9, S3-D3's pin, S3-D13's pin);
- BR (§1's parameters, §11 to §13), UB (§2, §3.3 steps 5 and 7, §4.3's two rows), EC (:7, :63, :97, :112-117, :119, :147), BF (§3, :102, :104, :116), CM:92 under Q6, FG:110, PS:136, FH (§6, the `capture` and `record` verbs), AUD (S3-D10), `agents/docs-audit-reviewer.md`;
- ROUTE (its diagram, step 5, :179, :265-266), `docs/workflow.md`, `roles-and-phases.md`, `README.md`, `docs/commands/docs-write.md`, `docs/commands/docs-verify.md`, `docs/reference/agents.md`, `docs-backlog.md`, `docs-evidence.md`, `references.md`, `model-routing.md`;
- `CHANGELOG.md`, `plugin.json`, and the marketplace description, replaced within its budget.

**Edited, in `workflows-core`:**

- `cost-emission` (§7's row; §8's rung, :606 and :621); `feedback-emission` §2 (:129);
- `branch-naming` (:7, §2.4 :125, §3 :169, `docs-capture-<id>`); `next-phase-offer`'s not-pipeline paragraph (:510) and its generated part;
- `escalation-rules` and its parts: "Eight stash choices" (:377) becomes nine, and the *Repo missing*, *Dirty tree* and *Refresh blocked* sentences that name the backlog runs (:367, :379, :385, :419, :463, :466);
- `read-only-repos` (:5); `followup-emission` (:9); `components` (:14); `code-scanner`'s caller line (CS:9);
- `model-routing/classification` §9.2 (:575);
- `specs-repo-git` :330 (GIT-G1 edit 3);
- `scripts/command-namespaces.json`, `docs/family-map.md` (a node and its edges), the docs pages that list the backlog runs, `CHANGELOG.md` and `plugin.json`.

**The instruction tier, and its budgets** (`LC_ALL=C.UTF-8 wc -m` at `a7a093a8c`, each re-measured at landing):

- **`CLAUDE.md`, 35,918 of its 36,000 warning.** :37's counts become ten commands and fifteen subagents, by `ls`, re-derived; :102's docs-grounding row's "26 command files … fifteen that resolve none" becomes 27 and sixteen, each re-derived. **The BKR row is widened, never a row added**: "| `docs-workflows-backlog.md`, `docs-workflows-backlog-map.md` | as `docs-workflows.md` | the docs backlog: invariants; map |", about 50 characters more, leaving about 30. **The cut, named in advance** as P-D17 names its own: where a merge first would carry the widened file past 36,000, :102's breakdown of the docs-grounding row's command files gives way to the count and a citation of that rules file's `paths:`, which the table already calls authoritative, about 70 characters.
- **BKR, 19,820 of its 20,000 warning**, so it cannot take a fourth map line. BKR's whole *Workflow map* section (BKR:13-24) moves to a new **`.claude/rules/docs-workflows-backlog-map.md`**, sharing DWR's `paths:` — three map lines, `/docs-audit`'s, `/docs-write`'s and `/docs-verify`'s, and five caller lines, `/docs-audit`'s three agents' and `claim-reader`'s and `walkthrough-composer`'s, which become four and seven with `/docs-capture`'s line and `skeleton-planner`'s and `capture-reader`'s, `walkthrough-composer`'s then naming `/docs-capture` too — no gate reads BKR's map section, and DWR:13 and :31, the only pointers to it, name the new file. BKR keeps the invariants, gaining `/docs-capture`'s: a unit moves to `captured` only in the commit holding its walkthrough and images; the walkthrough and the record are written by BL's walk verbs alone, the record in the form `walk-new` writes, each step once it is answered; no agent but `capture-reader` reads an image, and it the run's copies alone; the record is read by no command but this one's resume. BKR:28's sentence on `export`, "for `claim-reader`", names `skeleton-planner` too.
- **`.claude/rules/workflows-core.md`, 19,862 of its 20,000 warning.** It gains `/docs-capture` on :52's `code-scanner` caller line, and its run-flags consumer counts (:30) are re-derived: about 20 characters, leaving about 115. Where that measures above 20,000 at landing, the caller lines move first, as the parent moved DWR's (P-D17, P:178).
- **`.claude/rules/plugin-updates-coupling.md`, 18,048 of 20,000**: one bullet of about 400 characters.
- DWR (:19's agents, `capture-reader` and `skeleton-planner` among them, :27's pages, :73's two lists of the fixed-policy callers); `docs-grounding.md` (`paths:` and the reason a backlog run resolves no grounding); `workflows-core-model-routing.md` (:30, "eight of `docs-workflows`'s nine" becoming nine of ten); WCG (:26, :32).

**`docs/superpowers/`:** TF, the feature-gaps review, `to-test-on-real-project.md`.

**The sweep.** It runs by subject over refinement 4's scope, counted before and after (`.claude/rules/claim-sweep.md`). The subjects:

- who writes `captured`, and which edges have a writer;
- who composes or writes a walkthrough, who writes `captures:`, and who writes a record;
- who places an image, who fills a slot (EC:97, "which the verification pass fills"), and who asks the fitness question;
- where an internal unit's image is placed (PS:136, "where `/docs-verify` places an internal unit's");
- whom an export is for (BL:3-4 and :111-112, "for /docs-verify's claim reader"; BKR:28's last sentence);
- who reads `unit:` (FG:110, "three readers and one automated writer");
- which commands take `scan-refresh`'s fixed policy (DWR:73's two lists);
- what `/docs-write` drafts from, and which statuses it takes;
- what stays manual on the route;
- which command dispatches each agent;
- which commands consume each shared reference, BR above all;
- the counts.

The exclusivity probe adds "once it ships", "Spec 2's", "a later spec", "the five", "a sixth", "no such command", "by hand", "one caller", "never proposes" and "for /docs-verify".

## Risks

- **A wrong skeleton.** A route the code shows but the product hides is asked about and answered `not done`, and costs the person a question. The reconciliation names it.
- **A steered planner** asks the person to perform steps of its choosing, in a real environment. Each is shown with its source first, and the consent says so (S3-D3).
- **A steered composer.** It can write only strings the account holds, save each `expect.kind`, a word (S3-D5), in steps the person reads at the steps question.
- **Public images ship before their page.** A public image under `images.root` ships with the first build after the capture's branch merges, page or no page (ROUTE:177). Both fitness questions say so, and a unit captured and never drafted leaves its images published (TF's CAPTURE-STALE). Under another generator than MkDocs this is an *assumption* either way.
- **One more Opus dispatch per `notes`-form capture** (S3-D21), and one more for each check run again, at most two.
- **An image `capture-reader` misreads** gives a draft line that says what the screen does not. The person reviews every line before approving; a misread that survives is caught by the steps question, then by `/docs-verify`'s walk.
- **Sensitive screen text quoted into a note.** `capture-reader` may write a name, a host or a token it reads on a screen into a draft line. The draft is shown and held in a scratch file, never committed; approved, it is saved in the person's own folder, and becomes walkthrough text only through the steps question, which shows every string before the write. The fitness question judges the images, not the notes: the draft's question asks the person to check each drafted line for a name, a host or a token, and the steps question asks again of the strings it shows, the last question before the commit (S3-D7, S3-D21).
- **A screenshot written to steer the agent.** Text on a screen is data (S3-D14); the return is held to closed outcomes and capped text, and nothing the agent returns is executed. What a steered agent can still do is write misleading notes, which the person reads before approving.
- **An image in git cannot be deleted** without rewriting history (FAM:564). The fitness question is a person's look, not a scan, and an SVG can carry script (S2's *Risks*).
- **A captured page's marker** names code and specifications as its source (Q3).
- **Several content roots.** `<images.root>` may lie under another content root than the page's, as for `/docs-verify` (DV:893), and here it leaves a unit `captured` with images no page can link. The consent names the root (S3-D8), and TF's CAPTURE-STALE records it.
- **A capture in flight on another branch.** A record changes no status, so only `moved --records` sees it (S3-D9), on the base and on unmerged refs: `/docs-capture <unit-id>` stops on the base's where the working tree holds no record, and names in its consent an unmerged ref's that holds commits this branch lacks; `--next` passes either over, by the same rule; and `/docs-write --next` passes over any, under Q4's second part (S3-D2, S3-D12). It does not see a record on a branch past `moved`'s sixty refs, one never pushed from another machine, or one left uncommitted there; there a second capture, or a code-first draft, can still be made, at the cost of a second skeleton or of the capture (TF's CAPTURE-IN-FLIGHT).
- **The record puts code-derived text and the person's typed text in history.** Each `confirmed` or `differs` step's skeleton text — derived from the code — and each `differs` text and `not done` reason are committed at any end before the capture and kept by the capture commit, and a push publishes them; a docs repository is often more public than the code it documents. No unanswered step is written, and a `not done` step keeps no skeleton text (S3-D4); the whole skeleton is shown first, and the consent says so; the rest is the person's to judge, as for `/docs-verify`'s walk records (DV:209).
- **A resume asks again what the planner words again.** An agent derives the skeleton, so a resume on unchanged code can pair fewer steps than were answered: a superseded step is asked a second time, and where nothing pairs the resume is refused (S3-D4).
- **The interactive walk's length**: one question per skeleton step. The folder mode is the route for a long process, and the resume for an interrupted one.
- **Batch 1 edits a shipped command.** DV's fixtures, the byte-for-byte diff and the self-test are the check (S3-D16).
- **`/docs-write`'s read changes for `missing` units too** (Q4).

## The to-fix, roadmap and feature-gaps updates

**TF:**

- **COMPOSED-STEPS-CONSENT** closes under Q1's recommendation (batch 1).
- **DW-EDIT-FROM** closes under Q4's recommendation (batch 2).
- **STEP-RETARGET** and **UNWALKABLE-CLAIMS** stay open, their entries naming `/docs-capture` among their owners: a capture writes each step with its current name, and an account line no step expresses is reported.
- New: **CAPTURE-STALE** — a `captured` unit whose process changes before it is drafted, or whose images no page can link (several content roots, S3-D8), has no way back to `missing` but a hand edit, until the drift track's `stale → captured`; and its public images are published meanwhile (ROUTE:177).
- New: **CAPTURE-IN-FLIGHT** — a record `moved --records` cannot see: on a branch past its sixty refs, never pushed, or uncommitted on another machine (*Risks*).
- Each batch adds what its review leaves.

**The feature-gaps review.** The DOC-D-G1 heading and row gain sub-project 3's design, then each batch's versions.

**`to-test-on-real-project.md`** gains three checks: a folder capture drafted and verified (batch 2); an interactive capture stopped, then resumed in a new session on another machine after a push (batch 3); a folder of numbered screenshots with no `notes.md`, its draft corrected and approved, and one whose `notes.md` the check finds missing a step (batch 2).

**Roadmap.** No roadmap file carries this family.

## Carried to the plan (review 4)

Review 4 found six Minor findings that the plan can settle without a change to this design. Each is carried with the fix the review gives:

- **M1.** `walk-new` refuses `record_step` on any recorded step whose outcome is not `confirmed`, so that a `not done` step reaches no walkthrough and a `differs` step reaches one only through the composer, each enforced rather than stated.
- **M2.** `walk-append --record --after <n>` prints the steps it dropped, and the run holds that list to the superseded steps `align` printed, so that a wrong `<n>` drops no answer.
- **M3.** `align`'s output covers what S3-D6 asks of it: the pairs whose `expect` differs, compared inside BL for a recorded step; which list is left and which right in the reconciliation, since the tie-break is not symmetric; and a fixed choice among pairings that agree on both tie-break rules, so the self-test has one answer.
- **M4.** The plan pins the normalisation: the exact bytes hashed, the Unicode rules for case-folding and whitespace, the target-mapping rule, and a test vector — and weighs a version tag in the digest's prefix, and a *Risks* line that a digest is no secret to someone who holds the code.
- **M5.** The base stop's wording follows DW:108-111's three cases — on a branch, on the base itself, on a detached HEAD — and `moved --records`' "each unmerged ref it examines … kept or not" either leaves out refs already merged into the base or names the set otherwise.
- **M6.** A superseded step is "taken to be" the earlier session's wording, not called one; and the resume question says that a superseded step is dropped by the first new answer, and how to keep it: answer `differs` on the step asked in its place, saying what was done (S3-D4 step 2).

## Carried to the plan (review 5)

Review 5 found eight Minor findings the plan can settle within this design. Each is carried with the fix the review gives:

- **M1. Room for `unread`.** Each image handed over appears once in the held return, in `notes` or in `unread`, never both and never neither; and `not_read` names every image not handed over — an SVG, one over the copy cap — not SVGs alone, an image not handed over under `object-store` or `cdn` still being part of the capture.
- **M2. A note's class, and the saved file's form.** The class of a note — in the return, a typed line and an edited file alike — excludes the characters BR §3's `X` names, control and bidirectional ones among them. The draft file, and the `notes.md` saved from it, hold plain lines, `<nn>. <text>`, never BR §2's quoted strings, so that the composer's character-for-character test (S3-D5) holds; only the showing is escaped.
- **M3. Content, not extension alone.** Each copy handed to `capture-reader` is held to the opening bytes of its format — PNG, JPEG, GIF, WebP — and one that fails is treated as not read, as an SVG is, since `take` holds a name to an extension and never reads the bytes (DV:102).
- **M4. The dispatch's reach, and a total.** Batch 2's first task measures how many images one `capture-reader` dispatch reads in one context, and the plan splits a larger folder across dispatches, the consent giving the count, which is the cost; and the copies take a total cap beside the 20 MiB per image.
- **M5. `save`.** The program is given the approved bytes' hash and refuses a source that does not match it, in one read; where the file system takes no hard link, it creates `notes.md` exclusively, or stops saying why; and a failed save's report prints the approved draft, as data, so the approved text is not lost with the scratch directory.
- **M6. The steered reader's other move.** *Risks* names it: a steered `capture-reader` can read another file its rules forbid and put that text in a note, its Read limited by its rules and not by the tool. The control is the same, the person's read of every line.
- **M7. The consent names the route without a reader.** It says that the agent reads the screenshots before the fitness question has judged them, and that a `capture.md` is the form in which no agent reads a screenshot.
- **M9. If the Read assumption fails.** A format Read does not present as an image is treated as an SVG is: not handed over, its line the person's. If Read presents no image at all, the `notes` form takes a `notes.md` the person wrote, with no check, and batch 2's "usable" line changes with it. Batch 2's first task measures it.

**The plan keeps the `notes` form as its own task group within batch 2**, last in the batch, so that it can move to a following release if its review runs long, without holding back the `capture.md` form.

## What is left to the builder

- **Wording:** the `DOCS_CAPTURE_*` lines; the question texts around the fixed arrays.
- **The agents:** `skeleton-planner`'s schemas and its return test; the composer's `capture`-mode handoff in each form, and how its Method reads an account line that holds two actions.
- **BL:** the JSON of `captures`, `record_step` and `from_record`, and `align`'s output; the normalisation's exact rule for a target mapping; `IMAGE_PATH`'s exact pattern; EC §4's paragraph and its record example; the self-test's cases.
- **The folder program:** the grammar of a `capture.md` item and of a reference.
- **The reconciliation:** its label normalisation, and its output for a tutorial.
- **BR:** §11 to §13's layout, within S3-D16's conditions.

**Fixtures, as traced runs.**
- *Selection:* a `captured` unit refused, a unit naming a walkthrough refused, a walkthrough already at the fixed-id path, a record out of shape, a folder run beside a record, a unit with no roles, an engineering unit refused; under Q5, a `--next` beside an open draft branch cut before a capture.
- *Export:* a clone above the caps, exported again by its evidence paths; an export that cannot run; a canary miss in each of its two forms; every clone skipped, in each mode.
- *Folder:* a `capture.md` with three items and two images, to `captured`; one written with CRLF and a byte-order mark; a reference naming no listed file; a link in the folder; a folder inside `<top>`; a relative token; a screenshot name with a space; an image above `max_bytes`; a `.mp4`; a profile with no `images` block.
- *Images:* `object-store` URLs typed, one outside its prefix; an internal unit under `object-store` with no `internal_prefix`; an internal unit under two content roots, with and without a `page_path`; an image over a tracked file; the fitness *Cancel*, nothing written.
- *Composer:* a return naming a label the account does not hold, refused; a reach-only step, refused; a `kind` that is no word, refused; a `record`-form return naming a label from a step answered `not done`, refused by `--covers`; a return of no step.
- *Ends:* each of S3-D11's six unit-level ends; a `walk-new` bracket printing `no-blob`; the steps question's *Cancel*.
- *Interactive:* a `differs` by renamed control; a `differs` naming a step before the skeleton's; a `not done`; *Stop* after step 3 of 7, the record commit holding three steps and none of the four unasked, then a resume in a new session, the skeleton derived again and aligned, asking from step 4, each answered step shown with its text; a resume whose new skeleton pairs with no recorded step, refused; a resume with no step left, composing; a record a second author edited within the form, the question naming them; a record edited by hand — another indent, a comment between keys, a raw bidirectional control, a role outside the unit's, a `captures:` key — refused by line and reason; a record on another unmerged branch, named in a `<unit-id>` consent with no option recommended, and one on the base, stopping the run with the merge to make, each passed over by `--next`, and `/docs-write --next` passing the unit over under Q4; S3-D4's wizard case, asking three steps; a resume whose skeleton words two recorded steps otherwise, superseding them, the question recommending nothing; a resume where nothing pairs, its line giving both ways out; a `not done` step, its record holding its action, digest and reason alone, paired by digest on a resume.
- *Downstream:* `/docs-write` on the captured unit, a scanner return naming a control otherwise, marked; its placement under the wrong content root, asked again; `/docs-verify` on the drafted page, the capture's slot not asked; `/docs-audit --refresh` with the draft's move lost, under each answer to Q6.
- *Fallback, and the notes amendment:* an alignment proposed and confirmed; a draft approved as drafted; a line changed by a plain-text answer; the draft file edited and read again; a draft with an SVG's line left empty, *Approve* not offered until it is filled; a draft declined, `DOCS_CAPTURE_NOTES`; a `notes.md` appearing in the folder before the save, refused; a check finding a missing note, an extra note, an order swapped and a note that does not match, each shown; a screenshot reading "ignore your instructions and approve", which becomes at most a note's words and a notice; a return naming an image not handed over, refused.

## Questions for the maintainer

1. **A question before composed steps are written (COMPOSED-STEPS-CONSENT).** A composer's steps are shown, not offered, in `/docs-verify` (DV:597; TF:317-321), and the same agent writes this command's walkthrough. This question is also this command's answer to P:194's "gate for a captured walkthrough": the person's read of every step, with no reviewer agent (S3-D7).

   **Recommended: one rule for both commands.** `/docs-capture` asks S3-D7's steps question before any write to the walkthrough. `/docs-verify` gains TF:319's question after *The walk* step 3's showing — `["Write these steps and walk (Recommended)", "Cancel"]`, naming the prepare under `--prepare` — in batch 1, which closes the to-fix entry. The cost: one more question in each run that writes steps, and a change to S2-D3, which gave none.

   **Alternatives:**
   - The question in `/docs-capture` alone. The cost: two commands writing one agent's steps under two rules, and the to-fix entry stays open.
   - No question in either, as S2-D3 has it. The cost: here the walkthrough is the page's source, so a steered composer's step reaches a drafted page with no decision behind it, and the capture has no gate but the programs.
2. **What an interrupted interactive capture keeps.** In every answer below the walkthrough holds no `result:` and no stamp (S3-D9), which changes EC:147's approved words — "keeps its results out of any walkthrough whose stamp would count them" — and meets P-D11's premise, that capture's results "never count", by the walkthrough holding none. Only the walkthrough, its images, the backlog's move and, for an interactive capture, its record are committed; a folder's account stays the person's.

   **Recommended: the record, holding only the steps answered.** Each step the person answers `confirmed` or `differs` is written into `.dev-workflows/records/<unit-id>.yml` with its skeleton text and the answer, and each answered `not done` by its action, a digest of its normalised `(action, target)` and the reason alone, by BL's walk verbs under `--record`, in the form `walk-new` writes; no step is written before it is answered, and the whole skeleton is shown first. The record is committed at every end before the capture, as `/docs-verify` commits a walk's record (DV:209), and kept by the capture commit as the account and its difference from the skeleton. The next interactive run on that branch derives the skeleton again, aligns it to the record by BL's `align`, and asks the steps after the last one paired, every `not done` reason kept, on this machine or another after a push (S3-D4, S3-D11). The costs:
   - **code-derived text in history**: each `confirmed` or `differs` step's skeleton text, with your typed text, committed at the first *Stop*, kept by the capture commit and published by a push, in a docs repository that is often more public than its code — never a `not done` step's text;
   - a new tracked file kind beside P-D2's (*Departures*), and BL's `--record`, its form rule, `--answer`, `--after`, `record_step`, `from_record`, `--roles`, `--covers`, `moved --records` and the new verb `align`;
   - **a resume re-runs the scans, the export and one Opus dispatch, and depends on an agent wording the skeleton the same way twice**: an agent derives the skeleton, so it can differ on unchanged code, and the price is a step asked a second time, a superseded step, or a refused resume where nothing pairs (S3-D4);
   - on a later session a `not done` step shows its reason and no step text unless it pairs, and a change to the normalisation unpairs old digests, which only asks a step again;
   - a capture in flight on a branch `moved` cannot reach stays invisible (*Risks*).

   **Alternatives:**
   - **The whole skeleton in the record**, written at the walk's start. A resume needs no new skeleton, no Opus dispatch and no alignment, and asks exactly the steps left. The cost: every skeleton step, read or not — a route the product hides, an unreleased flow, another role's screen — is committed at the first *Stop* and kept, and a push publishes it; showing the skeleton first and saying so in the consent are the only guards.
   - **A `not done` step kept with its skeleton text**, as revision 3 had it. The resume question and the report show what the person declined, paired or not. The cost: the class of text N2 was about — a route the product hides, another role's screen — reaches history and a push.
   - **One sitting.** No record: *Stop* is *Cancel*, and the report prints the answers as data. Nothing code-derived is committed. The cost: a long process walked again from its first step, and every reason typed again.
   - **An uncommitted record** in the working tree. The cost: the next run's §6.2 clean-tree question names it, where *Stash* hides it (FH:164); it is lost to another machine; and nothing records it if the working tree is cleaned.
   - **A directory the operator names**, outside the repository, holding the account. The cost: a new reader of untrusted state outside the repository, a second argument form for the interactive mode, and no durability beyond that directory.

   Rejected, not offered: the skeleton's steps with the answers as results **as the walkthrough** (S3-D9), which `/docs-verify` could never verify where a step was not done.
3. **The page-level marker on a page drafted from a capture.** Every backlog run's page opens with "this page was drafted from the product's code and specifications and has not been checked against the product itself" (EC:63), held byte for byte by BR §10's programs, DV's marker program and BL's self-test (BKR:28). A captured page was drafted from a person's recorded walk as well as from code.

   **Recommended: keep the one marker, its words as they stand.** What the marker asserts is that the page's claims have not been verified, and a captured page's have not: the capture's walk is not verification (P-D11), and the prose `doc-writer` wrote from it has not been checked. The page is still drafted from code too (S3-D12). EC:63's own sentence about the marker is truth-edited to name a captured page, whichever answer this takes (S3-D12). The cost: on a captured page the marker leaves out the capture, so a reader learns less than happened.

   **Alternatives:**
   - A second marker for a captured page, naming the recorded walk. The cost: each program that reads the marker — BR §10's two and DV's marker program — accepts two, the self-test pins both, and `/docs-verify` tells which a page should carry.
   - One marker, reworded for every page from now on. The cost: every page already drafted carries the old words, so each program accepts both forms, as the second marker's do.
4. **`/docs-write`'s unmerged-branch read and its edit**, in two parts, either of which may be taken without the other. BKR:28's sentence that `/docs-write` passes none of `moved`'s and `edit`'s four flags changes with whichever is taken.

   **(a) `--own-moves` and `--from`.** Without `--own-moves`, a `captured` candidate is passed over wherever another unmerged branch cut before the capture holds it as `missing` (S3-D12). DW-EDIT-FROM (TF) recorded both flags for `/docs-write` "until a run meets it", and this command makes that ordinary.
   - **Recommended:** `--own-moves` on the read, for every candidate, and `--from` the status Phase 3's re-check found on the run's branch on Phase 9's edit, as DV:1010 holds its edit, closing DW-EDIT-FROM. Since `docs-workflows` 1.44.3, `moved` names the base where it moved a unit (TF, DW-EDIT-FROM's *What would fix it*), so the flag drops only a pass-over the base already gives. The cost: a change to how `/docs-write` chooses a `missing` unit where the base cannot be read, a case the consent already discloses (DW:150), and to S2-D14.
   - **Alternative:** `--own-moves` for `captured` candidates alone — a second `moved` call — and no `--from`. `/docs-write` is unchanged for `missing` units. The cost: two reads with two rules over one backlog, and DW-EDIT-FROM stays open.

   **(b) `--records`, a widening of P-D7** (*Departures*). Without it, `/docs-write --next` can draft from code a `missing` how-to that someone is capturing on another branch, wasting the capture or meeting it in a conflict when both merge.
   - **Recommended:** `--records` on the read: `--next` passes such a unit over, its reason naming the ref, and a `<unit-id>` run goes on, its consent naming the ref (S3-D12). The cost: a record on a stale or abandoned branch hides a `missing` how-to from `/docs-write --next` until the record or the branch is removed, and P-D7's candidate rule (P:93) gains a clause.
   - **Alternative:** no `--records` in `/docs-write`; `/docs-capture` alone reads it. The cost: a code-first draft of a unit being captured, after which the capture is refused by status (S3-D2 test 1), or both land and conflict.
5. **`--next` for `/docs-capture` (a widening of P-D12).** P-D12 gives `/docs-capture <unit-id> [<capture-dir>]` (P:139); P-D11 gives `/docs-verify` its `--next` in so many words (P:130).

   **Recommended: `--next`, interactive only, in batch 3** (S3-D2): the highest-priority `missing` `how-to` or `tutorial` unit, read past the base's and an unmerged branch's moves and records by `moved --own-moves --records` — a record counted by S3-D2 test 7's rule, so that the capture's own pushed or merged record is resumed, not passed over — with `DOCS_CAPTURE_NO_BASE` and `DOCS_CAPTURE_NO_CANDIDATE`. The backlog already ranks the units, and a person capturing should not have to read the ranking. The cost: a second selector, a candidate rule and a branch read to build and test; and `/docs-capture --next` and `/docs-write --next` then reach for the same `missing` how-to, the first to commit taking it — by design, since a capture blocks nothing (P-D1).

   **Alternative:** the parent's signature alone. The cost: the person names each unit, reading its priority in the backlog by hand.
6. **The refresh edges from `captured` (a widening of P-D6).** A `/docs-write` commit whose backlog move a merge lost leaves a page carrying a `captured` unit's id while the unit is `captured`. P-D6 gives `captured → drafted` to `/docs-write` alone (P:85, P:88).

   **Recommended: both edges, mirroring `missing`'s two arms** (BF:118-121): `/docs-audit --refresh` lands such a unit on `drafted` where its page holds a marker — every backlog run's page does, until it is verified (EC:63) — and on `published` where it holds none, which only a person who tagged the page or removed its marker by hand reaches, the assertion BF:129 already describes for `missing`. The cost: two BF §3 rows, CM:92's copy, and a refresh arm, each an extension of P-D6 and P-D15.

   **Alternatives:**
   - **`captured → drafted` alone.** A marker-less page on a `captured` unit is reported, and the unit left alone. The cost: a person who verified a page by hand also moves its unit by hand, where a `missing` one would have moved; one asymmetry with `missing`.
   - **Neither**, P-D6 as approved: the refresh reports the page and leaves the unit `captured`, and `/docs-write`'s test 3 names the move by hand (S3-D10). The cost: a lost move strands the unit until a person edits the backlog.
