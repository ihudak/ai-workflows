# Family map

This page shows the whole plugin family on one diagram: every slash command of `product-workflows`, `dev-workflows`, `docs-workflows`, `security-workflows` and `workflows-core`, from the two ways work enters — `/idea` and `/brd-intake` — to shipped code, its documentation and its release notes. Each lane is a **role**. Each command is **coloured by the plugin that ships it**. Labels name artifacts or explicitly marked actions; gray manual steps are not commands.

**Where to start.** The nodes outlined in red and marked ▶ are the entry points:

- **An idea of your own** — `/idea <PRD-KEY>`, then `/create-prd`.
- **A customer's business requirements document** — `/brd-intake <BRD-KEY> @<brd-file>`, the start of the six-command BRD route.
- **A documentation portal for a project that has none** — `/docs-init`, once per documentation repository; a documentation repository that already exists is profiled with `/docs-profile` instead.
- **Anytime** — the commands in the Anytime lane start on their own and hand nothing to the pipeline, save [`/frames`](commands/frames.md).

```mermaid
flowchart TD
    subgraph KEY["Legend"]
        kprod["product-workflows"]:::prod
        kdev["dev-workflows"]:::dev
        kdocs["docs-workflows"]:::docs
        kcore["workflows-core"]:::core
        ksec["security-workflows"]:::sec
        kmanual["Manual work — no command"]:::manual
        kentry["▶ entry point — start here"]:::entry
    end

    subgraph BRDR["PM — BRD route (entry for a customer's requirements document)"]
        brdintake["▶ start — /brd-intake"]:::prod
        splitroot["/brd-split (root)"]:::prod
        splitslice["/brd-split (slice)"]:::prod
        brdinterview["/brd-interview"]:::prod
        brdpackage["/brd-package"]:::prod
        brdreconcile["/brd-reconcile"]:::prod
        groundbrd["/prd-ground (BRD slice)"]:::prod
    end
    subgraph CUST["Customer — off-platform, nothing installed"]
        review["reviews the bundle"]:::cust
    end
    subgraph PMR["PM — idea route and the PRD"]
        idea["▶ start — /idea"]:::prod
        createprd["/create-prd"]:::prod
        updateprd["/update-prd"]:::prod
        rnearly["/docs-workflows:release-notes (PRD draft / refresh)"]:::docs
        groundprd["/prd-ground (idea PRD)"]:::prod
    end
    subgraph EST["PM — effort proposals (gate nothing)"]
        prdproposal["/prd-proposal"]:::prod
        brdproposal["/brd-proposal"]:::prod
    end
    subgraph PA["PA — architecture"]
        createard["/create-ard"]:::prod
        harvest["/harvest-decisions"]:::prod
        promote["/promote-decisions"]:::prod
    end
    subgraph PE["PE — breakdown and specification"]
        epics["/epics"]:::prod
        specify["/specify"]:::prod
        updatespec["/update-spec"]:::prod
        conformanceprd["/dev-workflows:conformance (PRD)"]:::dev
    end
    subgraph DEV["Dev — build and verify"]
        design["/dev-workflows:design"]:::dev
        ready["/ready"]:::dev
        implement["/implement"]:::dev
        conformanceepic["/conformance (Epic)"]:::dev
        secscan["/security-workflows:scan"]:::sec
    end
    subgraph SEC["Security Engineer — audit"]
        secrepo["/security-workflows:scan — a repository, --verify-fixes, --triage"]:::sec
    end
    subgraph DOC["Dev — documentation and release notes"]
        document["/document (keyed)"]:::docs
        rnfinal["/docs-workflows:release-notes (final)"]:::docs
    end
    subgraph PORTAL["Dev — documentation portal, off the spine"]
        docsinit["▶ docs start — /docs-init"]:::docs
        docsbrand["/docs-brand"]:::docs
        docsprofile["/docs-profile"]:::docs
        docsserve["/docs-serve"]:::docs
        docsaudit["/docs-audit"]:::docs
        docscapture["/docs-capture"]:::docs
        docswrite["/docs-write"]:::docs
        docsverify["/docs-verify"]:::docs
        manualdocs["Manual: select unit, write, verify and publish"]:::manual
        documentdirect["/document (direct — optional prose help)"]:::docs
    end
    subgraph ANY["Anytime"]
        frames["/frames"]:::core
        improve["/workflows-core:feedback · /prompt · /prompt-brainstorm · /prompt-grill-me"]:::core
        diagnose["/diagnose-session"]:::core
        statusline["/workflows-core:statusline"]:::core
        maint["/vuln · /dev-workflows:upgrade"]:::dev
    end

    brdintake -->|"inventory + ledger"| splitroot
    splitroot -->|"a PRD- slice folder"| groundbrd
    splitroot -.->|"Ground now (operator-elected, after the split PR merges)"| groundbrd
    groundbrd -->|"verified [CG#n]/[DG#n]"| splitslice
    splitslice -->|"allocated ledger"| brdinterview
    brdinterview -->|"decisions.md + held [C] questions"| brdpackage
    brdpackage -->|"review bundle"| review
    review -->|"the returned review"| brdreconcile
    brdreconcile -->|"frozen decisions.md — ledger tests passing, no prd.md"| createprd
    brdreconcile -->|"frozen decisions.md — ledger tests passing, any prd.md landed"| createard
    brdreconcile -->|"frozen decisions.md — ledger tests passing, any prd.md landed"| specify
    brdinterview -.->|"decisions.md — no customer review, PRD-eligible, no prd.md"| createprd
    brdinterview -.->|"decisions.md — no customer review, PRD-eligible, any prd.md landed"| createard
    brdinterview -.->|"decisions.md — no customer review, PRD-eligible, any prd.md landed"| specify

    idea -->|"idea.md"| createprd
    createprd -.->|"prd.md — idea route only, optional"| groundprd
    groundprd -.->|"findings — a claim CONFIRMED"| updateprd
    groundprd -.->|"findings"| createard
    groundprd -.->|"findings"| specify
    createprd -.->|"existing prd.md — revise"| updateprd
    updateprd -.->|"updated prd.md — existing ARD"| createard
    updateprd -.->|"updated prd.md — existing specification"| updatespec
    specify -.->|"merged specification.md — revise in place"| updatespec
    updatespec -->|"revised specification.md — IDs kept"| design
    updateprd -.->|"updated prd.md — existing Epics"| epics
    updateprd -.->|"updated prd.md — existing release note"| rnearly
    createprd -->|"prd.md"| createard
    createprd -->|"prd.md"| epics
    createprd -->|"prd.md"| specify
    createprd -.->|"prd.md"| rnearly
    createprd -.->|"prd.md, once on the default branch — an idea-route PRD or a BRD slice"| prdproposal
    prdproposal -->|"BRD route — each slice's proposal.md, rolled up for the BRD"| brdproposal
    createard -.->|"ard.md"| epics
    epics -->|"epic.md"| specify
    specify -.->|"optional PRD-level specification.md"| epics
    createard -.->|"merged ard.md"| harvest
    harvest -.->|"team decision records"| createard
    harvest -.->|"team decision records"| specify
    harvest -.->|"team decision records"| design
    harvest -.->|"team decision records"| promote
    promote -.->|"accepted org ADRs — grounding"| createard

    specify -->|"specification.md"| design
    design -->|"design.md"| implement
    design -.->|"design.md + specification.md"| ready
    ready -.->|"_readiness.md — advisory"| implement
    implement -->|"code + implementation.md — every Epic merged, after the PE's PRD run"| document
    implement -->|"Epic: the Dev, before its pull request merges"| conformanceepic
    conformanceepic -.->|"fix the code — a follow-up"| implement
    conformanceepic -.->|"the Dev's proposed decisions"| conformanceprd
    conformanceprd -.->|"action: the PE, every Epic merged — amend the specification"| updatespec
    conformanceprd -.->|"action: amend the PRD"| updateprd
    conformanceprd -.->|"action: amend an epic.md"| epics
    conformanceprd -.->|"action: amend the ARD — an [AD#n] Rule"| createard
    conformanceprd -.->|"action: once settled, document the PRD"| document
    conformanceprd -.->|"_conformance.md — the optional Delivery verified stage"| ready
    ready -.->|"action: delivery not verified — the PE's PRD run"| conformanceprd
    document -.->|"pr-draft.md — the Release Preparation stage"| ready
    rnfinal -.->|"a dev-stage release note — the Release Preparation stage"| ready
    implement -.->|"implementation.md — diff grounding on"| rnfinal
    conformanceepic -.->|"action: then the security scan, still before the merge"| secscan
    secscan -.->|"fix — a follow-up + patch, on the Epic's branch"| implement
    secscan -.->|"action: once a fix has merged, or decisions await review"| secrepo
    secscan -.->|"action: nothing to fix — after the merge, every Epic merged"| conformanceprd
    secscan -.->|"follow-up for the PA: a recurring accepted risk"| createard
    secrepo -.->|"fix — an /implement prompt line, or a follow-up with a key"| implement

    docsinit -.->|"a new docs repo + profile"| document
    docsinit -.->|"call: inline unless --no-brand"| docsbrand
    docsprofile -.->|"docs profile"| document
    docsinit -->|"source_repos[] in the profile"| docsaudit
    docsprofile -.->|"docs profile"| docsaudit
    docsinit -->|"docs profile"| docsserve
    docsprofile -.->|"dev_servers block"| docsserve
    docsbrand -.->|"action: preview the branded site"| docsserve
    createard -.->|"ard.md"| docsaudit
    rnfinal -.->|"release-notes.md"| docsaudit
    docsaudit -->|".dev-workflows/docs-backlog.yml"| manualdocs
    docsaudit -->|"a unit of .dev-workflows/docs-backlog.yml"| docswrite
    docsaudit -->|"a missing how-to or tutorial unit of .dev-workflows/docs-backlog.yml"| docscapture
    docscapture -->|"a captured unit and its walkthrough"| docswrite
    docswrite -.->|"a drafted page /docs-verify cannot verify — verify it by hand, then publish"| manualdocs
    docswrite -->|"a drafted page, its unit moved to drafted"| docsverify
    docsverify -.->|"a verified page, its unit moved to verified — publish it"| manualdocs
    manualdocs -.->|"action: optional prose edit"| documentdirect
    documentdirect -.->|"edited pages — unit tracking stays manual"| manualdocs
    manualdocs -.->|"action: periodic --refresh"| docsaudit
    frames -.->|"design/ frame-set index"| groundbrd
    frames -.->|"design/ frame-set index"| groundprd

    classDef prod fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
    classDef dev fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef docs fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef core fill:#ede9fe,stroke:#6d28d9,color:#4c1d95
    classDef sec fill:#ccfbf1,stroke:#0f766e,color:#134e4a
    classDef cust fill:#f3f4f6,stroke:#6b7280,color:#1f2937
    classDef manual fill:#f3f4f6,stroke:#6b7280,color:#1f2937,stroke-dasharray:5 5
    classDef entry stroke:#dc2626,stroke-width:3px
    class idea,brdintake,docsinit entry
```

