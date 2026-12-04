# The evidence contract and the walkthrough spec

**Core references.** A citation of the form `workflows-core:<name>` names a shared reference in the `workflows-core` plugin. Load it with `Skill(skill: "workflows-core:reference", args: "<name>")` — never by path: `${CLAUDE_PLUGIN_ROOT}` resolves to this plugin, which does not carry it.

Single source of truth for what a documentation claim is allowed to rest on and how it is checked: the one interface with its two implementations (§1), the three evidence kinds and what each records (§2), what happens to a claim that could not be verified (§3), the walkthrough file (§4), and how a walkthrough is executed today and by a driver later (§5).

Consumed by `/docs-audit` (its `--refresh` reconciliation, §3), by `/docs-write`, which reads §3's page-level marker before it writes anything and tests each page for it at its commit step — both by `docs-iteration/backlog-run.md` §10's programs, which open this file — reads a unit's walkthrough at §4's home as data, and holds `doc-writer` and `doc-reviewer` to §2's entry shape and §3's markers through its unit brief (`docs-iteration/unit-brief.md`), by `/docs-verify`, which reads §3's page-level marker before it writes anything and tests the page for it before it takes the unit — both by those programs — reads the page's own `evidence:` in §2's entry shape, reads and writes a user unit's walkthrough in §4's shape, through the script §4 names, takes the walk's answers as §5 says, holds `doc-writer` and `doc-reviewer` to §2's shape and §3's markers through its apply brief, and removes the page-level marker, by a program of its own that opens this file, in the commit that moves the unit to `verified`, by `/docs-capture`, which reads §4 and hands it, whole, to `skeleton-planner` in its handoff, since that agent reads under its export root alone, and writes a user unit's walkthrough in §4's shape — its captures and their images among it, and no stamp and no result (§5) — through the script §4 names, in the commit that moves the unit to `captured`, by `walkthrough-composer`, which reads §4 and §5 and follows them when it composes or extends a user page's walkthrough for `/docs-verify`, or composes the walkthrough a person's account of a process says for `/docs-capture`, and by `docs-audit-reviewer` (where some unit carries a non-empty `evidence[]`), and cited by `backlog-format.md` for the entry shape; `docs-auditor` and `ia-planner` do not read it — re-derive the set with `grep -rlE 'evidence-contract|docs-iteration/backlog-run\.md' plugins/docs-workflows/commands plugins/docs-workflows/agents`, since a command that runs `backlog-run.md` §10's programs reads this file through them. And `/docs-drift`, Spec 3's, consumes it as it ships.

The page-`type` vocabulary and the audience split this file crosses are `${CLAUDE_PLUGIN_ROOT}/references/docs-audit/coverage-model.md`'s (§3); the `units[].walkthrough` field and the `status` a verification pass moves are `${CLAUDE_PLUGIN_ROOT}/references/docs-audit/backlog-format.md`'s (§1 and §3). Neither is restated here.

Its entry points, so a command can say which part it is executing: **the interface** (§1), **the three kinds** (§2), **the marked-claim rule** (§3), **the walkthrough file** (§4), and **execution** (§5).

---

## 1. One interface, two implementations

Both audiences answer the same four questions, and answer them differently. That is what makes this one contract rather than two: a command asks what template a page takes, where its evidence comes from, what resolves a claim and what signals drift, and gets an answer whichever audience it is writing for.

| | `audience: user` | `audience: engineering` |
|---|---|---|
| Template | Diátaxis quadrant | arc42/C4 section, MADR, runbook, generated API reference |
| Evidence source | Routes, views, i18n strings, plus a walkthrough | Code, config, ARDs and design docs from the specs repo |
| A claim is resolved by | **Observation** — a walkthrough step confirms it | **Code read** — delegated to `workflows-core:source-truth` |
| Drift signal | Behaviour change: routes, labels, flows | Structure change: interfaces, modules, dependencies |

**The two rows that matter most are the third and the fourth, and they are the reason the split exists.** A user-facing claim — a label, a menu path, an order of steps — is a claim about what somebody sees, and reading the code that renders it is not the same act as looking at it. An engineering claim is a claim about structure, which reading the code settles exactly and which no amount of clicking confirms. Resolving one with the other's method is how a page comes to be confidently wrong about the half nobody checked.

