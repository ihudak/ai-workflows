# The documentation backlog

The audit's output is one file: **`.dev-workflows/docs-backlog.yml`**, a list of every page your product could have, what each one is about, which ones exist, and what order the rest are worth writing in. It is not a report you read once — it is a file you keep, edit, argue with in a pull request, and re-run the audit against.

This page explains what is in it and how to work with it. The runnable version — the one `/docs-audit`, [`/docs-capture`](../commands/docs-capture.md), [`/docs-write`](../commands/docs-write.md), [`/docs-verify`](../commands/docs-verify.md) and their agents execute — is the plugin's own backlog-format reference, listed on [References](references.md). The vocabulary the file is written in (what a surface is, what a page type is, what decides priority) is on [the coverage model page](docs-coverage-model.md).

## Where it lives, and why it is committed

The backlog sits at **the git top level of your docs repository**, in `.dev-workflows/`, beside the profile `/docs-profile` writes and the state file `/docs-serve` keeps. That is one home and not a per-site one: if your repository publishes two sites — a `site/` beside the code, a `website/` in a monorepo — there is still **one backlog**, because the denominator is your product's surfaces and publishing twice does not give you a second set of them.

**It is meant to be tracked in git and reviewed in a pull request**, exactly like the profile beside it. In a repository this plugin scaffolded it will be: the scaffold's `.gitignore` ignores only `/docs-serve`'s state file by name and deliberately not the `.dev-workflows/` directory. Your repository may not be one of those, and its own `.gitignore` may well have a line that catches this path — so the run checks, and if something ignores the file it **tells you the path, the rule and the file the rule is in, rather than force-adding past it.** The backlog is still written; you decide whether to change the rule. Committing it matters for more than review: `/docs-capture`, `/docs-write` and `/docs-verify` start only once the backlog and the profile beside it are both tracked and neither has changed since its last commit, and otherwise stop, naming the file to commit.

**Editing it by hand is normal.** It is one of the five ways a page gets into the backlog, and the intended way for anything the code does not imply — a migration guide, a policy page, a comparison, the question a customer actually asked. Because the file is reviewed like code, a hand-added page is a proposal somebody can disagree with rather than a private note.

## What is in it

| Block | Holds | Written by |
|---|---|---|
| `sources` | Every repository the run scanned, with the commit it was scanned at | The audit |
| `surfaces` | The denominator — every thing in the product documentation could be about | The audit |
| `units` | One entry per page: what it is about, who for, what type, what priority, what state | The audit, then you; `/docs-capture` moves a unit to `captured` with its walkthrough, `/docs-write` to `drafted` with its `page_path`, `/docs-verify` to `verified`, or blocks it or names a walkthrough |
| `tutorial_candidates` | Proposed first journeys, one per role. **You pick** by setting `picked: true` | Proposed by the audit, picked by you |
| `coverage` | A fraction per audience-and-type cell | The audit, derived from `units` |
| `threshold` | The priority number at or below which "done" applies — 1 is the highest priority | Seeded at 2 by the first run, yours thereafter |

Two things in that table are worth reading twice. **`sources` records a commit, not just a path** — that is what later makes it possible to say the code has moved since a page was written, rather than only that the code exists. And **`tutorial_candidates` is the one block the audit will not decide for you**: which journey a role should learn first is a judgement no scan can make, so the audit proposes and you pick by editing the file.

Your picks are safe from the next run. A `--refresh` never rewrites the four fields you own on an entry that is already there — the role, the journey, the rationale and `picked` — and only appends candidates for a role that has none, so `picked: true` is never quietly undone. The one field a run does write into an existing entry is `unit`, and only while it is still empty: when a picked candidate becomes a real unit, the run records that unit's id there, which is what stops the next run from minting a second page for the same journey.

