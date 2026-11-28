---
paths:
  - "plugins/product-workflows/**"
  - "plugins/dev-workflows/commands/design.md"
  - "plugins/dev-workflows/commands/ready.md"
  - "plugins/dev-workflows/commands/implement.md"
  - "plugins/dev-workflows/commands/conformance.md"
  - "plugins/workflows-core/references/addressing.md"
  - "plugins/workflows-core/references/cost-emission.md"
  - "plugins/workflows-core/commands/frames.md"
  - "plugins/docs-workflows/commands/document.md"
  - "plugins/docs-workflows/commands/release-notes.md"
  - "plugins/security-workflows/commands/scan.md"
---

# BRD route — `/brd-reconcile`'s map line

Loaded with `.claude/rules/brd-route.md`, whose `paths:` it shares. Split out of `.claude/rules/brd-route.md` to keep that file under 20,000 characters, when `/brd-reconcile` took its contract mode (`product-workflows:decision-register-format` §10); the route's other map lines and its folder-kind invariants are there, and its map names this line in its place; repo-wide rules are in `CLAUDE.md`; evidence is in `docs/maintainers/rationale.md`.

## Workflow map

```
/brd-reconcile       → [require-on-main: the sent customer-review-prompt, picked by the review's `Package reviewed:` line where it carries one — the one read before the gate — unless --sent names what was actually sent for a package this route did not build] → take the review — `@<review-file>` at any path (the archive route), or, given none, `<KEY> Customer Review <YYYYMMDD>.md` found committed beside the bundle on the default branch (the repository route, where the delivery note asked the customer to commit it by pull request), confirmed by the operator — for a committed review, with anything else its pull request changed in the folder listed beside the question, which is then asked without its recommendation → [require-on-main: the parent's brd/brd-defect-log.md — any stop waits for the operator to settle it, or cancels; never recorded] → [upstream-check on the grounding] → canonicalise (a committed review moved, not copied) + commit the returned review, and any --sent material beside it, before anything reads either → customer-review-reader → [each proposal the sent prompt showed, tested against the decision it follows] → confirm every candidate with the operator, an answer with those applied from it as one group → open this run's pass in the reconciliation record, listing what it will freeze and the supersessions and reopenings that freeze will write, each correction and sweep item then appended to it as it is disposed (a re-run over the same review adopts a pass a stopped run left open, writing only what it did not) → freeze `[CD#n]` → corrections, banners, defect resolutions, ledger rows → [propagation sweep across dependent BRDs and siblings, `applied_from` followed as `conditional_on`] → [stale cross-reference sweep under the parent] → finish the reconciliation record's pass → [handoff-to-main: reconciliation] → impl-maintenance → commit-artifacts   (a resolved root stops with `BRD_RECONCILE_ROOT_LEVEL`: reconciling is slice-only)
/brd-reconcile --contract → [require-on-main: interview/customer-questions.md, then decisions.md, then every interview/round-<N>.md — any stop ends the run, nothing written] → [require-on-main: the parent's brd/brd-defect-log.md — waits, as above] → [upstream-check on the grounding] → [an unfinished pass stops the run, or, given @<contract-answers record>, is adopted and finished] → the walk: each held `[C]` `product-workflows:decision-register-format` §10's five tests admit — no re-tag, no `Re-puts:` line, nothing frozen against it, not stopped applying — its answer quoted from a contract document the customer issued or signed: document, version or date, place and passage verbatim, the passage checked against the file where it is text, its option named, shown back and confirmed one at a time (confirm / correct / drop), nothing written before the walk ends → write contract-answers-<YYYYMMDD>.md + hand it off → open this run's pass, named after that record → freeze `[CD#n]` taken `contract`, `contract_source` naming the document, the passage its `argumentation` → close each question *answered by the customer*, as a package answer does → defect resolutions, ledger rows → [propagation sweep] → [stale cross-reference sweep] → finish the pass → [handoff-to-main: reconciliation] → impl-maintenance → commit-artifacts   (no reader, no package, no correction; `/brd-package` renders held questions alone, so it never puts one this closed)
```