---

## 2. The three evidence kinds

A page records its sources in frontmatter, as `evidence:` entries. **Which keys a page carries is `references/docs-profiles/frontmatter-guidelines.md`'s** — it lists `evidence` among the page's fields and says what it is for. **The shape of an entry *inside* that block is this section's**, and that file states none of it: the `kind` vocabulary, the per-kind fields and the entry form below are defined here and nowhere else, so the two do not overlap and a maintainer changing an entry's shape edits this file.

| `kind` | Records | Re-checked by |
|---|---|---|
| `code` | `repo`, `path`, `ref` | Reading that path at that `ref`, and at the current one |
| `walkthrough` | `id` — the walkthrough's own id (§4) | Re-running the walkthrough |
| `artifact` | `path`, and `ref` — the commit it was read at | Reading that path at that `ref`, and at the current one |

```yaml
evidence:
  - { kind: code, repo: example-webapp, path: src/routes/orders/new.tsx, ref: <sha> }
  - { kind: walkthrough, id: W-001 }
  - { kind: artifact, path: specifications/PRD-EXAMPLE-1-orders/release-notes.md, ref: <commit> }
```

**`artifact` covers a claim whose source is neither code nor observation but a committed document** — a `/release-notes` draft under `$SPECS_PATH`, an ARD, a design doc. It is a third kind rather than a variety of `code` because the thing it points at is prose somebody wrote, which changes by being re-worded rather than by being re-implemented.

**It records `ref`, the commit it was read at, and that is the whole of why it is worth recording at all.** A path alone tells drift that a document exists; a path and a `ref` let drift tell a re-worded draft from an unchanged one. Without it there is no difference between "the source still says this" and "the source is still there", and only the first is evidence. **The path is recorded as the repository holding the document records it**, and is not narrowed to one repository: the three sources named above all live under `$SPECS_PATH` today, which is a fact about where this family's committed documents sit rather than a constraint on the kind.

---

## 3. A marked claim never becomes prose fact by default

**Individual sentences are not tracked.** A page's frontmatter records what the page as a whole rests on; nothing maintains a claim-to-sentence map, because one that has to be kept in step with every edit is wrong within two of them.

What *is* tracked is the exception: **a claim that could not be verified is marked inline, reusing the `[NEEDS CLARIFICATION]` vocabulary `/idea` already establishes.** The marker is in the prose, where a reader meets it, and it survives every edit that does not resolve it.

**The hard rule: a marked claim never becomes prose fact by default.** It is either confirmed by a verification pass — which removes the marker because it has resolved the claim — or it **ships visibly marked**, the prose reaching readers with the marker still in it. There is no third disposition, and in particular no disposition in which a marker is removed because the page is being published, or because the claim looks right, or because the marker is untidy.

**Shipping a marked page and marking its unit `published` are two different acts, and only the first is available while a marker stands.** Nothing stops a page being merged and deployed with markers on it — that is what "ships visibly marked" means, and it is better than holding the whole page back over one unresolved sentence. What it cannot do is move its unit to `published`, **by either of the two routes that reach that value**: the ordinary one runs through `verified`, which a page carrying marked claims has not reached, and the other — the `--refresh` reconciliation of a page against a unit still `missing` or `captured` — **reads the page for markers and lands a marked one on `drafted` instead** (`backlog-format.md` §3). So `backlog-format.md` §5's coverage fraction, which counts `published` units, never counts a page with a marker in it — the page is live, and the grid still says the work is not done. This is what prevents the backlog reporting green on prose nobody checked.