**Two rules bind a unit you add by hand.** There is **at most one unit per surface, audience and page type** — a second is a duplicate that moves the coverage fraction without anything being written, and a page serving two roles is one unit with two roles listed, not two units. And a unit for a page the code does not imply sets **`surface: null`** and gives its evidence on the unit itself; such a page has nothing for drift to watch, so it relies on its `review_by` date, and every run tells you how many of these you have.

## The states a page moves through

Every unit carries a `status`. These are the transitions, and the only ones:

```mermaid
stateDiagram-v2
  [*] --> missing: "/docs-audit mints the unit"
  missing --> captured: "/docs-capture records the process a person performed as a walkthrough"
  missing --> drafted: "/docs-write drafts its page, or --refresh finds one with unchecked claims"
  captured --> drafted: "/docs-write drafts its page from the walkthrough, or --refresh finds one with unchecked claims"
  drafted --> verified: "/docs-verify walks or reads the claims, or a person verifies them by hand"
  verified --> published: "the page ships"
  published --> stale: "the code moved under it"
  stale --> drafted: "re-queued"
  missing --> published: "/docs-audit --refresh finds a page carrying this unit id and no unresolved claim markers"
  captured --> published: "/docs-audit --refresh finds a page carrying this unit id and no unresolved claim markers"
```

**Seven of those ten transitions have a command behind them today, and four commands write them: `/docs-audit` five of them, `/docs-capture` `missing → captured`, `/docs-write` `missing → drafted` and `captured → drafted`, and `/docs-verify` `drafted → verified`.** The initial audit mints units as `missing`; a `--refresh` run that finds a page already carrying the id of a unit still `missing` or `captured` moves that unit to `published` or to `drafted`, by the test in the next paragraph; `/docs-capture` moves a `missing` how-to or tutorial to `captured` in the one commit that holds the walkthrough of the process a person performed and each of its screenshots kept in the repository; `/docs-write` moves a `missing` or `captured` unit to `drafted` in the one commit that writes its page, tags the page with the unit's id and leaves the page-level marker on it; and `/docs-verify` moves a `drafted` unit to `verified` in the one commit that holds its page with every claim settled — walked with you on a user page, read in the code on an engineering page — and the page-level marker removed. Where a claim on that page does not resolve — on a user page, one no step of a walk can observe — `/docs-verify` leaves the unit `drafted` and commits `blocked_by: [claims-unresolved]` instead — a token that stops the unit until you edit the page or its source for each claim, clear it and run the command again, or verify the page by hand and move the unit yourself. A walk that does not finish leaves the unit `drafted` with no token, its answers committed in the walkthrough for the next run to take, and so does a prepare (`--prepare`), its walkthrough committed stamped and holding no answer, for a walk outside the session. The two edges into and out of `stale` are drawn for a drift command that does not exist yet, and a page `/docs-verify` cannot verify, such as an explanation page, which usually holds rationale no walk observes, is verified by hand: **you make those moves by editing the file.** The diagram shows the model, not ten pieces of automation you have today.

**The refresh reads the page before it decides, and this is the part worth knowing if you write pages by hand.** A page with a `[NEEDS CLARIFICATION]` marker left in it has a claim nobody checked — that marker is exactly what you are meant to leave (see [Evidence and walkthroughs](docs-evidence.md)). So a refresh that found such a page and published its unit would put an unchecked claim straight into the coverage figure. It does not: **a matched page with no marker takes its unit to `published`, and a matched page with a marker takes it to `drafted`**, with the page, the unit and the marker count in the run's report. Resolve the markers, then move the unit to `verified`: a refresh reads a page only for a unit still `missing` or `captured`, so it never revisits one it left `drafted`. For a page whose body opens with the page-level marker a drafted page carries, `/docs-verify` walks or reads the claims and, where they resolve, makes that move; for any other page, and one it cannot verify, you make it by editing the file.

**One arrow has no command behind it, now or later: `verified → published`.** That is the page shipping — a branch merged, a site deployed — which happens in your repository rather than in a command here. **You mark a unit `published`**, today and after the rest of the family lands. It is worth knowing which arrow that is, because `published` is the state the coverage fraction counts.