## Reading it

- **Solid arrows carry the main inputs**, to commands or to manual work. **Dashed arrows** carry optional inputs, conditional reruns, advice (`/ready`'s verdict), or explicit `action:` / `call:` labels. An artifact edge is not an automatic invocation. Whether a command also waits for its input to be merged is a per-command gate, described on its own page.
- **`/prd-ground` is one command drawn separately for each route**, not a missing `/brd-ground`. A root BRD is split first, then each slice is grounded before its allocation walk and interview. An idea-route PRD may be grounded but never enters `/brd-split`. BRD authoring also reads the slice's findings after the decision handoff; those extra input edges are omitted here.
- **The BRD route joins the PRD ladder at the slice folder**, not at an `idea.md`. The three authoring commands are alternatives, not a sequence, and each gates the slice's `decisions.md`. `/brd-reconcile` offers them once the customer's answers are frozen. `/brd-interview` offers them directly when every question was settled from the findings, so the slice needs no customer review. Either offers all three only where the slice passes its ledger tests — no row it claims still `unallocated`, and at least one `covered-here`, the two tests each of the three applies in its own Phase 0 and stops on — and only where a `prd.md` the slice holds is on the default branch, wherever the specs tree is a git repository; otherwise it offers none of them and names what the slice needs first, or says that nothing applies. `/create-prd` it offers only where the slice holds no `prd.md`: beside a landed one it names `/update-prd` instead, since `/create-prd` would open on its existing-PRD question there.
- **`/update-prd` offers reruns for existing downstream artifacts** — architecture, specification, Epics and release notes — and recommends a rerun when the update invalidates one; for an existing specification the rerun is `/update-spec`, which revises it in place and keeps its IDs. These edges do not require creating artifacts that do not yet exist. The specification-to-Epics edge is optional enrichment from a PRD-level `specification.md`, not a requirement to specify before splitting.
- **`/docs-workflows:release-notes` is drawn twice** to show PRD-driven drafts or refreshes and the post-implementation note. The final run reads nothing `/document` writes, so the two documentation commands are independent. This command, `/dev-workflows:upgrade`, [`/workflows-core:statusline`](commands/statusline.md) and [`/workflows-core:feedback`](commands/feedback.md) use qualified names because their bare names collide with built-ins, and `/dev-workflows:design` because its bare name does on the accounts Claude Code's own `/design` is switched on for.
- **The audit backlog's units are drafted by `/docs-write`, their pages' claims are verified by `/docs-verify`, a how-to's or a tutorial's process can be captured by `/docs-capture` before its draft, and the rest of their stage is manual.** `/docs-capture` takes a `missing` how-to or tutorial unit, records the process its page will document as a person performed it, and, once that person has confirmed every step, commits a walkthrough of the process, the images it places and the unit's move to `captured` together; `/docs-write` takes a unit, drafts its page from the unit's own evidence — a captured unit's from its walkthrough too — and commits the page, its navigation and the unit's move to `drafted` together; `/docs-verify` takes a drafted unit, walks a user page with you from a walkthrough it composes or extends, or reads an engineering page's claims in the code at today's commit, and commits the page, with your answers or the readings you take applied, and the unit's move to `verified` together — or, where a claim does not resolve, commits the record of why and leaves the unit `drafted`, and where a walk does not finish, commits the walk for its next run to take; with `--prepare`, it commits a user page's walkthrough, stamped and holding no answer, and prints a checklist for a walk outside the session, whose answers a later run takes, the unit staying `drafted`. Verifying a page it cannot verify, such as an explanation page, and publishing any page stay manual, and so does every step for a page written any other way — select an actionable unit, write its page, maintain its `unit:` metadata and backlog `page_path` / `status`. `/document` direct mode can help with a described prose edit, but it never reads the backlog or manages unit status; keyed mode remains the feature-documentation route. The `docs-workflows` documentation route page describes both; `--refresh` re-audits coverage and does not replace verification.
- **The PA lane keeps its own decisions.** `/harvest-decisions` turns the decisions of merged ARDs into team records that `/create-ard`, `/specify` and `/dev-workflows:design` ground on; `/promote-decisions`, run in the architecture repository, proposes organisation ADRs from them, and once one is accepted grounding cites the ADR instead of the record. The product-workflows Workflow overview page draws the whole loop.
- **The PA lane's `/create-ard` may also write a threat model**, `threat-model.md`, beside the ARD. It rides in the ARD's pull request, where a Security Engineer can check each risk the architect accepted. A later `/create-ard` run on the same folder reads it, and so does a run on an Epic under it; `ard-reviewer` reads it within the run that drafts or changes it; `/dev-workflows:design` reads it for a design of that folder or of an Epic under it, and its reviewer within the same `/design` run; and `/dev-workflows:conformance` reads the copy on the specs repo's default branch — the file itself in a specs folder that is no git repository — with no gate, for the Epic or PRD it checks, and never judges whether a threat is answered well enough. No other command reads it as a threat model. Three read it as ordinary markdown in the trees they walk: on the BRD route, `/product-workflows:brd-reconcile`'s stale cross-reference sweep reads it as prose, where by that sweep's structured-record class a hit is `needs-a-human`, never corrected in place; `/product-workflows:harvest-decisions` takes from it only an `ARD deviation:` line; and `/product-workflows:promote-decisions` takes only a link to a team decision record or an `Architecture deviation:` line. A lineage check reads it only to tell whether it changed: for a design that records it, the check compares the model's threats with the copy that design recorded and follows the model's own lineage record, and judges no threat. No edge is drawn for it, as none is drawn from `/create-ard` into `/dev-workflows:design` for the ARD it rides beside.
- **`/ready` sits beside the spine, not on it.** Its verdict is advice `/implement` reads; it blocks nothing. It also reads the PE's record of the PRD, `_conformance.md`, from the specs repo's default branch: once that record is settled, and no work implemented on the PRD is later than it, a PRD at *Implementation* reaches the optional *Delivery verified* stage, and short of that `/ready` says why in a note, which lowers no verdict. It reads two drafts there too: `/document`'s pull-request draft, `pr-draft.md`, and a release note `/release-notes` drafted at the dev stage, its hidden scope comment saying `stage: dev`. Once both are on the default branch, and no work implemented on the PRD is later than either, a PRD at *Implementation* or *Delivery verified* reaches *Release Preparation* — documentation and a release note drafted, not published; short of that a note says why. Whether work is later is decided by the moment each record carries where both carry one, and by date otherwise. Where the PRD is at *Implementation* or later and delivery is not verified, `/ready` then offers the PE's PRD run, whatever its verdict.
- **`/dev-workflows:conformance` is drawn twice, once per role.** In the Dev lane the Dev checks an Epic before its pull request merges, on its branch, and the decisions are proposals; in the PE lane the PE checks the whole PRD once every Epic has merged, ruling on every Dev decision, and the PE's decisions are final. A decision to amend a document puts a note, on the PE's run, on the document holding the requirement, and the run recommends the command that revises it: `/update-spec` for the specification, `/update-prd` for the PRD, `/epics` for an `epic.md`, or `/create-ard` for an `[AD#n]` Rule — save a Rule of a design's threat review, which takes no note on either run and is revised with `/dev-workflows:design`. Where a threat model or a design's threat review bears on the unit, either run traces each mitigation to the code, never offers to accept a mitigation's discrepancy, and lists where each threat stands, sending a threat no design answers to `/dev-workflows:design` and one for the architect to `/create-ard` — naming after it, for a threat a design returned, `/dev-workflows:design` on each design that returned it — save one the architect has already answered, where nothing that sent it back has changed since, which is sent to `/create-ard` only for a rest accepted beside its decisions that is due for review, a returned one keeping its `/dev-workflows:design` routes; and a design's returned entry standing alone, its threat moved on or in no model a refine would read beside that design, to `/dev-workflows:design`. Once its decisions are settled, the PE's run offers `/document` for the PRD: `/implement` offers it only after the PE's run, so the documentation lane follows the PRD's conformance check, not each Epic's `/implement`, though `/document` reads what `/implement` recorded. `/document` and `/release-notes` take the open decisions the records hold in place of asking again — never one on a design's threat-review Rule, which the design settles.
- **`/security-workflows:scan` is never run for you, and it is drawn once per role.** In the Dev lane it is the Dev's scan of their own Epic: offered after the Epic's `/conformance`, it runs before the merge, on the Epic's branch, reads code through Claude Security, a plugin outside the family, and records what it finds in the specs repository. A finding marked fix comes back to `/implement`, which continues on the Epic's branch, so the fix joins the open pull request. Where no finding went to fix, the scan hands on to the PE's `/dev-workflows:conformance` of the PRD once the pull request and the remaining Epics have merged. In the Security Engineer lane are that role's own runs: a scan across a repository, `--verify-fixes`, which closes fixes once they have merged, and `--triage`, which reviews the Dev's decisions; those decisions never wait on that review. Both nodes are teal, because a colour names the plugin, not the role. Where the risks a run accepts recur in one weakness class of the repository's register — accepted in two or more runs, and prevented by no team decision — the scan raises a follow-up for the PA, drawn to `/create-ard`, which records the decision that prevents the class. The registers also feed `/create-ard`, `/specify`, `/update-spec`, `/design` and `/promote-decisions`, which read the weakness classes they hold and never a finding's text.
- **The Anytime lane hands no deliverable to the pipeline** except `/frames`' frame-set index, which `/prd-ground`'s design grounding needs. The portal lane prepares the documentation repository `/document` writes into, `/docs-capture` captures a how-to's or a tutorial's process there before its draft, `/docs-write` drafts the backlog's pages into it, `/docs-verify` verifies a drafted page there, and `/docs-serve` only previews it.

## The detail, per plugin

Each plugin's own workflow page draws its commands in full, with the loops and conditions this map leaves out:

- `product-workflows` — its Workflow overview page, and its BRD workflow page for the six-command route with its re-entry loops.
- `dev-workflows` — its Workflow overview page.
- `docs-workflows` — its Workflow overview page, and its docs workflow page for the portal procedure.
- `security-workflows` — its Workflow overview page.
- `workflows-core` — [Workflow](workflow.md), for what this plugin gives the other four.

The roles are described on each plugin's Roles and phases page; this plugin's own is [Roles and phases](roles-and-phases.md).