**A backlog run's page carries one more marker, for the page as a whole.** A page a backlog run drafts from the product's code and specifications, or from a capture of a person's walk and that code, has had no claim resolved by its audience's method (§1) — a user page none, and an engineering page none beyond the reviewer's spot checks — so besides a marker on each claim its evidence does not ground, its first body line — after `<!-- docs-visibility: internal -->` on an internal page, which comes first after the frontmatter — is this page-level marker, character for character: `[NEEDS CLARIFICATION: this page was drafted from the product's code and specifications and has not been checked against the product itself.]` §6's rules bind it as they bind a claim's marker: it never becomes prose fact by default, and it is removed only in the commit that moves its unit to `verified` — `/docs-verify`'s, whose own program removes it once every claim on the page is resolved, observed in a walk on a user page, or read in the code or its ARD on an engineering page — or by a person who verified the page by hand, as a page `/docs-verify` cannot verify is verified. While it stands, the `--refresh` reconciliation lands the page on `drafted`, never on `published` (`backlog-format.md` §3), so a page whose unit's move a merge lost still counts as unverified.

---

## 4. The walkthrough file

A walkthrough is structured from day one so that a browser backend is a **runner rather than a rewrite**: the same file a person reads as a checklist today is the file a driver executes later.

```yaml
walkthrough:
  id: W-001
  unit: U-001
  role: customer
  environment: docker | staging        # which environment it was written against
preconditions:
  - "catalog seeded"
  - "signed in as customer"
steps:
  - n: 1
    action: navigate                   # navigate|click|type|select|wait
    target: "/orders/new"
    expect: { kind: heading, text: "New order" }
  - n: 2
    action: click
    target: { label: "Add item" }
    expect: { kind: visible, label: "Item details" }
captures:
  - { slot: img-order-form, after_step: 2, shows: "the empty order form with the item panel open" }
```

**The action vocabulary is closed: `navigate`, `click`, `type`, `select`, `wait`, and nothing else.** It is closed because it is the half a driver has to implement, and a vocabulary a writer may extend is one no driver can claim to support. A step that needs something outside it is a step the walkthrough cannot express, and that is a finding rather than a licence to invent a sixth verb.

`target` is a string where the action names a location (`navigate`), and an object identifying an element otherwise — `{ label: "Add item" }` in the example. **`expect.kind` is deliberately not closed**, because what a step asserts depends on what the page shows; a driver that meets a kind it does not implement records the step `blocked` with the kind named (§5), which is the honest outcome and not a failure of the walkthrough.

`captures[].slot` names a placeholder the writer leaves in the page, which the image a person took fills — placed by `/docs-verify`'s walk, or by `/docs-capture` before the page is drafted. **Where that image then lives is a profile field, not a law** — `images.policy` in `references/docs-profiles/docs-profile-schema.md` — and nothing about the slot changes with it.

**A stamp names the page a walk's results are recorded for, as it stood when the walk began.** A walkthrough may carry one more top-level mapping, `stamp:`. `${CLAUDE_PLUGIN_ROOT}/scripts/backlog-lines.py`'s `walk-stamp` writes it directly after the `walkthrough:` block, clearing every step's `result:` as it does; the reader takes one top-level `stamp:` wherever it stands:

```yaml
stamp:
  page: docs/guides/place-an-order.md
  blob: 3f6c2a7e0d4b5c1f8a9e2b7d6c5a4f3e2d1c0b9a
  at: "2026-11-17T14:03:09Z"