**There is deliberately no arrow from `drafted` to `published`, and that missing arrow is doing real work.** `drafted` means a page exists whose claims have not been walked — the writing pass leaves markers behind exactly where it could not confirm something. If a page could go straight from there to `published`, the coverage figure would go green over the pages nobody checked, which is the one number in this file worth having. The only route runs through `verified`.

The arrow from `missing` to `published` is not that same jump under another name. It fires only when a page already exists carrying the unit's id **and carrying no unresolved marker** — which means **a person wrote that id onto the page, or a page `/docs-write` drafted lost its page-level marker — to a person who verified it by hand, or to `/docs-verify` once every claim was walked or read — and nothing left in it says a claim went unchecked**, and the audit is recording that judgement rather than making one of its own. A page `/docs-write` drafted keeps that marker until it is verified, so one whose unit's move a merge lost lands on `drafted`, never here, while the marker stands. Worth knowing what it rests on, though, where a person tagged the page: that tag, and no walkthrough. The absence of a marker means nobody recorded an unresolved claim, not that anybody walked one — the page's `review_by` date and the evidence rules are what catch that later.

**The arrow from `captured` to `published` is the same arrow, for a unit `/docs-capture` captured.** `/docs-capture` writes no unit id onto any page, so a page carrying a `captured` unit's id is one a person tagged — or a drafted page whose unit's move a merge lost, which, while its marker stands, lands on `drafted`. The one difference is in what the figure rests on: such a unit names a recorded walkthrough, but nothing checked the tagged page against it, so the figure still rests on the person's tag alone.

## What the coverage fraction counts

`coverage` reports, per audience-and-type cell, **the fraction of that cell's units that have reached `published`**. Not the fraction whose page exists. A unit can have a written page, a `page_path` and a status of `drafted`, and contribute **nothing** to the numerator — which is the point: a coverage grid that counted prose would be green the moment somebody typed, and this one only moves when a page has been checked and shipped. A `captured` unit counts in its cell's denominator and never in its numerator, for the same reason: a recorded walkthrough is a process somebody performed, not a page checked and shipped.

Every figure is recomputed from the `units` list in the same run that writes it. If you hand-edit a status, the number is stale until the next run; re-running the audit is what settles it.

## One trap worth knowing before you hand-edit

A unit carries both `visibility` (`public` or `internal`) and `page_path`. They look independent and are not. **The two-build split decides by path**: a page is internal because it sits under `docs/internal/`, which is what the public build drops. Nothing in either build reads `visibility`.

So a unit marked `visibility: internal` whose `page_path` is outside `docs/internal/` describes **a page that ships publicly**, and no build will complain — the link gate passes because nothing crosses a boundary, and the marker gate passes because the page carries no internal marker to find. The field says one thing and the artefact does another. If you set `visibility: internal` by hand, put the path under the internal tree in the same edit; the review gate checks the pair, because neither field is wrong on its own.

## What a run will never do to this file

- **Delete a unit.** A `--refresh` that can no longer find a unit's surface marks it `blocked_by: [surface-removed]` and reports it, leaving the status alone. A surface vanishing from a scan is as likely to be a repository that was not mounted as a feature that was really removed, and a run cannot tell those apart. Deleting it is your call. A unit whose `page_path` no longer resolves gets the mirror treatment — `blocked_by: [page-missing]`, reported, status untouched — because a page that has moved, been renamed, or was never committed look identical from here, and clearing a `published` status would erase the record that a page once shipped.
- **Write a coverage figure it did not derive from the units in the same run.**
- **Mint a second unit for a tutorial candidate it has already minted one for.**
- **Overwrite your tutorial picks.**

## See also

- [The coverage model](docs-coverage-model.md) — surfaces, page types, and what decides the order pages get written in.
- [Evidence and walkthroughs](docs-evidence.md) — what a page's claims are allowed to rest on, and how a claim gets checked.