```

`page` is the unit's `page_path`, `blob` the page's git object id when the stamp was written, and `at` the UTC time it was written, whose form is checked and whose time nothing tests. Its form is three lines, in that order, at a two-space indent — `page` a plain scalar of at most 4,096 bytes, `blob` plain, `at` double-quoted as `YYYY-MM-DDTHH:MM:SSZ` — and nothing else; one in any other form is read as out of its form, naming no page, and never puts the file out of shape. **A stamp proves no walk.** It names the page, and the version of it, that the results were recorded for, and never who recorded them, that anybody walked, or that a result was not edited by hand after it: any committer can write a matching stamp. **A driver reading `steps[]` ignores it**: it changes nothing about how a step is run.

**A walkthrough is a file, and it has a home.** It lives at **`<top>/.dev-workflows/walkthroughs/<id>.yml`** — `W-001` at `<top>/.dev-workflows/walkthroughs/W-001.yml` — where `<top>` is the same git work-tree top level of the resolved docs repository that `backlog-format.md` §6 pins for the backlog, tracked and reviewed for the same reasons. A unit records the **id** and never the path (`walkthrough: W-001`), so the path is derived from the id in one place and moving the directory is a one-line change rather than an edit to every unit. Without this, §5 tells a person to work "from the file" and leaves them nothing to open.

**The shape a walkthrough is read in.** A program never parses a walkthrough as YAML, since no YAML parser ships with this plugin's scripts: it reads one line by line through `${CLAUDE_PLUGIN_ROOT}/scripts/backlog-lines.py`, this shape's one implementer, and a command writes one only through it. The line rules are `backlog-format.md` §1's *The line shape a backlog run reads.* — every line a whole item, no value continuing past the line it opens on — and a walkthrough's own structure takes the place of the backlog's units, so no line inside a value can pass for a step or a result. The example above is in shape, and so is it with the stamp above after its `walkthrough:` block.

- **In shape:** each line as that paragraph's *In shape* has it, the file at most 1 MiB; top-level keys among `walkthrough`, `stamp`, `preconditions`, `steps` and `captures`, each once; `walkthrough:` a block mapping holding `id` and `unit`, each a plain scalar; `steps:` empty, `[]` or a block sequence, each entry opening `- n: <number>` — a number from 1, with no leading zero and at most nine digits — the numbers strictly increasing in file order, an entry's keys among `n`, `action`, `target`, `expect` and `result`, and `action` one of the five verbs; a step's `result:` a one-line flow mapping or a one-level block mapping, its keys among `outcome`, `observed` and `note`, `outcome` a plain `confirmed`, `differs` or `blocked`, `observed` on `differs` alone and `note` on `blocked` alone; `captures:` empty, `[]` or a block sequence of flow or block mappings one level deep, its entries' keys among `slot`, `after_step`, `shows` and `image`; a key once in each mapping, block or flow, at any depth — two keys being one where their text is the same, a quoted key's text being what its quotes and escapes give (a key holding an escape YAML does not define, or one that is a collection, is one with no other key), and where each is `null`, `Null`, `NULL`, `~` or no key at all, so `1` and `"1"` are one key and `yes` and `true` two: the text is compared, never the value YAML would resolve it to. `preconditions`, `target`, `expect` and the `walkthrough:` block's other keys take any value the line rules admit. A `stamp:` is read, in its form or out of it, and never refused, and a `slot` outside the unit-id class, or an `image` outside its two classes (*A capture's image*, below), is counted and never refused.
- **Out of shape**, each with the reason the reader names: a line out of that paragraph's line rules, with its reason there (`block-scalar`, `anchor`, `alias`, `tag`, `tab`, `control`, `encoding`, `unclosed-quote`, `unclosed-flow`, `trailing`, `key`, `continuation`, `indent`); a key twice in one mapping, by that rule, the stamp's own keys aside (`duplicate-key`); a file above 1 MiB (`too-large`); a top-level key outside the five (`top-key`); no `walkthrough:` key, one whose value is not a block mapping, or one lacking `id` or `unit` or holding either as anything but a plain scalar (`walkthrough`); a `steps:` whose value is neither empty nor `[]`, a block under it that is no sequence, or an entry not opening `- n: <number>` (`step-opener`); a number not above the one before it (`step-number`); a step key outside the five (`step-key`); a step with no `action`, or one outside the five verbs (`action`); a result with no `outcome`, or one that is not a plain `confirmed`, `differs` or `blocked` (`outcome`); a `result:` in neither form, a key in it outside the three, an `observed` on any outcome but `differs`, or a `note` on any but `blocked` (`result`); a `captures:` whose value is neither empty nor `[]`, a block under it that is no sequence, or an entry that is no mapping one level deep with its keys among the four (`capture`).

The reader names the line and the reason — line `0` where the reason is the whole file: `too-large`, or no `walkthrough:` key — and the remedy is to reformat that line. **A change to this paragraph is a change to the script and its `--selftest`, in the same commit**: the self-test reads this paragraph's reasons and a capture's keys, the example above and the stamp from this file, and fails where any disagrees with the script.

**A capture's image.** A capture may hold one more key, `image`, the image that fills its slot: a path in `IMAGE_PATH` — `^[A-Za-z0-9_][A-Za-z0-9._/-]*\.(png|jpg|jpeg|gif|webp|svg)$`, ASCII, its extension lowercase, with no empty, `.` or `..` segment, at most 4,096 bytes — or a URL by shape: one line opening `https://`, at most 2,048 characters, holding no whitespace, no lone surrogate and no character `docs-iteration/backlog-run.md` §3's class test's `X` names. That shape is `${CLAUDE_PLUGIN_ROOT}/scripts/backlog-lines.py`'s test of a capture's image alone; `backlog-run.md` §11's `URL` stays the one test of a URL a page may reference. Read, `image` is optional, and one outside both classes is counted and never refused: `walk-check` gives the slot entry of each capture that holds one its kind, by the value as YAML reads it — `path`, printing the path, `url`, never printing the URL, or `none` — and counts each `none` in `images_outside_class`, one whose capture's `slot` is outside its class among them; where no capture holds `image`, it prints what it printed before the key existed, byte for byte. The script writes a capture only by `walk-new`, and only where its `--from` holds one — each `slot` once and in the unit-id class, `after_step` one of the steps it writes, `shows` a text, and `image` in one of its two classes: after the last step, under one `captures:`, in the order given, each on one line at a two-space indent in this form and no other, `- { slot: "<slot>", after_step: <n>, shows: "<shows>", image: "<image>" }`, `after_step` plain digits and each text written as `walk-record` writes one. The self-test reads this paragraph's two classes and the example below from this file, holds the path's regular expression, the two caps and the URL's opening to the script's, and requires `walk-new` to write the example byte for byte.

```yaml
walkthrough:
  id: U-002
  unit: U-002
  role: "customer"
  environment: "staging"
preconditions: []
steps:
  - n: 1
    action: navigate
    target: "/orders/new"
    expect: { kind: "heading", text: "New order" }
captures:
  - { slot: "step-1", after_step: 1, shows: "the empty order form", image: "docs/assets/U-002/step-1.png" }
```

**The record.** An interactive capture's account — no command makes an interactive capture in this release — is its **record**, at **`<top>/.dev-workflows/records/<id>.yml`**, the unit's id as its file's name and as its `walkthrough:` block's `id` and `unit`; `walk-check --record` prints that `id` and `unit`, each where it is in the unit-id class, and holds neither to the file's name. The `unit` is held where a verb writes or uses a record: `walk-new --record` writes none whose `unit` is not its `--id`, refusing the `--from`; `walk-append --record` and `align` refuse a record whose `unit` is not the id that names it, and `walk-new` taking from a record one whose `unit` is not its `--from`'s, each `record-form` with the reason `unit`. No verb compares a record's `id` with the file's name; the form holds it to its class alone. A record is read in a walkthrough's shape, less two keys: a `captures:` or a `stamp:` is out of a record's shape, `top-key`, so a record holds steps as they were answered and nothing placed or stamped. It is written in `walk-new`'s form and no other, line for line — the `walkthrough:` block, `preconditions:` and `steps:` as `walk-new` writes them, each step's `result:` as `walk-record` writes one, and every line ending in the file's own line ending, its first line's, so a record checked out with CRLF line endings stays in its form. `${CLAUDE_PLUGIN_ROOT}/scripts/backlog-lines.py` writes one only by `walk-new --record` and `walk-append --record`, **each step with its result in one write, once the person has answered it**, so no step stands in a record without its answer, and none not yet answered stands in it at all; a record whose `steps:` holds no step is in its form, and `walk-append --record` refuses it, `no-steps`, or `step-absent` under `--after`. **A step answered `not done` keeps its action, a digest and its reason alone**: it is written as `blocked` in the digest form — its `action`, a `target` that is `sha256:` and the hexadecimal SHA-256 of its action and target as the script normalises them, no `expect`, and its result, the reason its `note` — and no other step is in that form, so the skeleton's text for a step the person would not take never reaches the record. `walk-check --record` reads a record in that shape, then holds it to the form, naming its first line out of the form — line `0` where the file ends before a line the form needs — and the reason: a line the walk verbs would write otherwise for its values — another indent, quoting or spacing, a trailing comment, a raw bidirectional control, a line ending not the file's (`rewrite`); a line the form has no place for — a comment, a blank line, a key the record does not take, or one out of its place (`line`); a value outside the class of the verb that writes it, or a `target` in the digest class on a step that is not `blocked` and holds an `expect` (`class`); a step with no result, or a result in block form (`result`); a `blocked` step not in the digest form, or a step with no `expect` on any other outcome (`digest`); step numbers not 1 to *k*, *k* at most 200, in file order (`number`). **A record out of its shape or its form is refused, never copied**, so a layout edited by hand goes no further; the form holds how a record is laid out and each value to its class, not what a value says, so a text changed between its quotes is a record in its form. No walk reads a record: `/docs-verify` reads `.dev-workflows/walkthroughs/` alone. The self-test reads these reasons and the example below from this file.

```yaml
walkthrough:
  id: U-001
  unit: U-001
  role: "customer"
  environment: "staging"
preconditions:
  - "catalog seeded"
steps:
  - n: 1
    action: navigate
    target: "/orders/new"
    expect: { kind: "heading", text: "New order" }
    result: { outcome: confirmed }
  - n: 2
    action: click
    target: { label: "Add item" }
    expect: { kind: "visible", label: "Item details" }
    result: { outcome: differs, observed: "the panel is titled Line item details" }
  - n: 3
    action: navigate
    target: "sha256:84e4ae5afe9566c4b1d430d1602099807d9d88a746b36f435103de28e64bfb10"
    result: { outcome: blocked, note: "that screen is not one a customer reaches" }
```

**Who writes a walkthrough.** `/docs-audit` mints units with `walkthrough: null` (`backlog-format.md` §1), and `/docs-write` reads a walkthrough and never writes one. `/docs-verify` composes one for a user unit that has none, or extends one that misses some of the page's claims: its `walkthrough-composer` proposes the steps, and the command writes them, the stamp and each answer given in its session through the script's walk verbs — a result recorded for a later run being written by hand (§5). `/docs-capture` composes one for a `missing` how-to or tutorial from a person's account of the process: its `walkthrough-composer` proposes the steps the account says; the captures are, from a `capture.md`'s screenshot references, built by a program of the command's own, and, from the numbered screenshots beside a `notes.md`, proposed by the composer and held by the command's return test, for the person to confirm; and the command writes them through `walk-new`, with no stamp and no result, in the commit that moves the unit to `captured`. A person may write one by hand. The format is frozen here, ahead of a driver, because it is the expensive thing to change later: a walkthrough written against one shape and a driver built against another is the rewrite D3 exists to avoid.

---

## 5. Execution — a checklist now, a driver later

**v1 execution is a numbered checklist walked by a person, and it is the execution model this family ships** — v2 changes who does the walking and nothing else. The steps are taken in order, each with its `expect` beside it, and the person answers each in turn. **`/docs-verify` asks each step in its session**, one question per step, and writes each answer into the file as it is given — or, under `--prepare`, prints the checklist for a person who walks it outside the session and who writes each result into the file for a later run to take (*Recording results by hand for a later run*, below); a person verifying a page by hand builds the checklist from the file and writes the answers back into it themselves. Per step the person answers one of three:

| Answer | Means | Also records |
|---|---|---|
| `confirmed` | the step did what `expect` says | nothing further |
| `differs` | the step worked, and showed something else — a control or a route the step names found under another name too; one not found is `blocked`, save where `expect` says it is hidden or absent, when not finding it is `confirmed` | **the actual observed text**, required — for a renamed control, its name now and what the step then showed |
| `blocked` | the step's outcome could not be established | why — a missing precondition, an environment that would not come up, a step taken whose `expect.kind` nothing could evaluate |

**`differs` recording the observed text is what turns a walkthrough into a correction rather than a red X.** "Step 4 failed" sends somebody back to the environment to find out what it says instead; "step 4 shows *Create order*, not *New order*" is the page edit, already written down by the person who was looking at the screen. A `differs` answer with no observed text is an incomplete answer and is re-asked, not recorded.

Results are written back as `result:` on each step, in the same file:

```yaml
  - n: 2
    action: click
    target: { label: "Add item" }
    expect: { kind: visible, label: "Item details" }
    result: { outcome: differs, observed: "Line item details" }
```

**`blocked` is defined by the outcome and not by the attempt, which is what makes it the right home for an unevaluatable `expect`.** A step nobody could take is blocked; so is a step somebody took whose `expect.kind` no reader or driver could evaluate (§4) — in both the walkthrough learned nothing, and calling the second `differs` would assert an observation nobody made. `result.outcome` is one of `confirmed`, `differs`, `blocked`. `result.observed` carries the observed text and is **written on `differs` and on nothing else**. `result.note` carries the reason on `blocked` and is likewise written on nothing else — a note on a `confirmed` step is a comment the next run has no rule for.

**Which recorded results count.** `/docs-verify` takes the results a walkthrough holds only behind a stamp (§4) naming the page as it stands — its `page` the unit's `page_path`, its `blob` the page's object id now — and behind its question that shows them and names their source; results without such a stamp do not count, and its walk clears them. A person verifying a page by hand writes no stamp: results recorded in a walkthrough that carries none do not count. Where the file already holds a stamp that still names the page as it stands — an earlier walk's, or one any committer wrote — results added to it by hand count as any other result there does: the question shows them with the rest, each `differs` and `blocked` text among them, and names the file's source, never who recorded them, since a stamp proves no walk (§4). `/docs-capture` writes no stamp, and the walkthrough it writes holds no result, so a capture's results never count.

**Recording results by hand for a later run.** `/docs-verify <unit-id> --prepare` composes or extends the unit's walkthrough, writes its stamp for the page as it stands — clearing every result the file holds — commits the file — with the backlog's entry naming it, where the unit did not name it yet — and prints a checklist of it: what to walk — the unit, its page, the walkthrough, and the branch and commit holding it — the stamp, the role, environment and preconditions, each step with its `expect`, each slot and whether the run that takes the results will ask for its image — with, for one it will, what that run's question gives: the size limit and the extensions, or the prefix the URL must open with, and, for an internal unit under `cdn`, that an image there is public — and how to record. Whoever walks it records each step's result in that file, on the step, as the `result:` line above shows — `result: { outcome: confirmed }`, `result: { outcome: differs, observed: "<what was seen>" }` or `result: { outcome: blocked, note: "<why>" }`, one line at the indent of the step's keys, the text inside its double quotes with each `\` and `"` in it escaped by a `\` — choosing the answer by the table above, a renamed control's `differs` and a hidden control's `confirmed` among it; leaves the stamp as it stands, writing none of their own; commits the file; and runs `/docs-verify <unit-id>` on the branch holding that commit. Those are results added by hand behind a stamp that still names the page as it stands, so the paragraph above is the whole of their rule: they count as any other result there does, shown with the rest by the run's question, which names the file's source and never who recorded them; a step left without a result, a `blocked` step and a `differs` with no observed text are walked in that run's session; and where the page has changed since the stamp — or git computes another version of it, under other line-ending or filter settings — the stamp no longer names the page as it stands, so they do not count, and that run's walk clears them. A screenshot taken on the walk for a capture's slot is given to that run when it asks for that slot's image.

**v2 execution is a driver executing the identical file. No format change.** That is the point of every constraint above — the closed action vocabulary, the structured `target` and `expect`, results written back in place. A driver reads the same `steps[]`, writes the same `result:` block, and produces the same three outcomes; what changes is who is looking at the screen, and nothing about the file.

---

## 6. Hard rules

- NEVER let a marked claim become prose fact by default. It is confirmed or it ships marked (§3).
- NEVER remove a `[NEEDS CLARIFICATION]` marker for any reason other than having resolved the claim it marks (§3).
- NEVER resolve a user-audience claim by reading the code that renders it, or an engineering-audience claim by observation (§1).
- NEVER record an `artifact` evidence entry without the commit it was read at (§2).
- NEVER add an action verb outside `navigate|click|type|select|wait` (§4).
- NEVER record a `differs` result without the observed text (§5).
- NEVER track evidence per sentence. The page records its sources; only unverified claims are marked inline (§3).
