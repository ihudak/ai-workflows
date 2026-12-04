# Code-repo handoff — Shared Reference

**Core references.** A citation of the form `workflows-core:<name>` names a shared reference in the `workflows-core` plugin. Load it with `Skill(skill: "workflows-core:reference", args: "<name>")` — never by path: `${CLAUDE_PLUGIN_ROOT}` resolves to this plugin, which does not carry it.

Single source of truth for the step that turns finished work in a **code repository** into a commit on its own branch, pushes that branch, and opens a pull request where the host allows one: the `finish-code-branch` entry point (§2). Consumed by `/implement`, `/vuln`, and `/upgrade` — the three commands that create a branch in a code repo and write into it. It also owns how a caller moves onto the base before it cuts that branch (§2.8.1), how one unit of that work is undone before it is committed (§6): the snapshot `/vuln` and `/upgrade` take before each unit's first edit, and the revert `vuln-fixer` and `upgrade-executor` run from it — and how that machinery keeps to a run folder, where the caller keeps one (§7).

**The principle.** Work that exists only in a working tree is one `git checkout` away from gone, and a command that created the branch it was written on owns getting it committed before the run ends. Committing is local and reversible, so it is not the user's to approve. Pushing and opening a pull request leave the machine, so they are.

**Why this file exists.** `/implement` and `/upgrade` each created a branch, wrote into it, ran their gates, and then ended — leaving every change uncommitted, with nothing but the user's own memory standing between a finished implementation and a stray `git checkout`. `/vuln` did commit and open a pull request, but named no mechanics for either: no capability probe, no fallback for a host without `gh`, no defined base branch. All three are now this file's callers.

**Relationship to the other git references.** Four references, and what separates them is which repository each may write into:

| Reference | Repository | Scope |
|---|---|---|
| `workflows-core:specs-repo-git` | `$SPECS_PATH` | bookkeeping — session artifacts, cost, feedback |
| `workflows-core:phase-handoff` | `$SPECS_PATH` | phase deliverables — idea, PRD, ARD, specification, design, readiness, BRD artifacts |
| **this file** | the **code** repo (under `$REPOS_PATH`, or the working clone) | the code the run just wrote |
| `docs-workflows:finish-and-handoff` | a **docs** repo (the one `/docs-workflows:document` resolved) | a keyed documentation run's edits — squashed, pushed only on opt-in, its pull request drafted rather than opened |

This file never writes into `$SPECS_PATH` or a docs repo, and none of the others ever writes into a code repo; the two that share `$SPECS_PATH` are separated by *which paths* they stage, not by repository (`workflows-core:specs-repo-git` §2.1's bounded bookkeeping set versus the caller's own declared deliverable paths). A single run of this file's callers may execute the first three against different targets, and the outcome lines — `Specs repo:`, `Phase handoff:`, `Code repo:` — are what keep them attributable in its output.

---

## 1. Hard rules

1. **`git -C "<repo>"` always; `cd` never.** The caller may be standing somewhere else entirely — `/implement` on a multi-source run reasons about several repos at once, and a `cd` would corrupt whichever one it left.
2. **Never the default branch.** The commit lands on the run's own branch or it does not land. This entry point never commits to `main` / `master` / `develop`, and never pushes to one.
3. **Never destructive.** No `push --force`, no `push -f`, no `branch -D`, no `merge`, no `rebase`, no `reset`, no `checkout --`, no `commit --amend`, and never delete an `index.lock`. The index-only `restore --staged` and `rm --cached` that §2.2 and §2.3 run are not a `reset`: they rewrite only index entries the run itself made or this call just committed, move no ref and touch no working-tree file. §6.2's revert is not a `checkout --` either, though it does write the working tree: it touches only the paths that differ from the unit's own §6.1 snapshot, restoring each to what it held before the unit's first edit — never to `HEAD` — and removing one the unit created, so a change the user made before the run comes back with them. This entry point also never *drops* a stash: a stash the caller pushed at branch time is the user's, and §2.2 carve-out 2 says so.
4. **Never fatal.** Every failure is reported and the run's remaining phases still execute — including the caller's terminal `commit-artifacts` step, which commits a different repository.
5. **The commit is prompt-free; the push and the pull request are not.** This is the same rule as `workflows-core:phase-handoff` §1 rule 7, drawn one step later: there, nothing at all happens without consent because the deliverable is already safe on disk. Here the work is *not* safe until it is committed, and a prompt that can be answered "no" is exactly the failure mode this file was written to remove. So the commit runs unconditionally and §2.4's choice governs only what leaves the machine. **One prompt can come before it**: §2.2's secret scan, on a possible secret it cannot dismiss. That is the one thing a commit makes worse rather than safer — a secret committed is in the history, and taking it out again needs the rewrite rule 3 forbids — and the prompt fires only on a hit, so it does not become a question a user clicks through.

**The one opt-out, and it is typed rather than clicked.** `/implement` and `/upgrade` take `--no-commit`, which skips this entry point entirely and leaves the work in the tree. That does not contradict rule 5: the rule is about a prompt a tired operator clicks past at the end of a long run, not about someone who deliberately asked. A caller running under it says once, in its report, what the choice costs — the work is recoverable only on this machine, and `/document` and `/release-notes` will not find it later (`workflows-core:implementation-format` §4) — and does not argue it twice. `/vuln` has no such flag.

**Where this reference deliberately differs from its siblings.** Both `workflows-core:specs-repo-git` (§1 rule 2) and `workflows-core:phase-handoff` (§1 rule 2) forbid `git add -A` at repository scope: there, the repository holds artifacts belonging to many runs and to the user, so only enumerated paths may be staged. **This entry point stages at repository scope on purpose** (§2.2), because in a code repo the run branched off a verified-clean tree and the whole diff *is* the deliverable — staging an enumerated subset would commit part of an implementation and silently drop the rest, which is the failure this file exists to prevent. The bound is moved rather than dropped: it is the **clean-tree precondition plus §2.2's `pre_existing_dirty` carve-out** that keeps somebody else's work out of the commit — save a file whose content changed during the run, which §2.2 commits whole and names — and where that precondition does not hold, §2.2 falls back to enumeration, as the siblings do, but commits the enumerated paths as pathspecs instead of staging them: an index commit would carry whatever else the index holds, and the dirty tree that sent the run there may include somebody else's staged change (§2.2 carve-out 1). A reader who "corrects" §2.2 to match the siblings breaks this contract; a reader who carries §2.2's repository-scope staging back into either sibling breaks theirs.

---

## 2. `finish-code-branch` — the entry point

Called once per branch the run finished work on, at the point where **every** in-repo write is done — on `/implement`, including its post-implementation maintenance agents, which edit `README.md`, `CHANGELOG.md`, `CLAUDE.md`, and in-repo memory files; `/vuln` and `/upgrade` run `impl-maintenance` alone, which writes nothing. A call placed before those agents run leaves their edits outside the commit, which is the one ordering mistake this step can make.

### 2.1 Gate

Resolve the base branch (§2.8) **first** — the gate's last check needs its value. Then require all of:

1. `repo` is set and is an existing directory, and `git -C "<repo>" rev-parse --git-dir` succeeds.
2. `git -C "<repo>" symbolic-ref --quiet --short HEAD` succeeds (HEAD is on a branch, not detached), and prints a name inside `workflows-core:read-only-repos` §3's *Branch names* class. Where it prints one outside it, the gate fails with its own reason, `HEAD is on a branch whose name is outside the safe class`, naming no branch. **`--short` is required**: without it the command prints `refs/heads/<name>`, which can never compare equal to the short name §2.8 resolves, so checks 3 and 4 would both silently pass on every run.
3. That name is **not** the resolved base branch.
4. That name **equals the caller's `branch` input**. `git commit` writes to HEAD while `git push -u origin <branch>` pushes the ref *named* `<branch>`; if the two differ both succeed and the run reports a push that never happened. Mismatch is a gate failure naming both values, never a silent correction.

**Writability is not pre-probed.** Attempt the commit and let a real `Read-only file system` error be the trigger (`workflows-core:read-only-repos` §1's own secondary trigger). That file's `test -w` probe is written for a *scanner*, where it says in as many words that a false positive is benign because the agent just reads at a ref instead. Here the same probe would decide whether finished work is committed at all, and a false positive strands it — and note that a genuinely read-only mount would have failed the caller's Write/Edit tools hours earlier, so nearly every firing of a pre-probe here is a false positive.

A failed gate is reported through §3.1's `NOT committed` line and the run continues. Detached HEAD is worth naming rather than merely reporting: it is the same blocking state `workflows-core:specs-repo-git` §3.3 G0 names, for the same reason — a commit made there is reachable from no ref. Report it; never create a branch to escape it, because the branch this run was supposed to be on is not the one this step gets to choose. A branch outside the safe class is no data-loss case — a commit there is on a branch — but the commit, the push and the pull request all name it, and a command naming it would run what it holds; `workflows-core:branch-naming` §1.3 keeps the names a run cuts inside the class, so this fails only on a branch the run did not name, a `continued_branch` an earlier record gave among them. Report it, giving the user the rename to make, `git -C "<repo>" branch -m <a name inside the class>`, which names only the new one; the run itself renames nothing.

**No `origin` remote is not a gate failure.** §2.8's ladder is unresolvable without one, so checks 3 and 4 fall back to comparing HEAD against the caller's `branch` input alone, the commit proceeds, and §2.5 reports that there was nothing to push. A local-only clone is a legitimate setup and must never cost the user their commit.

### 2.2 What gets staged

**After a §2.12 unit-level commit that did not land, this step stages nothing** — its changes stay uncommitted — and the call goes straight on to §2.4 where the branch carries a commit this run's unit-level calls made, and otherwise ends on §3.1's *Commit rejected* row (§2.12).

**The precondition.** The caller is responsible for establishing, before its first file edit, that the tree held nothing it did not put there — `/implement` at Phase 1.4 step 1 and `/upgrade` at Phase 0.5 step 1 do it with an explicit dirty-tree prompt, and `/vuln` does it by capturing the porcelain set at Step 1.5, before its research reads the tree, and passing it as `pre_existing_dirty` (it never prompts, so on `/vuln` a non-empty set always takes carve-out 1 below rather than the `add -A` path). Where the tree was established clean, everything uncommitted in the repo now **is** this run's work — the same reasoning `docs-workflows:finish-and-handoff` §2 applies to the docs repo — and staging is `git -C "<repo>" add -A`.

Enumerate before staging regardless: `git -C "<repo>" status --porcelain -z --untracked-files=all`. `--untracked-files=all` is required because the default collapses an untracked directory to a single `?? dir/` line, which would hide individual files from carve-out 1's set subtraction below. **`-z` is required for the reason `workflows-core:phase-handoff` §2.3 gives** — without it git wraps any path carrying a space, a `"`, a `\` or a non-ASCII byte in double quotes and octal-escapes the non-ASCII bytes, so carve-out 1 would commit that path in its quoted form and match no file; under `-z` each record is NUL-terminated and the path is raw. **The caller's `pre_existing_dirty` capture reads the same form**, and that is not optional either: carve-out 1 subtracts one set from the other, so a quoted recorded path beside a raw current one fails to subtract and sweeps somebody else's uncommitted work in a file the run never changed into this run's commit — the one thing that carve-out exists to prevent. All three callers capture it with `-z` (`/implement` Phase 1.4 step 1, `/upgrade` Phase 0.5 step 1, `/vuln` Step 1.5).

**Each recorded path carries a fingerprint**, which is how carve-out 1 tells a path whose content changed during the run from one left as it was: for a symlink (`test -L "<repo>/<path>"`), the hash of its link text, `readlink -n -- "<repo>/<path>" | git -C "<repo>" hash-object --stdin`, since `hash-object` given the path reads the file the link points at; for a regular file, `git -C "<repo>" hash-object --no-filters -- <path>`; and `-` for anything else, a deleted path or a directory such as a nested repository included. One path per call, because a `hash-object` call naming several fails whole on the first it cannot read. Carve-out 1 takes each fingerprint again the same way at commit time, and a recorded path that carries no fingerprint counts as unchanged. **A changed fingerprint shows that the content changed, not who changed it**: an edit somebody else makes in the tree during the run reads the same as one the run made. A change of mode alone, or of a submodule's checked-out commit, is not seen at all, so such a path counts as unchanged. **Of this section's callers' reads, these are taken with `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/tree-snapshot.py" snapshot --dir "<repo>"`**: the three callers' `pre_existing_dirty` captures; `/implement`'s Pre-Phase 3.5 re-read and its two reads around each check run; and `/vuln`'s read before each later CVE and its Step 3.9 tree test. The script reads the porcelain set this section enumerates and fingerprints each path it names by this recipe, byte for byte, one path per call, so its fingerprint of a path and the one this section takes of it are the same value. This section's own reads at commit time — the enumeration above and carve-out 1's fingerprint, one recorded path per call — stay as written, and §6.1's snapshot is a git tree, not one of these reads.

**The run set** is what changed during this run: the current porcelain set, less every recorded path whose fingerprint is unchanged, and less each **no-change record** — a ` D` or `AD` record for a path `HEAD` does not hold (`git -C "<repo>" cat-file -e HEAD:<path>` fails), which is an intent-to-add entry for a file since removed, or a new file staged and then deleted. It also leaves out every recorded path whose captured record had `D` in its first column — a deletion staged in the index — whatever its fingerprint: a pathspec commit takes the path's work-tree state, so committing it would undo that deletion rather than carry it, and §3.1's *A staged deletion kept* append names it where its content changed during the run. On a run that recorded nothing it is the whole porcelain set less the no-change records. Take each record whole: a rename or copy record (`R` or `C` in either column) carries two NUL-terminated paths, the new one then the original, and both are paths of the set. Subtract path by path, never record by record, so a rename record pairing somebody else's new file with a path the run deleted keeps the run's deletion in the set — save where both halves of a rename record were recorded, a rename the user had made: those two go together, subtracted where neither fingerprint changed, and kept, the rename committed whole, where either did. A copy record (`C`) is subtracted path by path like any other, since its source is no part of the copy. A move the user had not staged is no record pair at all — ` D` beside `??` — so its halves are judged apart too: where the run changes the moved file, the commit carries it as new and leaves the original in `HEAD` until the user commits its deletion. Carve-out 1 commits this set; `/implement` reads it for Phase 4's diff capture and the Phase 5 report's file list, and `/vuln` for its tree check between CVEs and its hand-off test.

**A recorded path that a commit of this run has carried is retired**: the caller drops it from `pre_existing_dirty` for every later call of the run (a later §2.12 unit, `/vuln`'s next CVE), since its content is committed state from then on and any later change to it is the run's own.

Three carve-outs:

1. **`pre_existing_dirty` is non-empty.** The precondition does not hold, and `add -A` would sweep somebody else's uncommitted work into this run's commit. Commit the run set by enumeration instead, as pathspecs (§2.3's `-- <paths>` form), never staged into the index first: an index commit would also carry whatever else the index holds, somebody else's staged change included, and a per-path `git add` of a path already removed from the index (a `git rm`, or a `git mv`'s original) exits 128. Drop each no-change record that is not a recorded path — the run's own — from the index, `git -C "<repo>" rm --cached -q -- ':(literal)<path>'`, so a staged copy the run left behind does not outlive it; a recorded one is the user's, and stays as they left it. A new file in the set is made known to git first, `git -C "<repo>" add -N -- ':(literal)<path>'`. `rm --cached`, `add -N`, §2.3's commit and its `restore --staged` name each path with `:(literal)`, since a porcelain path can begin with `:`, which git otherwise reads as pathspec magic; never the global `--literal-pathspecs`, which every commit hook would inherit, its own globs then matching nothing. `cat-file`, `hash-object` and `readlink` take the path bare: none of them reads a pathspec. **A recorded path in the run set is committed whole**, with the other half of its rename where it has one: its content changed during the run, a change inside that file cannot be separated from what was there before, so its earlier changes go with it, and §3.1's *Pre-existing dirty paths committed* append names it rather than deciding it silently. A path the run changed back to what it held has an unchanged fingerprint and is left out: the run's net change there is none.

   This is a **rule, not a prompt.** An earlier draft asked the user to choose between enumeration, whole-tree staging, and skipping the commit; that reintroduced exactly the "prompt that can be answered no" §1 rule 5 exists to remove, offered a skip option that contradicts the unconditional commit, and fired once per unit in a loop. Leaving out what did not change and committing whole what did is the safe answer in every case — the first keeps somebody else's work out of the commit, the second keeps the run's in — so it is taken without asking, and the §3.1 line reports both.

2. **A stash the caller pushed.** Never restored here and never dropped. It stays where it is and §3.1's line names it, because a stash nobody mentions is a stash nobody remembers.

3. **Temp files are already out of reach.** Every caller writes its diffs, claims files, and scan summaries outside any repo tree — to `mktemp -t …` files, or into its run folder where it keeps one (§7.7; `${CLAUDE_PLUGIN_ROOT}/references/context-management.md`, **Hand off by file, not paste**) — specifically so `add -A` cannot pick them up. This step does not re-verify that; a caller that writes a temp file inside the tree breaks this step's staging, which is why the rule sits in the callers.

**A `git add` git refuses** (a held `index.lock`, a full disk) is a unit that did not land too: what §2.3 and §2.12 say of a rejected commit holds for it, save that its changes are in the working tree, perhaps partly staged, rather than staged, as after an `add -A`.

**Nothing to commit** — on the `add -A` path, the index holds nothing to commit after it (`git -C "<repo>" diff --cached --quiet` exits 0), a change the run staged itself with `git mv` or `git rm` included; under carve-out 1, the run set is empty. Never run §2.3 with an empty `--` list: `git commit --` with no path commits whatever the index holds, somebody else's staged change included, or fails with `no changes added to commit`. Do **not** emit a line here — §3.1 allows exactly one per call, and this path continues. If the branch carries commits this run made earlier — the §2.12 split form; on `/implement`'s resume, the commit the run it resumes made, which `/implement` has proved that run's own and its Phase 4.6 adopts as this run's; or, where the caller keeps a run folder, the commit an earlier session's attempt at this same call made (§7.6) — proceed to §2.4 and report the run's outcome from the pushing rows. If it carries none, the call ends and §3.1's `no changes to commit` row is the line. An `/upgrade` component already at its target version, or a re-run that changed nothing, both land here legitimately.

**The secret scan — last, just before §2.3.** Once the call has something to commit, run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/secret-scan.py" --repo "<repo>"` on the `add -A` path, which reads the staged diff, or, under carve-out 1, the same with `-- <path> …` appended, one argument per enumerated path, after the `add -N` above, which reads those paths against `HEAD`. It reads only the lines the commit adds and the names of the files it adds or changes, so a secret already in the history is not reported again. Each possible secret prints as path, line, rule and a masked preview — a token's first four characters, its public format prefix, and its length; a password's or a URL's credentials' length alone; never the value — after it has dismissed and counted placeholders, environment-variable references and lines carrying a `gitleaks:allow` or `pragma: allowlist secret` marker. It looks for private-key blocks, cloud and SaaS token formats, three-part JWTs, credentials inside a URL, a credential-named key assigned a literal, and an added `.env`, keystore or credentials file.

- **Exit 0** — no hit: go on to §2.3.
- **Exit 1** — show its output verbatim, then ask:

      choices: ["Stop — leave it uncommitted so I can remove it (Recommended)", "Not a secret — commit it"]

  *Stop* is a commit that did not land — §3.1's `<who>` is `the secret scan, at your request`, and its `<reason>` the hits' paths and lines — so §2.3's rejected-commit rules, §2.12's for a split and the caller's own for a loop all hold for it as for a hook's rejection. On the `add -A` path, first unstage everything this call staged — `git -C "<repo>" restore --staged -- :/` (`git -C "<repo>" rm --cached -r -q -- :/` on a branch with no commit yet), safe because the precondition made everything in the index this run's own — so the staged copy that still holds the secret is not what a plain `git commit` takes once the user has edited the file, and no half of a rename is left staged without the other; the work stays in the working tree. *Not a secret* goes on to §2.3, and §3.1's line carries the *Possible secrets committed* append. Ask on every call that finds a hit — each unit's hits are new ones — never caching the answer as §2.4 caches its choice.
- **Exit 2, or no `python3`** — the scan did not run. §2.3 goes ahead (§1 rule 4), and §3.1's line carries the *Secret scan not run* append.

A hit's value is never written anywhere — not into the commit message, the pull-request body, the run's report or a specs-repository artifact. The masked preview is the most any of them carries.

### 2.3 Commit

**Subject.** Every commit this entry point makes ends with `[<key>]` where the run resolved a key, and carries a `Work-Item: <workitem_key>` trailer where that key's folder has one — `workflows-core:implementation-format` §3, this plugin's own documented convention, binding on all three callers. **This is where the plugin writes that convention rather than merely teaching it.**

Everything the convention leaves open comes from the repository, never from habit: read `git -C "<repo>" log --oneline -20` and match what it shows. The log decides the subject's style, never a trailer: `Work-Item:` comes from the `workitem_key` input alone (§2.11), and a trailer an earlier commit carries is never copied. A conventional-commits log gets `feat:` / `fix:` / `chore:` matching the type the run's own branch prefix already expresses (`workflows-core:branch-naming` §2.4 lists each command's fallback prefix, but a repo with its own documented convention may have supplied a different one — read what the run resolved, not the fallback table); a log with no discernible convention gets a plain imperative subject. A caller with a full template of its own overrides this paragraph — `/vuln`'s "Git Workflow → Commit message" is the one that exists today — and passes it as `commit_template`.

**A run with no key writes no suffix.** `/implement` in direct mode and `/vuln` on a bare `CVE-ID` both resolve no folder; the subject is the bare imperative and the trailer is absent. Never invent a key to satisfy the convention — the scan in `workflows-core:implementation-format` §4 searches for tokens the run already holds, and a minted one matches nothing.

**Body.** What changed and why — one line per notable item — plus the review verdict where the caller has one, and the test result where the caller ran tests. **Trailers.** `Co-Authored-By: Claude <noreply@anthropic.com>`, plus `Work-Item:` where the folder supplies one; a caller's own template may add more. This diverges from `workflows-core:specs-repo-git` §1 rule 6, which forbids the trailer, and follows `workflows-core:phase-handoff` §1 rule 6 instead, for the same reason: a bookkeeping file is plugin-generated, and code is authored.

**Write the whole message to a file and commit with `-F`:**

    git -C "<repo>" commit -F <msg-path>

Under §2.2's carve-out 1, run it as one commit, `git -C "<repo>" commit -F <msg-path> -- ':(literal)<path>' …`, with one `':(literal)<path>'` argument per enumerated path: git then commits those paths' work-tree state, read literally, and nothing else the index holds. Where git ends it with `nothing to commit` (exit 1), every path's work-tree state is already what `HEAD` holds: that is §2.2's *Nothing to commit*, never a commit git failed to write. **Then bring the index back in step with the new `HEAD`.** A pathspec commit runs the `pre-commit` hook against a temporary index, so a file the hook fixes and re-stages, adds, or removes is committed while the real index keeps the old entry: a reverting copy, a staged deletion of the file it added, or the file it removed (measured on git 2.43: `MM`, `D ` beside `??`, and `AD`). Just before the commit, read what the index already holds staged, `git -C "<repo>" diff --cached --name-only -z --no-renames`. Once the commit lands, read the paths it carries, `git -C "<repo>" diff-tree --no-commit-id --name-only -r -z --root --no-renames HEAD`, and the paths whose index entry now differs from `HEAD`, the same `diff --cached` again. Over the paths on both of those two lists, less every path the first read listed that the commit's own pathspecs do not name — a change somebody else had staged, left as they staged it — run `git -C "<repo>" restore --staged -- ':(literal)<path>' …`, and run nothing where none is left. Never over the commit's whole list: a path the commit deleted is in neither `HEAD` nor the index, and one pathspec that matches nothing fails the whole `restore`, which then restores nothing.

`<msg-path>` is a `command mktemp -t dw-commit-msg-XXXXXX` path **outside any repo tree** (§5). This is `workflows-core:phase-handoff` §2.7's rule applied to the commit message, and it is not stylistic: `-m "…"` inside a double-quoted shell string command-substitutes `$(…)` and backticks before git ever sees the text, and `/vuln`'s template interpolates an NVD CVE description — free text, routinely containing shell metacharacters and version expressions — straight into it. `/upgrade` interpolates component names and `/implement` a free-text summary, with the same exposure. `-F` also preserves the multi-line body and trailer that `-m` would mangle.

**Remove `<msg-path>` once the commit has been made** — `command rm -f -- "<msg-path>"`, `command` because the Bash tool's shell carries the user's aliases and an `rm -i` of theirs would ask, be answered no from that shell's empty standard input, and leave the file. Nothing else removes it: it sits in the session's scratchpad directory where the session names one, else under the system's temporary directory, where no later step of the run and no later run looks. A rejected commit keeps its file until the run has recorded the failure, then removes it too: the commit is not retried here, so nothing re-reads the path.

Never `--amend` (§1 rule 3): an amend rewrites a commit that may already be pushed, and this step is reachable more than once per run.

**A rejected commit is a reported failure, never a silent one.** A `pre-commit` / `commit-msg` hook can reject the commit; the changes then stay staged — or, under §2.2's carve-out 1, which stages nothing, in the working tree. A commit git itself fails to write (a signing failure, an unset author identity) leaves them the same way, and everything this paragraph and §2.12 say of a rejected commit holds for it, with git's error in place of the hook's output. Do not retry, do not bypass with `--no-verify`, and do not proceed to the next unit as though the commit landed — a later unit's §2.2 would fold this unit's diff into that unit's commit under the wrong message. Record the failure and the hook's output or git's error; in the §2.12 split form the caller reports it in its own per-unit results table, and the terminal call's §3.1 line names the unit that failed to commit where an earlier unit committed, and is otherwise the *Commit rejected* row (§2.12).

### 2.4 The consent choice

Asked **after** the first successful commit, and presented verbatim — order, wording, and the `(Recommended)` marker are not the caller's to change:

    choices: ["Push the branch and open a pull request (Recommended)", "Push the branch only — no pull request", "Neither — the commit stays on this machine"]

There is deliberately no `Cancel`: the commit has already happened, so there is nothing left to cancel, and the third option *is* the decline.

**Asked once per run, then reused** — record it as `code_handoff_choice`. `/vuln` finishes one branch per CVE and `/upgrade` commits once per component; re-asking would turn a single decision into one per unit of work, which is how a prompt becomes something a user clicks through without reading.

**Two triggers re-ask, and only these two.** First, **the `clean_finish` this call carries differing from the one the recorded answer was given under — in either direction.** `true` → `false` because the user authorised pushing reviewed work, not blocked work; `false` → `true` because declining on a blocked first unit and thereby silently withholding nine clean ones is just as wrong, and a rule written over one direction ships exactly that. **A re-ask replaces the record**: the new answer becomes `code_handoff_choice` and is stamped with the flag *it* was given under, which is what every later unit then compares against. Without that the first answer stands for the whole run and every later unit differing from it asks again, which is one per unit — the cost this section's caching exists to avoid, reintroduced by the widening rather than avoided by it. **The comparison is against the flag the *answer* was given under, never against the previous unit's**, which buys a **clustered** batch its saving and nothing more: `false, false, true, true, true` asks twice over five units. A strictly alternating batch does ask once per unit, and that is not a cost being smuggled past — there every unit genuinely is a new question, and the alternatives are pushing blocked work under an answer given for clean work or withholding clean work under an answer given for blocked. Second, a change of `repo`. Re-asking names the trigger so the user knows why they are being asked twice.

### 2.5 Push

**Only where the branch carries a commit this run made** — §2.3's, or an earlier call's (§2.2, §2.12) — and as a command of its own, run once the commit's exit status has been read: never chained after the commit in one command line, and never after a construct that swallows its failure (`rc=$?`, `|| true`, `;`), for the reason `workflows-core:phase-handoff` §2.5 gives. Where this call's commit did not land (§2.2, §2.3) and the branch carries no other commit of this run, the call ends on §3.1's *Commit rejected* row and nothing is pushed — under a §2.4 answer reused from an earlier call too, which would otherwise push a branch holding none of this call's work.

`{ git -C "<repo>" push -u origin <branch> 2>&1; printf 'push exit %s\n' "$?"; } | python3 "${CLAUDE_PLUGIN_ROOT}/scripts/run-state.py" redact-text || printf 'push output not shown: the redaction helper could not run\n'`. **Git's output is read only as `run-state.py redact-text` prints it** — `redact_text`, which the script holds byte for byte as `workflows-core`'s `scripts/specs-git.py` holds it, this plugin being unable to reach that script — since an older git or a transport helper can print origin's URL whole, credential and all; never run the push bare, nor quote its output any other way. The push's exit status is the number on the output's last line, `push exit <n>`, never the call's exit status. Where the call prints `push output not shown` instead, or its last line is `[the rest of this output, past 65536 characters, is not shown]` — the redaction reads at most that much, so the line after it never shows — read how the push ended from `git -C "<repo>" rev-parse --verify --quiet refs/remotes/origin/<branch>`: the commit the push carried there is a push that landed, anything else one that failed. Never force. **A failed push's `<reason>` in §3.1's *Push failed* row is `git exited <n>`, `<n>` that exit status, or `git's output not shown` where no `push exit` line shows — never a line of git's output**; the push's own output, redacted, above the line, says the rest. Where git cannot write the repository's `.git/config` — a container that mounts it read-only — `-u` cannot record the upstream: git exits 0, prints `could not write config file` or `could not lock config file` (and may still announce that the branch is "set up to track"), and records no upstream. That is not a failed push and needs no investigation: the exit status and the `-> <branch>` line are the outcome §3.1 reports, and nothing in this reference reads the upstream.

- **No `origin` remote** → nothing to push; the call ends and §3.1's `no origin remote` row is the line (§2.1 already established this is not a failure).
- **Non-fast-forward rejection** → reported, never resolved by rebasing, resetting, or forcing. The branch is the run's own, so this means somebody else pushed to it; that is a human's call. Server-side rejections (protected-branch pattern, `pre-receive` hook, size or LFS limits) report the same way, through §3.1's `push FAILED (<reason>)` row.
- **A failed push never undoes the commit and never starts a retry loop.** The commit is the durable half and it survives every push failure — which is the whole reason §1 rule 5 puts it first.
- **Push only, on a blocked run.** Where §2.4's answer was *Push the branch only* and `clean_finish` is false, the push may just have put blocked work on a pull request already open for `<branch>`, and §2.6, which that answer skips, is where one is found. So once the push has landed, derive `<owner_repo>`, run the `gh auth status` check and test the slug, all as §2.6 does, then run its probe. Where it finds one open, write the body file as §2.7 does, §2.9's banner its first line — that answer skipped §2.6, so nothing has written it yet — then turn the pull request back into a draft and post that file on it, exactly as §2.6's blocked-run paragraph says, and report through that paragraph's *run blocked* existing-PR row. Where it finds none, nothing more is done — no pull request is opened — and the line is §3.1's *Pushed, no PR requested* row. Where the probe cannot run — `gh` absent or unauthenticated, the slug test failing, or the probe failing — say so: that row carries the *Open pull request not checked* append.

### 2.6 Open the pull request

**First, probe for an existing pull request** — a re-run against a branch that already has one is ordinary, not exceptional:

    gh pr list -R "<owner_repo>" --head <branch> --state open --json number,url,isDraft

One already open ⇒ the push in §2.5 has already updated it. Report it through §3.1's *pushed to existing PR* row — not the rows for a pull request this run opened, which would assert something that did not happen (§2.10) and would leave that row reachable by nothing — and do **not** call `gh pr create`, which would fail on the duplicate and send the run down §3.2 telling the user to open a pull request that exists. This is `workflows-core:phase-handoff` §3.5's primitive, applied here.

**Where `clean_finish` is false (§2.9), that push has just put blocked work on a pull request somebody may merge**, so mark it as §2.9 marks one this run opens. Run `gh pr ready <num> --undo -R "<owner_repo>"`, which turns it back into a draft, or leaves it one where it is a draft already. Then run `gh pr comment <num> -R "<owner_repo>" --body-file "<body-path>"`, posting the body file §2.7 writes, whose first line is §2.9's banner — whether or not the first command succeeded, since the banner is what a reader sees where the draft flag could not be set. Neither is retried, and a failure of either undoes nothing. §3.1's *run blocked* existing-PR row reports it, in place of the plain *pushed to existing PR* row, with an append for each command's outcome.

**Where `clean_finish` is true and the pull request the probe finds is a draft** (`isDraft`), perhaps from an earlier blocked run, report it on the plain *pushed to existing PR* row with the *Still a draft* append, and do nothing more. **Never mark it ready here**: a draft may carry an earlier run's DO-NOT-MERGE banner, and whether its blocking facts are resolved is a person's call.

A `gh pr create` that exits 0 but prints nothing parseable as a number or URL is **not** treated as a failure — the pull request very likely exists, and falling back to §3.2 would tell the user to open a second one. Report it with the dedicated §3.1 row instead.

Otherwise derive the repository and create it. Run the cheap `gh auth status` pre-check first, bounded — `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/bounded.py" 15 gh auth status` — purely so a missing login reports as a login problem rather than a raw `gh` error, then supply every argument that would otherwise make `gh` prompt — the plugin must never block on an interactive editor:

    url=$(git -C "<repo>" remote get-url origin)
    case "$url" in *$'\n'*|*$'\r'*) url= ;; esac
    host=$(printf '%s' "$url" | sed -E 's#^[a-zA-Z][a-zA-Z0-9+.-]*://##; s#^[^/]*@##; s#[:/].*$##')
    slug=$(printf '%s' "$url" | sed -E 's#^[a-zA-Z][a-zA-Z0-9+.-]*://##; s#^[^/]*@##; s#^[^/:]+(:[0-9]+)?[/:]##; s#/+$##; s#\.git$##')
    case "$url" in
      http://*|https://*) ;;
      *) case "$host" in
           github.com) ;;
           [A-Za-z0-9]*) real=$(ssh -G "$host" 2>/dev/null | awk '$1=="hostname" {print $2; exit}')
                         case "$real" in ssh.github.com) host=github.com ;; ?*) host=$real ;; esac ;;
         esac ;;
    esac
    case "$host" in github.com) owner_repo="$slug" ;; *) owner_repo="$host/$slug" ;; esac

    gh pr create -R "$owner_repo" --base <base> --head <branch> \
                 --title '<title>' --body-file "<body-path>" [--draft]

**`<title>` is free text, so it goes in single quotes**, each `'` it holds written `'\''`: inside double quotes its backticks and `$(…)` would be command-substituted before `gh` saw it. §3.2's command quotes it the same way.

**An SSH host alias is resolved before the host is kept** — the same rule as `workflows-core:phase-handoff` §2.6.1's `owner-repo`. An scp-like or `ssh://` remote may name a `Host` alias from `~/.ssh/config` — `git@github-ig.com:owner/repo.git`, whose `HostName` is `github.com` — which only ssh knows: `gh` reads `-R` as a real host, so `github-ig.com/owner/repo` failed every `gh` call with `error connecting to github-ig.com` while the push over the same alias succeeded (measured). `ssh -G <host>` prints the configuration ssh would use and connects to nothing; its `hostname` line is the real host, and the host itself where no alias applies. An `http(s)://` remote names a real host and is left alone, and so is `github.com` itself, which GitHub's documented port-443 setup (`Host github.com` / `Hostname ssh.github.com`) would otherwise rename; a resolved `ssh.github.com` reads as `github.com`. Only a plain hostname is passed to `ssh`, so the remote's text can never reach it as an option; and where `ssh` is absent or prints no `hostname`, the host stands as written.

**The host is kept, not stripped.** `gh -R` accepts `[HOST/]OWNER/REPO`, and `gh auth status` succeeds whenever the user is authenticated to *any* host — so a bare `OWNER/REPO` derived from a GitHub Enterprise remote resolves against **github.com**, silently targeting an unrelated public repository if one happens to sit at that path. Only `github.com` may drop the host. Validate the slug against `^[^/]+/[^/]+$` before calling `gh`; anything else (a Bitbucket `scm/proj/repo`, a nested GitLab group) is not a `gh` target — skip to §3.2.

**Nor is a URL from which the expressions would take part of a credential** — skip to §3.2, naming no `owner_repo` — where the URL, its scheme stripped, holds an `@` anywhere after its first `/` — failing closed, with no exception, since a password or token holding a raw `/`, however many, whose text the expressions would read as the host and the slug, cannot be told from a path by its text; so an `@` in a path, as in `https://git.example.com/acme/repo@v2.git`, is refused too, and its pull request is opened by hand. **Nor is one whose host, after the alias resolution, is not DNS labels** — letters, digits and inner hyphens, joined by dots. **Nor is one holding a line break**, which the expressions read line by line, so that a password's part after the break would read as the slug: the block's `case` line empties such a URL, whose slug then fails the validation below. A local path — a `file://` URL, or a URL with no scheme that starts with `/`, `./` or `../`, or holds no `:` — takes neither of the first two refusals, since git sends no credential for one. These are the refusals `workflows-core:phase-handoff` §2.6.1's `owner-repo` makes where it resolves the alias, as this block does, stated here because this block is a copy of its own.

The `sed` expressions strip, in order: a scheme (`ssh://`, `https://`), a `user@` — the text through the last `@` before the first `/`, so a password holding an `@` leaves no part of itself in the host — and a host with an optional `:port` terminated by `/` **or** `:` (the scp-like `git@host:Org/repo` form uses a colon), then a trailing slash and the `.git` suffix. Verified against `git@host:Org/repo.git`, `https://host/Org/repo(.git)`, `https://user@host/Org/repo.git`, `ssh://git@host/Org/repo.git`, `ssh://git@host:7999/proj/repo.git`, `git@ghe.corp:Team/repo.git`, and a nested `group/sub/repo`. A two-expression form matching only `git@host:` or `https://host/` passes an `ssh://…` URL through **unchanged** — do not simplify it back.

**Capability probe, not host classification.** Try the call; on any failure fall back to §3.2. Push authority and pull-request authority are independent — push runs over SSH with a per-repo key, `gh` runs over the API with a token, and the same account can have write access to one repository and read access to another. No hostname test can detect that mismatch, which is why `docs-workflows:finish-and-handoff` §4's host classification is right for choosing *instructions* and insufficient here.

`gh` wraps the API rather than calling it over HTTPS, which is what the zero-direct-API rule permits.

### 2.7 The title and the body file

Title: the commit subject of §2.3 — on a §2.12 terminal call, which makes no commit of its own, the caller's `title`, written the way §2.3 writes a subject.

Body: **written to a file** — `<body-path>`, a `command mktemp -t dw-pr-body-XXXXXX` path outside any repo tree — never passed inline, which would break on newlines and quoting. The same file is what §3.2 names when `gh` is unavailable, so the user pastes the identical body — banner included — into the web UI.

**What the body holds.** Four sections, in this order, rendered from `body_facts`, with no preamble: on a `clean_finish: false` run §2.9's banner is the body's **first line**, and otherwise its first heading is — save where a template resolves (below), which keeps its own opening first, under the banner where there is one.

1. `## Summary` — what changed, one line per notable item, and the files changed: the paths the run's commits on this branch carry, read from git (`git -C "<repo>" show --no-show-signature --name-status -z --format= <sha>` per commit this run made), never an agent's own list. Where the branch also carries commits this run did not make — any that `origin/<base>..HEAD` lists besides its own, unpushed commits on a local `<base>` included — the Summary names them (`git -C "<repo>" log --no-show-signature --format='%h %s' origin/<base>..HEAD`, less this run's) as part of the pull request this run neither made nor reviewed, and Merge danger weighs them.
2. `## Evidence` — a **Before** and an **After**, each taken only from what the run observed: the caller's baseline against its verification, and on a bug fix the failing reproduction against the passing test. Where the run has no before or no after — tests the operator skipped, a verification that could not run — the section says which, and why. "Tests pass" alone is a claim, not a before and an after. On a bug fix with a confirmed cause (`${CLAUDE_PLUGIN_ROOT}/references/bug-diagnosis.md` step 6), the section also names that cause.
3. `## Merge danger` — the **door**, with one line of why, and the **blast radius**, with one line of what breaking would look like:
   - **Door: one-way** where the change includes a step that reverting its commit does not undo — a migration that drops or rewrites data, removing a public contract that consumers outside the repository use, writing persisted data in a new format, or anything that ships outward (sends, publishes, deletes); **two-way** otherwise. **Where the run cannot tell, one-way**, with the reason: the door is the run grading its own change, and the uncertain case is the one a reader should slow down on.
   - **Blast radius** — a short phrase naming what breaks if the change is wrong: an API's consumers, a data store, a screen, the build.
4. `## Review` — the run's classification; the reviewer verdict and triage summary where the caller has them, or, where no review ran, that none did and why; and every review finding the caller did not apply, with its severity.

**The repository's own template wins**, resolved and filled per `workflows-core:phase-handoff` §2.7.1 in `<repo>`: the four sections above are the caller's own body, in that order, and §2.9's banner, where there is one, is its required first line. Where §2.7.1's rung 2 finds several templates and resolves none, the body is written as above and its last line says so. Here the body replaces the template on both paths §2.7.1 names: `gh pr create --body-file` (§2.6), and the body §3.2 has the user paste.

**Remove `<body-path>` once `gh pr create` has read it**, or §2.6's `gh pr comment` on a pull request already open — `command rm -f -- "<body-path>"`, as §2.3 removes the message file and for the same reason. **This file is this reference's one exception to that rule**, and §3.2 is why: where the fallback text names it, the user opens the pull request by hand afterwards, from that path, so the run leaves it and the report names it. It is kept on that path alone; where the run opened the pull request, found one already open on a clean run, commented on one or tried to, or never reached §2.6 at all, nothing names the file again and it goes.

### 2.8 Resolving the base branch

In order, stopping at the first that succeeds — never assume `main`:

1. `git -C "<repo>" symbolic-ref --quiet --short refs/remotes/origin/HEAD` → strip the leading `origin/`; what remains is the name. `--quiet` is required, or a clone whose `origin/HEAD` is unset leaks `fatal: ref refs/remotes/origin/HEAD is not a symbolic ref` into the run's output. **Before any command names it, the name must be in the safe class**, `^[A-Za-z0-9_][A-Za-z0-9._/@+-]*$` (`workflows-core:read-only-repos` §3, rung 1, states why and how to test it without writing the name into a command); otherwise go on to rung 2, and never print the name. **The rung succeeds only where `git -C "<repo>" rev-parse --verify --quiet origin/<name> >/dev/null` also succeeds for that name**; otherwise go on to rung 2. A remote that renames its default branch — `master` to `main` — and a clone that then fetches with `--prune` leave `origin/HEAD` naming the branch the remote deleted: the command still prints `origin/master` and exits 0, and taking it would hand `gh pr create` a `--base` the remote no longer has, where rung 2 finds `main`.
2. For `main`, then `master`, then `develop`: `git -C "<repo>" rev-parse --verify --quiet origin/<name> >/dev/null` — and on success take **`<name>`**, never the command's output.

**The `main`/`master`/`develop` probes are existence tests, not name sources.** `rev-parse` prints a 40-character SHA, so a caller that uses its stdout gets a SHA: `git switch <sha>` detaches HEAD — the state §2.1 treats as blocking — and `gh pr create --base <sha>` is rejected outright. Redirect the output and use the literal name you probed.

An exhausted ladder (or no `origin`) means no pull request can be opened: report it through §3.1 and skip §2.6.

### 2.8.1 Moving onto the base before a branch is cut

A caller that cuts its branch from the base §2.8 resolved — `/implement`'s fresh start and a HEAD already on `<base>` (its Phase 1.4 step 2), `/upgrade`'s **Branch from `<base>`** and a HEAD already on it (its Phase 0.5, before its planning reads the tree), each CVE `/vuln` starts from the base (its Step 1.5 for the first, before its research reads the tree, and its Step 3 for each later one), and, in `/implement` and `/upgrade`, a HEAD that holds no work of its own (step 5) — moves onto it by this rule, which **never moves the user's local `<base>`** and runs no pull. Outside the specs repository, a local `<base>` its counts show strictly behind `origin/<base>` is never branched from: HEAD moves to `origin/<base>`'s commit instead. A local `<base>` ahead of it or diverged from it, one strictly behind it in the specs repository, or one whose counts could not be read keeps the switch and is named (step 3).

1. **The ref it measures against is `origin/<base>` as this clone last fetched it.** A caller that refreshes it first — `/vuln` and `/upgrade`, once per run, where they resolve the base; `/implement` fetches in its own Phase 1.4 step 2 on a keyed run, and a direct run fetches nothing — runs `out=$(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/bounded.py" 30 git -C "<repo>" fetch --quiet origin 2>&1); rc=$?; printf '%s\n' "$out" | python3 "${CLAUDE_PLUGIN_ROOT}/scripts/run-state.py" redact-text || printf 'fetch output not shown: the redaction helper could not run\n'; printf 'fetch exit %s\n' "$rc"`, refs only, on a writable clone (`workflows-core:read-only-repos` §1) — git's output read only as `run-state.py redact-text` prints it, for the reason §2.5's push gives, and the fetch's exit status the number on the last line, `fetch exit <n>`, `124` where the cap ended it. Where the clone is read-only, or the fetch fails or times out, it prints `origin read as last fetched — <read-only mount, the first line of the fetch's redacted output that names the error (git exited <n> where that output was not shown), or the timeout>`, carries it into its final report, and goes on: a fetch that fails never stops the run.
2. **Count.** Where a local `<base>` exists (`git -C "<repo>" rev-parse --verify --quiet refs/heads/<base>`), count what each of the two holds that the other lacks: `git -C "<repo>" rev-list --count origin/<base>..refs/heads/<base>`, `<ahead>`, and `git -C "<repo>" rev-list --count refs/heads/<base>..origin/<base>`, `<behind>`.
3. **Move, by the first of these that holds:**
   - **No local `<base>`, or one equal to `origin/<base>`** (`<ahead>` and `<behind>` both `0`) → `git -C "<repo>" switch --no-guess <base>`, save where HEAD is on it already, which needs no move. It takes the name, which `git switch` accepts where it refuses an `origin/<name>` ref. Where no local `<base>` exists, make it first, with no configuration write, `git -C "<repo>" branch --no-track <base> origin/<base>`, then set its upstream best-effort, `git -C "<repo>" branch --set-upstream-to=origin/<base> <base>`, whose failure — a `.git/config` that cannot be written — moves nothing and stops nothing; then switch. A switch left to make the branch takes git's `--guess`, which writes the upstream as it switches, and where `.git/config` cannot be written — a container that mounts it read-only — git creates the branch, moves the index and the working tree onto its tree, then fails on that write and exits 1 with HEAD where it was (`workflows-core:read-only-repos` §3, *A switch never makes the branch*), which step 4 would report as a refused move over a working tree holding a staged reversal of HEAD's branch.
   - **A local `<base>` strictly behind `origin/<base>`** (`<ahead>` `0`, `<behind>` above it), in a repository that is not the specs repository → `git -C "<repo>" switch --detach origin/<base>`, which puts HEAD on `origin/<base>`'s commit, detached, and moves no local ref. The caller's `git checkout --no-track -b` then cuts the branch from there, and every stop and question that names where HEAD stands before it says `detached at origin/<base> <its short commit>`.
   - **Otherwise** — a local `<base>` carrying commits `origin/<base>` lacks, ahead of it or diverged from it; one strictly behind it in the specs repository; or a count that failed → `git -C "<repo>" switch <base>` all the same, save where HEAD is on it already, and print `Branching from the local <base>, <ahead> commit(s) ahead of origin/<base> and <behind> behind it (origin/<base> as last fetched) — the local <base> was left as it stands.`, git's error in place of the counts where a count failed, which the caller carries into its final report. The specs repository keeps the switch because a detached HEAD there would make a stop's closing `commit-artifacts` commit on a detached HEAD, reachable from no ref (`workflows-core:specs-repo-git` §3.7), and because its default branch is the specs preflight's to catch up, which it does wherever HEAD stands on it (§3.4), so a run already on `<base>` there meets it caught up. **The specs repository is the one `$SPECS_PATH` is the top level of**: `$SPECS_PATH` is set and is a directory, `git -C "$SPECS_PATH" rev-parse --show-toplevel` prints what `git -C "<repo>" rev-parse --show-toplevel` prints, and `git -C "$SPECS_PATH" rev-parse --show-prefix` prints nothing — `/implement`'s Phase 0 test, whole and on purpose. With `$SPECS_PATH` unset or empty no repository is the specs repository, its first condition failing before either `git` call runs, since `git -C ""` reads the working directory and would take the code repository for it; and a specs tree nested deeper in the repository is not it, since `workflows-core:specs-repo-git` §3.1 sets `specs_git: misrooted` there, under which neither `commit-artifacts` nor the preflight writes, so neither reason holds and the move is the ordinary one.
4. **A move git refuses** — an uncommitted change it would overwrite — is reported with git's error and the paths it named, and the caller stops as its own rule for a refused switch says: no branch is cut from the HEAD the move was to leave. A refused move has moved nothing; where step 3 made a local `<base>` for it, that branch stays at `origin/<base>`, holding nothing of the user's.
5. **A HEAD that holds no work of its own is moved the same way, asking nothing.** That is a HEAD not on `<base>` whose commits `origin/<base>` all holds — the caller's `git log origin/<base>..HEAD` read is empty with exit 0 — and that is strictly behind it, `git -C "<repo>" rev-list --count HEAD..origin/<base>` above `0`: an old merged branch, or a detached old commit. Outside the specs repository it moves as step 3's second bullet does, onto `origin/<base>`'s commit, detached, with step 4's refusal. In the specs repository it stays, for the reason step 3 gives, and prints `Branching from HEAD, <behind> commit(s) behind origin/<base> (origin/<base> as last fetched).`, which the caller carries into its final report; a count that fails leaves it too, git's error in that line in place of the count. Where the count is `0`, HEAD is `origin/<base>`'s commit and nothing moves.

### 2.9 A run that did not end clean

`clean_finish: false` when the caller reports any of:

- an Opus review that stayed blocked — a `BLOCKER` survived its re-review's triage, or the user kept its verdict at a settle prompt (or, in `/vuln` and `/upgrade`, cancelled there), or, in `/implement`, a surviving `BLOCKER` whose fix lies in another code repository;
- test regressions the user chose to keep rather than fix or revert;
- a unit of work the caller marked `BLOCKED` (a `/vuln` CVE, an `/upgrade` component) **that reached the repository** — a unit that stopped before writing anything (an unreadable input) changed nothing and must not flip the flag for the rest of the batch. **A failed baseline was the other member of that set and no longer is**: `/vuln`'s `BASELINE_FAILED` stopped a CVE before its branch existed, and `dev-workflows` 4.2.0 retired it — a capture that cannot run is now the operator's question, and whichever way they answer, no unit stops there;
- a **New failure** the verification reported — a test failing now that was in neither baseline list, which no `test-baseliner` `Status` carries, so the unit reaches the caller green (`/vuln` `SUCCESS`, `/upgrade` `OK`) with a red suite behind it. The caller finds it by the `NEW-FAILURE: ` prefix its agent marks in `notes`, never by reading the `Status`. **It is the mildest entry here** — the baseline never recorded those tests, so nothing says this change caused them — and it still belongs, because what this flag asks is whether the diff is safe to merge unexamined and a failing suite answers no. **It is reachable on an ordinary `PARTIAL` baseline**, which is why it is not folded into the bullet below: there the suites the baseline covered are green and this one's failures come from a suite it did not cover;
- a verification the caller **attempted and could not complete**, and proceeded on anyway — `/implement`'s accepted unverified run, `/vuln`'s and `/upgrade`'s `TESTS_NOT_RUN`. Kept regressions at least name what failed; here nothing is known about the tests in either direction, which is the stronger case for the banner, not a weaker one. Two states that also leave the tests unknown are **not** this, and both are excluded deliberately rather than by omission: a comparison that was merely *incomplete* — a `test-baseliner` `PARTIAL`, where every suite the baseline covered is green, **the qualifier being load-bearing since the bullet above fires on a `PARTIAL` whose uncovered suite runs red here** — and a verification the operator **declined before the first edit** — `/implement`'s `test_decision: skip` where the operator answered *"Skip tests for this run"* at Pre-Phase 3.5, while a baseline could still have been taken (`/vuln`'s `SKIPPED_BY_USER` is the same decision one step earlier — it never invokes the fixer, so nothing of that CVE is on the tree and Step 3.9's tree test skips this entry point outright). A typed decision taken up front is the `--no-commit` precedent of §1's opt-out paragraph — honoured without penalty — where this bullet is about a gate the run ran into. Neither flips the flag.

  **That second exclusion is the operator's answer, never the bare token.** `test_decision: skip` has a *second* provenance: `/implement` records it **itself** after two `command_hint` attempts that also failed to capture (Pre-Phase 3.5's *"Ask at most twice in a run; after that record `test_decision: skip`"*). Nothing was typed and nothing was declined there — the operator asked twice for a working command and the run gave up — so that state matches this bullet's own predicate word for word and **does** flip the flag. A caller must therefore pass which provenance it holds and never the token alone; `/implement` does, in its Phase 4.6 `clean_finish` list. The distinction is worth stating because the token is what a reader reaches for: the exclusion above was written as "a typed decision", and the run can type nothing and record the same value.

- a §2.12 unit-level commit that did not land — the pull request carries fewer units than the run was asked for, and that unit's changes sit uncommitted in the local repository, staged or in the working tree.
- a unit redone, at the user's choice, from a tree §7.4 could not put back to where the unit began — its commit may carry what the writer cut off in an earlier session left behind.

**The commit runs exactly as it would on a clean finish, and the push is still *offered* under §2.4's choice.** Unreviewed work that exists is recoverable; work that was never committed is not, and a failed gate is the case where losing it hurts most. *Offered* rather than guaranteed, because this flag is §2.4's own first re-ask trigger: where it differs from the flag the recorded answer was given under, that choice is put again and can be answered *"Neither"*. What the flag itself changes is only the pull request:

- opened with `--draft`, so it cannot be merged by reflex;
- the body file's **first line** is `> ⚠ DO NOT MERGE — <blocking facts>.`, listing **every** blocking fact when a batch has more than one, semicolon-separated. One slot, all the facts.
- where §2.6's probe finds one already open, which the push has just updated — after either push answer (§2.5) — it is turned back into a draft, and the body file, banner first, is posted on it as a comment (§2.6).
- where §2.6 fell back, §3.2 carries the same banner as its own first line **and** appends `--draft` to the copy-paste `gh` command it offers, and its web-UI wording says to open the pull request as a draft. A fallback that quietly produces a mergeable pull request for blocked work defeats this whole section.

### 2.10 Failure discipline

Never fatal (§1 rule 4). Every failure is reported, and no report may imply a step succeeded that did not. "Committed", "pushed", and "pull request opened" are three separate claims, and a run that committed but could not push says both of the first two.

### 2.11 Caller-supplied inputs

| Input | Meaning |
|---|---|
| `repo` | absolute path of the code repository's top level — where the caller holds a path inside it, `git -C <path> rev-parse --show-toplevel` of that path: §2.2's porcelain paths are relative to the top level, and `git add` run from a subdirectory reads them against the wrong root |
| `branch` | the branch the caller created or adopted — §2.1 check 4 verifies HEAD is actually on it |
| `pre_existing_dirty` | porcelain paths dirty before the run's first edit, each with its §2.2 fingerprint, or `null`; on `/implement`, also each path a check run — a command the run ran against the working tree — touched that the user left out of the commit, whose entry carries `"reason": "changed by a check run"`, which §3.1's line names it by (`/implement` Pre-Phase 3.5) |
| `stash_ref` | the stash the caller pushed at branch time, or `null` |
| `key` | the key of the unit the run implements (`workflows-core:implementation-format` §3) — the resolved folder's (`workflows-core:addressing` §4), save where `/implement` chose an Epic under a PRD address and passes that Epic's — or `null` |
| `workitem_key` | the `workitem_key:` field in the frontmatter of the `epic.md` or `prd.md` that unit's folder holds at its top level, whichever it holds — tested by the file, never by the kind the folder asserts — or `null` where it holds neither or the field is absent; never `key`, and never read off the log |
| `title` | the commit subject and pull-request title — on a §2.12 terminal call, which commits nothing, the pull-request title alone (§2.7) |
| `body_facts` | what §2.7 renders into the body file's four sections: what changed (the files changed being §2.7 item 1's, read from git); the before and the after the run observed; the facts its door and blast-radius calls rest on; and the review — the classification, the verdict and triage, and every finding not applied |
| `clean_finish` | `true` / `false` per §2.9 |
| `commit_template` | the caller's own message template, or `null` |

### 2.12 Splitting the call across a loop

A caller whose units **share a single branch** — `/upgrade`'s per-component loop — may run **§2.1–§2.3** at the end of each unit and the **full entry point once** at the end of the run. The unit-level call commits and stops; the terminal call finds nothing left to commit, takes §2.2's *nothing to commit* path, and continues into §2.4 and §2.5–§2.6 because the branch carries commits to push.

**§2.1 is inside the split, not outside it.** An earlier draft sanctioned "§2.2–§2.3 alone", which ran every per-unit commit with no gate: a caller whose branch creation had failed would commit its whole batch onto the default branch, one commit per unit, and only discover it at the terminal call — which would then report `NOT committed` over work that was very much committed, in the wrong place. Run the gate every time; it is four cheap reads.

The split is what makes per-unit committing worth having: a batch that dies on component three still has one and two committed, each with its own message, on a branch that bisects. Both halves are required — a caller that runs the unit-level half and never reaches the terminal call has committed the work and left it on the machine, which is only half the fix.

**Where each unit gets its own branch there is no split.** `/vuln` is that case: a unit-level call that only committed would leave that CVE's branch unpushed forever, since the terminal call can push only the branch it is standing on. Each CVE runs the **full** entry point, and §2.4's once-per-run caching keeps that from asking N times.

**A unit-level commit that does not land ends the split**, whether a hook rejected it, git failed to stage or write it, or you stopped it at the secret scan (§2.2, §2.3). Its changes stay behind uncommitted, and §2.3 forbids carrying on as though it landed, so the caller works no later unit — a later unit's §2.2 would fold the rejected changes into that unit's commit — and goes to its terminal call, which then stages and commits nothing: it runs §2.1, then, where the branch carries a commit this run's unit-level calls made, §2.4 onward for those commits, its §3.1 line carrying the *A unit commit rejected* append; the caller sets `clean_finish: false` (§2.9). Where the branch carries no such commit, its line is the *Commit rejected* row.

**A unit-level call emits no §3.1 line** (§3.1 allows one per *full* call), but it is not silent: it returns its outcome — commit sha, `nothing to commit`, or a commit failure with its reason, and, where §2.2's scan did not run, a hit was committed as not secret, or carve-out 1 committed a path that was dirty before the run or kept a staged deletion out, that too, with those paths — to the caller, which records it in its own per-unit results table. The terminal call's §3.1 line carries the *Possible secrets committed*, *Secret scan not run*, *Pre-existing dirty paths committed* and *A staged deletion kept* appends for every unit that returned one, since the terminal call stages nothing and runs no scan of its own. §2.10's "every failure is reported" is satisfied there, not by a `Code repo:` line.

---

## 3. Reporting

### 3.1 Outcome line

Exactly one per **full** call, prefixed `Code repo:`. A caller that finishes several branches in one run (a `/vuln` CVE loop) emits one line per branch. A §2.12 unit-level call emits none.

`<what>` below is `<sha7> on <branch>` for a call that committed, and `<n> commit(s) on <branch>` for a terminal call whose own commit set was empty, or skipped after a unit that did not land (§2.12), but whose branch carries commits from unit-level calls, and for an `/implement` call that adopts the commit of the run it resumes (§2.2, *Nothing to commit*), where `<n>` is `1`, that commit, whatever session-file commits the branch also carries on a direct run from inside the specs repository; `<who>` is `a <hook> hook`, `git` where git itself failed to stage or write it (§2.2, §2.3), or `the secret scan, at your request` where §2.2's scan stopped it; `<where>` is `staged` after an `add -A` whose commit a hook or git rejected, and `in the working tree` where §2.2's `git add` failed, the secret scan stopped the commit, or a carve-out-1 commit did not land; and `<unit>` is the unit's name on a §2.12 split, `the commit` otherwise.

| Case | Line |
|---|---|
| Pushed, PR opened | `Code repo: <what> — pushed, PR #<num> open (<url>).` |
| Pushed, draft PR | `Code repo: <what> — pushed, DRAFT PR #<num> open (<url>) — <blocking facts>.` |
| Pushed, PR already existed | `Code repo: <what> — pushed to existing PR #<num> (<url>).` |
| Still a draft (§2.6) | append `; it is still a DRAFT, perhaps from an earlier blocked run — once the blocking facts its DO-NOT-MERGE banner names are resolved, mark it ready with gh pr ready <num>.` |
| Pushed, PR already existed, run blocked (§2.6) | `Code repo: <what> — pushed to existing PR #<num> (<url>) — <blocking facts>.` |
| A draft (§2.6) | append `; a DRAFT.` |
| Not turned back into a draft (§2.6) | append `; NOT turned back into a draft (<reason>) — mark it as one by hand.` |
| Banner comment posted (§2.6) | append `; DO-NOT-MERGE comment posted.` |
| Banner comment not posted (§2.6) | append `; DO-NOT-MERGE comment NOT posted (<reason>) — post its DO NOT MERGE line on the pull request by hand.` |
| Pushed, no PR requested | `Code repo: <what> — pushed. No pull request opened (not requested).` |
| Open pull request not checked (§2.5) | append `; whether <branch> has an open pull request was not checked (<reason>) — if it has one, mark it as a draft and post on it: > ⚠ DO NOT MERGE — <blocking facts>.` |
| Pushed, PR not opened | `Code repo: <what> — pushed, PR NOT opened (<reason>). Open it manually.` |
| Pushed, PR opened but unparseable | `Code repo: <what> — pushed, pull request opened but `gh` returned no usable number or URL; check the branch on the host.` |
| Pushed, PR not opened, run blocked | `Code repo: <what> — pushed, PR NOT opened (<reason>) — <blocking facts>. Open it manually as a DRAFT.` |
| Push failed | `Code repo: <what> — push FAILED (<reason>). The work IS committed locally.` |
| Push declined | `Code repo: <what> — not pushed at your request.` |
| No origin remote | `Code repo: <what> — no origin remote, nothing to push.` |
| Nothing to commit, nothing to push | `Code repo: no changes to commit on <branch>.` |
| Commit rejected | `Code repo: NOT committed — <unit> rejected by <who> (<reason>). The changes are <where>.` |
| Gate failed | `Code repo: NOT committed — <reason>. Your changes are still in the working tree.` |
| Skipped under `--no-commit` | `Code repo: not committed — --no-commit. Your changes are in the working tree on <branch>.` |
| A unit commit rejected (§2.12) | append `; <unit> NOT committed — rejected by <who> (<reason>); its changes are <where>.` |
| Pre-existing dirty paths skipped | append `; <n> pre-existing dirty path(s) were left uncommitted.`, `<n>` counting no path whose entry carries a `reason` |
| Paths a check run changed skipped | append `; <n> path(s) a check run changed were left uncommitted, with whatever else they held (<path>, …).` — each path left out of the commit whose `pre_existing_dirty` entry carries `"reason": "changed by a check run"` |
| Pre-existing dirty paths committed (§2.2) | append `; <n> path(s) dirty before this run whose content changed during it were committed whole, their earlier changes included, each with the other half of its rename where it has one (<path>, …).`, a path whose entry carries a `reason` written `<path> (<reason>)` |
| A staged deletion kept (§2.2) | append `; <path>, … changed during this run but stay uncommitted, since committing them would undo a deletion you had staged.` |
| A stash is outstanding | append `; a stash from this run's branch step is still on the stack (<stash_ref>).` |
| Possible secrets committed (§2.2) | append `; <n> possible secret(s) the scan flagged were committed as not secret, at your request (<unit>, …).` |
| Secret scan not run (§2.2) | append `; the secret scan did not run (<unit>: <reason>; …).` |

A *run blocked* existing-PR line carries one draft append and one banner append, each the one that says what §2.6's command did, after either push answer (§2.5).

The `push FAILED` line states the surviving commit explicitly. A user reading "FAILED" needs to know in the same sentence that their work is not gone.

**The `--no-commit` row is the caller's own.** It is emitted without calling §2, so no append reaches it unless the caller adds it, and the caller adds *A stash is outstanding* wherever it recorded a `stash_ref`: under `--no-commit` that line is the run's last word on the repository, and a stash pushed at branch time is still the user's work.

### 3.2 The no-`gh` fallback text

On a `clean_finish: false` run the banner is the **first** line, above everything else, and it is also the first line of `<body-path>` (§2.7) so it survives the paste:

    > ⚠ DO NOT MERGE — <blocking facts>.

    The branch is pushed but no pull request was opened (<reason>).
    Open one from <branch> into <base> in the web UI — as a DRAFT if the banner above is present.
    Title: <title>
    The body is at <body-path> — paste it in place of any description the web UI prefills.

For a GitHub remote where `gh` is merely absent, and §2.6 did not refuse its URL, append the command the user may run once it is installed, `<OWNER_REPO>` being §2.6's `owner_repo` (an SSH alias resolved) — carrying `--draft` whenever the banner is present, or the fallback silently produces the mergeable pull request §2.9 exists to prevent:

    gh pr create -R <OWNER_REPO> --base <base> --head <branch> \
      --title '<title>' --body-file <body-path> [--draft]

---

## 4. Caller contract

Six obligations. Omitting any one is a defect, not a style choice.

1. **Call it after the last in-repo write, not before.** Post-implementation maintenance edits files inside the repo; a call placed ahead of them commits a partial run.
2. **Record `pre_existing_dirty`, each path with its §2.2 fingerprint, and `stash_ref` before the first edit.** A caller that does not cannot honour §2.2's first two carve-outs, and will either sweep up somebody else's work or forget a stash.
3. **Emit §3.1's line exactly once per *full* call**, in the run's own report. A §2.12 unit-level call emits none — it returns its outcome to the caller instead (§2.12), which records it in that command's own results table.
4. **Never restate this reference's rules** — cite the section number. A rule copied into a command is a rule that goes stale.
5. **Take §6.1's snapshot before each unit's first edit wherever an agent of that unit may revert it**, pass it on every dispatch of that unit — `/vuln` per CVE, `/upgrade` per component — and do what §6.3 says with every revert. `/implement` dispatches no agent that reverts. An agent dispatched without the snapshot returns `BLOCKED` rather than revert to `HEAD`, which would take the user's own changes with it.
6. **Where it keeps a run folder, keep the machinery to it as §7 says**: its writers through `run-writer`, its `test-baseliner` and `code-review` dispatches through `run-dispatch`, each unit's snapshot recorded once, a writer cut off mid-edit met by §7.4, its files in the folder, and a `tree-note` after each change of its own in the repository. A caller that keeps none — `/implement` keeps none — runs everything above as written.

## 5. What this entry point never does

- Never touches `$SPECS_PATH` — that repository belongs to `workflows-core:specs-repo-git` (bookkeeping) and `workflows-core:phase-handoff` (deliverables) — and never touches a docs repo, which belongs to `docs-workflows:finish-and-handoff`. `$DOCS_PATH` is a read-only grounding base and is nobody's to commit.
- Never merges a pull request, and never approves one.
- Never calls a REST API over HTTPS. `git push` is git-protocol; `gh` wraps the API (§2.6).
- Never writes a file into the repository it is committing. Everything it needs — the pull-request body included — is written outside the tree.
- Never writes a possible secret's value into a commit message, a pull-request body, a report or an artifact — §2.2's masked preview is the most any of them carries. Committing a hit the user ruled not secret is the user's call (§2.2), not this rule's breach.

## 6. Undoing a unit's edits before they are committed

`vuln-fixer` and `upgrade-executor` undo their own work on two returns: a build they could not fix (`BUILD_FAILED`), and a regression the user chose to revert (`REVERTED`, `TEST_REGRESSION_REVERTED`). The tree they undo it in may hold the user's own uncommitted work — `/vuln` never stashes, and both of `/upgrade`'s continuing answers leave paths dirty — so a revert that restores a file from `HEAD` discards that work along with the fix. The revert restores the tree as it stood before the unit's first edit instead, and touches nothing that has not changed since. A **unit** is one CVE in `/vuln` and one component in `/upgrade`: everything from its first dispatch to its last return, `review-fixer`'s edits included. §1's rules 1, 3 and 4 bind this section as they bind §2. It needs git 2.26 or later.

### 6.1 The snapshot — the caller's, before the unit's first dispatch

Immediately before a unit's first dispatch, record the whole working tree as a git tree, untracked files included and the index untouched:

    ( i=$(command mktemp -t dw-index-XXXXXX) && trap 'command rm -f -- "$i"' EXIT && { command cp -p -- "$(git -C "<repo>" rev-parse --absolute-git-dir)/index" "$i" 2>/dev/null || command rm -f -- "$i"; } && export GIT_INDEX_FILE="$i" && git -C "<repo>" add -A -- ':/' && git -C "<repo>" write-tree )

It prints one tree id. Record it as `pre_edit_tree` and pass the same value on every dispatch of that unit. The `add` runs against a temporary copy of the index, so what the user has staged stays as it was. In a run that keeps a run folder it is taken once per unit and recorded there, and a resumed run reads it back rather than taking it again (§7.3).

**What it holds, and what it does not.** Every tracked and untracked file git does not ignore. Three things are outside it: an ignored file, which §6.2 leaves in place; a submodule's contents and the commit checked out in it; and a path marked skip-worktree or assume-unchanged (`git ls-files -v` tags it `S` or with a lowercase letter), which `add` does not look at.

**What it costs.** It reads every changed and untracked file each time it runs, a large untracked file and a build directory nobody ignored included, and writes their content into git's object store, where git's own `gc` prunes it once it is unreferenced and old enough. An LFS clean filter writes under `.git/lfs` instead, which `gc` never prunes.

**Take it per unit, never once per run.** A unit's revert must keep everything that came before the unit, and an earlier unit's work is part of that. Where the earlier unit was committed, a snapshot from the run's start would put the working tree back behind `HEAD`; under `/upgrade --no-commit` it is still uncommitted, and the revert would discard it; and in `/vuln`, a path an earlier CVE's commit carried has left the tree, and the revert would bring the user's old copy of it back.

**Where git cannot write it, do not dispatch.** A file git cannot read stops the `add` — the review diff's capture stops on it too — and the command prints no tree id. The unit has changed nothing yet, so the caller stops that unit with git's error as the reason. Never pass a partial snapshot: a file it lacks reads as one the unit created, and §6.2 would remove it.

### 6.2 The revert — the agent's

Wherever the agent's own text says to revert, run this script once, with `bash`, after replacing its two values: `<repo>` with the request's `repo:`, the repository's top level, and `<pre_edit_tree>` with its `pre_edit_tree:`. Where your session names a scratchpad directory that exists, also write the script's `i=$(command mktemp -t dw-index-XXXXXX)` as `i=$(TMPDIR='<that directory>' command mktemp -t dw-index-XXXXXX)`, so its index copy lands there — the assignment goes before `command`, never between `command` and `mktemp`, where the shell reads it as a program name and the revert fails.

    repo='<repo>' pre='<pre_edit_tree>'
    fail() { printf 'REVERT-FAILED: %s\n' "$*"; }
    git -C "$repo" cat-file -e "$pre^{tree}" 2>/dev/null || { fail "pre_edit_tree $pre is not a tree in $repo; nothing reverted"; exit 1; }
    now=$( ( i=$(command mktemp -t dw-index-XXXXXX) && trap 'command rm -f -- "$i"' EXIT && { command cp -p -- "$(git -C "$repo" rev-parse --absolute-git-dir)/index" "$i" 2>/dev/null || command rm -f -- "$i"; } && export GIT_INDEX_FILE="$i" && git -C "$repo" add -A -- ':/' && git -C "$repo" write-tree ) ) || { fail "could not record the tree as it stands now (git's error above); nothing reverted"; exit 1; }
    printf 'reverted_from: %s\n' "$now"
    for pass in ignore-files other; do
      rm_list=(); rs_list=()
      while IFS= read -r -d '' meta && IFS= read -r -d '' p; do
        read -r om nm _ _ st <<<"$meta"; om=${om#:}
        case "$pass/${p##*/}" in ignore-files/.gitignore|other/*) ;; *) continue ;; esac
        [ "$pass/${p##*/}" = other/.gitignore ] && continue
        if [ "$om" = 160000 ] || [ "$nm" = 160000 ]; then fail "not reverted, a submodule or nested repository: $p"; continue; fi
        if [ "$st" = A ]; then
          if [ "$pass" = other ] && printf '%s\0' "$p" | git -C "$repo" check-ignore --no-index -z --stdin >/dev/null; then
            printf 'left in place, ignored before the unit: %s\n' "$p"; continue
          fi
          rm_list+=("$p")
        else rs_list+=("$p"); fi
      done < <(git -C "$repo" diff-tree -r -z --no-renames "$pre" "$now")
      for p in "${rm_list[@]}"; do
        if command rm -f -- "$repo/$p"; then printf 'reverted (removed): %s\n' "$p"; else fail "could not remove $p"; fi
      done
      if [ ${#rs_list[@]} -gt 0 ]; then
        if printf '%s\0' "${rs_list[@]}" | env -u GIT_LFS_SKIP_SMUDGE git --literal-pathspecs -C "$repo" restore --source="$pre" --worktree --pathspec-from-file=- --pathspec-file-nul; then
          printf 'reverted (restored): %s\n' "${rs_list[@]}"
        else fail "git restore exited non-zero; check each of: ${rs_list[*]}"; fi
      fi
    done

What it does, in order:

1. It checks that `pre_edit_tree` is a tree in this repository, then records the tree as it stands now with §6.1's command. Either failing reverts nothing.
2. It lists every path that differs between the two trees, and handles the `.gitignore` files among them first: it removes one the unit created and restores one it changed or deleted. From then on the snapshot's own ignore rules are in force.
3. It removes every other path the unit created — one the snapshot lacks — except a path those rules ignore: the snapshot could not see it, so the revert leaves it alone as it leaves every ignored file, and a unit that loosened a `.gitignore` gets no file deleted that was ignored before it. Removal comes before restoring: a file created where the snapshot held a directory, or below a path where it held a file, must be gone first. A directory this leaves empty stays; git does not track one.
4. It restores every other changed path in one `git restore --source=<pre_edit_tree> --worktree` call: content, mode and kind, so a symlink comes back a symlink. `--worktree` alone changes no index entry, and the unit has staged nothing to put back: both agents' invariants forbid staging.
5. It refuses a submodule or a nested repository rather than reporting one as restored: `git restore` exits 0 on one without moving it.

**Paths reach git only through variables and NUL-separated lists, never pasted into a command line.** A `$` in a file's name — a route file such as `users.$userId.tsx` — expands in a double-quoted command, so `rm` removes nothing or another file, and a `'` breaks a single-quoted pathspec.

**What the agent returns.** The `reverted_from:` line, as `reverted_from:`; every path on a `reverted (removed):` or `reverted (restored):` line, as `reverted:`; and every `REVERT-FAILED: ` line, verbatim, into `notes`. The agent adds a `REVERT-FAILED: ` line of its own for a skip-worktree or assume-unchanged path it edited (§6.1), which no tree holds, and says in `notes` where the unit ran a package install into an ignored directory inside the repository (`node_modules`, `.venv`): a revert restores files, not an installed environment. It returns the status either way.

**What the revert cannot tell apart.** An edit somebody else made while the unit ran looks like the unit's own, so the revert undoes it too. `git -C "<repo>" restore --source=<reverted_from> --worktree -- ':(literal)<path>'` brings such a file back while git still holds `<reverted_from>`'s objects.

**Line-ending conversion.** A file that was dirty before the run comes back with the user's changes in it, byte for byte, unless a `.gitattributes` or `core.autocrlf` conversion applies to it: git stores such a file converted and checks it out converted, so one whose line endings did not already match the conversion comes back in the converted form, its content otherwise intact. §6.3 keeps that from reading as the run's work.

**Never revert any other way.** Not `git checkout -- <path>`, not `git restore` without `--source`, not `git stash`, and not by hand: the first two restore from the index, which discards the user's unstaged changes; the third moves the user's work onto the stash stack; and an edit undone by hand misses whatever a build or a package manager wrote beside it.

### 6.3 What the caller does with a revert

- **Report it.** A `BUILD_FAILED`, `REVERTED` or `TEST_REGRESSION_REVERTED` return names its paths in `reverted:`. The caller gives the count in the unit's row and lists the paths, with `reverted_from:`, below its results table, where a long list does not swamp the row.
- **Re-take each fingerprint the revert touched.** For every `pre_existing_dirty` path the return names in `reverted:`, take its §2.2 fingerprint again and use the new one from then on. What the revert left there is the user's file, and a line-ending conversion (§6.2) must not make §2.2's run set count it as the run's work.
- **A revert that failed finishes unclean.** A `REVERT-FAILED: ` line in the `notes` of any return the unit made means part of the unit is still in the tree, and the caller's commit then carries it. Set `clean_finish: false` for that unit, as for a `NEW-FAILURE: ` line, so a pull request is a draft whose banner names the line. Test the prefix, not the prose.
- **A revert decision the agent could not carry out is the caller's.** Where the `regression-resume` call that carried `regression_decision: revert` returns `BLOCKED` instead, the user's choice has not happened: run §6.2's script yourself from this unit's `pre_edit_tree`, then handle the return as the command says. Never let the caller's commit take a change the user chose to revert.

## 7. A caller that keeps a run folder

A caller that keeps a run folder (`workflows-core:run-folder`) — its run carrying `run_folder: <path>` — keeps this file's machinery to it as this section says: its writers, its `test-baseliner` and `code-review` dispatches, §6's revert where a writer was cut off mid-edit, the files it hands on, and its own edits in the repository. It is written for `/vuln` and `/upgrade`, the callers that work in units. `/implement` keeps no run folder — it resumes through its own `run-state.py` — and a caller whose run carries `run_folder: unavailable`, from the start or from a call that exited 2, runs everything above as written, and none of this section, from then on. Each call below is `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/run-folder.py" <subcommand> …`, its values quoted as `workflows-core:run-folder` §1 says, and each exit is met as its §2 says: exit 9 stops the run at once, writing nothing more, and exit 2, or any exit §2 reads as one, leaves the run without its folder, the step going on as it does without one.

### 7.1 Units, attempts and ids

A **unit** is §6's — one CVE in `/vuln`, one component in `/upgrade` — and `<unit>` below is its id, the caller's (`workflows-core:run-folder` §7: `cve-<id>`, `comp-<slug>`). Every writer, fact and file of a unit this section names carries it.

**A unit's writer ids, and the paths of the `scratch/` files its steps make, also carry its attempt**, `a<n>` — `<unit>-a<n>-…` and `scratch/<unit>-a<n>/…`: `<n>` is the value of `fact <folder> <unit>-attempt`, `1` where it is `null`, and only §7.4 raises it. So once a revert has put the tree back, every writer of the unit is a new id, dispatched as `--redo` would dispatch it, and every file of the unit a new path, made again — in the session that reverted and in any later one that resumes the redone unit. `--redo` alone would not reach that later session: a writer the redo had not reached yet would read `intact` from its earlier record, the revert having put back the files it wrote, and a file the redo had not made again yet would be read as the earlier attempt left it. A dispatch's id needs none: `run-dispatch` reuses its result only where its input and its attachments, the attempt's files among them, come back the same. A gate's needs none either: a question shown the same is answered the same.

### 7.2 Writers

`upgrade-executor`, `vuln-fixer` and `review-fixer` edit the repository, so each dispatch of theirs — every phase of `upgrade-executor` and `vuln-fixer`, `full`, `verify-resume` and `regression-resume` alike — goes through `run-writer` (`Skill(skill: "workflows-core:reference", args: "run-folder run-writer")`), never `run-dispatch`, with:

- **its id** — the caller's, `<unit>-a<n>-…`, one per dispatch the unit makes;
- **its tree** — `<repo>`, the repository's top level (§2.11) — and **no scope**: a unit's build, package manager and tests write where no scope could name in advance;
- **its agent** — the agent's name and its file, `${CLAUDE_PLUGIN_ROOT}/agents/<agent>.md` — and **the model** the dispatch passes;
- **its return inline**, recorded with `done <folder> <id> --from -`, the whole return on stdin, before the caller's own next edit, commit or revert in the tree, wherever the caller goes on with it — a `BLOCKED` among them, which ends the unit and is no failure of the dispatch;
- **the writer in flight** — where `writer` returns `dispatch`, before the Agent call, `fact <folder> <unit>-inflight --set '<writer id>'`, and after its `done`, `fact <folder> <unit>-inflight --set ''` (`workflows-core:run-folder` §7), so a resumed run finds a writer cut off before it walks the unit's earlier writers, which would read `changed` over its edits (§7.4);
- **its request, built once per attempt.** The first time the caller builds a writer's request in an attempt, it writes the request's variable block — every value it fills into the request's fixed text, on the lines it fills them into, in their order — with `put <folder> 'scratch/<unit>-a<n>/<writer id>-request.md' --from -`, and builds the input from that file. Every build of that writer's input, the first and every later one, a resumed run's among them, takes the block from that file and fills nothing in again, so all of them reach the same bytes by one path: built again in another session, the values drift — the session's own model lines in `model_routing`, `current_model` among them, the classification, `/vuln`'s `branch:` and `no_address_placeholder:`, the `baseline:` lines re-keyed from the baseline block, and every other. A value a recorded question answered — `command_hint:`, `regression_decision:` — is taken from that question's recorded gate answer (`run-gate`) when the block is first built. `pre_edit_tree` comes from §7.3's fact, and every file a request names is named by its path in the folder and attached: the plan or research file (§7.7), the baseline as `test-baseliner`'s saved result (§7.8), and the triaged survivor list `review-fixer` takes, written with `put` when the triage makes it. A writer whose input comes back one byte different matches no record and is dispatched afresh, over the work it did before.

`intact` reads the receipt wherever the caller would read the agent's return; `interrupted` and `changed` are §7.4's.

### 7.3 The unit's snapshot, recorded once

§6.1's `pre_edit_tree` is taken once per unit and recorded, and a resumed run reads it back and never takes it again: by then the tree may hold the unit's own edits, and a snapshot taken over them would make the revert keep them. Before the unit's first writer call, read `fact <folder> <unit>-pre-edit`. Where its `value` is `null` — no writer of the unit has been dispatched, since the fact is recorded before the first — take §6.1's snapshot and record it with the commit HEAD stands on, in one value, `fact <folder> <unit>-pre-edit --set '<tree id> <commit>'`, `<commit>` being what `git -C "<repo>" rev-parse -q --verify HEAD` prints, or `none` where it prints nothing. Every dispatch of the unit passes that tree id as `pre_edit_tree:`, on every attempt: a revert puts the tree back to it, so it stands — save where §7.4's question has the user redo the unit from a tree it could not put back, which records the snapshot again.

### 7.4 A writer cut off mid-edit, or changed since

`interrupted`, from any writer of a unit, means the tree holds part of that writer's work, and perhaps the unit's earlier writers' too. The caller's handling is §6's revert and the whole unit again (`workflows-core:run-folder` §7), never that writer alone. Below, `<n>` is the unit's attempt now (§7.1) and `<m>` the attempt the revert belongs to: `<n>` plus one where step 2 raises it, and `<n>` itself where a resumed run comes back to an attempt whose revert is still open (the first bullet below).

**A resumed run meets a `started` unit in this order, before it walks the unit's writers:**

- where `<unit>-attempt` is above `1` and `effect <folder> <unit>-a<n>-revert state` is not `done`: step 5's question where `fact <folder> <unit>-a<n>-revert-failed` holds lines, and otherwise steps 1 and 3 again, then step 4, `<m>` being `<n>` throughout;
- otherwise, where `fact <folder> <unit>-inflight` names a writer: call `writer` for it as §7.2 calls it, its input built from its request file — a probe the `Resumed:` line does not count — which writes nothing where it returns `interrupted`, `intact` or `changed`: `interrupted` goes to step 1; `intact` or `changed` means it finished and only the clearing was lost, so `fact <folder> <unit>-inflight --set ''`, and the walk below goes on; and `dispatch`, a record its input no longer matches, goes to step 1 too, the record it made never used, since the redo's writers carry the next attempt;
- otherwise it walks the unit's writers, and one found `interrupted` goes to step 1.

**While a unit is `started`, every step before its first writer reads facts, effects and the folder's files, never the tree** — the dirty-tree check (from the `pre_existing_dirty` file, §7.7), the stash, the branch cut, the switch to the base, and `/vuln`'s residue check before the next CVE among them. The tree holds the unit's partial work, which only this section's revert puts back: a step that read it would stash that work, cut a second branch, or stop on it as residue.

1. **HEAD must be where the unit began.** `git -C "<repo>" rev-parse -q --verify HEAD` prints the commit `<unit>-pre-edit` holds, or nothing where it holds `none`. Every writer of a unit runs before the unit's commit — §2.12's unit-level call, or the full one — and a branch a writer cuts at HEAD moves no commit, so a HEAD still there means the unit has committed nothing, and its working-tree edits are all the revert has to undo. Where HEAD is anywhere else — a commit made on the branch since, another branch or commit checked out — go to step 5.
2. **Record the next attempt**: `fact <folder> <unit>-attempt --set '<m>'`.
3. **Revert, as the effect `<unit>-a<m>-revert`** (`run-effect`). `effect … start`; then, in one shell command, run §6.2's script yourself, as §6.3's last bullet runs it, from the tree id `<unit>-pre-edit` holds, and keep its report — every line it prints, its `reverted_from:` among them — before anything else runs, appended to the report an earlier run of this step kept, never replacing it:

   ```
   ( t=$(command mktemp -t dw-revert-XXXXXX) && o=$(command mktemp -t dw-revert-XXXXXX) || exit 5
     trap 'command rm -f -- "$t" "$o"' EXIT
     bash > "$o" <<'REVERT_EOF'
   <§6.2's script, its two values replaced as §6.2 says>
   REVERT_EOF
     command cat -- "$o"
     { command cat -- '<folder>/scratch/<unit>-a<m>/revert.md' 2>/dev/null; command cat -- "$o"; } > "$t" || exit 5
     python3 "${CLAUDE_PLUGIN_ROOT}/scripts/run-folder.py" put <folder> 'scratch/<unit>-a<m>/revert.md' --from "$t" )
   ```

   It prints this run's lines, and any exit but `0` or `5` is the `put`'s, met as `workflows-core:run-folder` §2 says. So the first run's `reverted_from:` line — the tree that holds every change the revert took, an outside edit among them — survives a death in what follows and a re-run that finds nothing left to revert, whose own `reverted_from:` names the tree already reverted. **Exit `5`** means a temp file could not be made or written. Where the command printed this run's lines before it, the revert ran and only their keeping failed: keep them yourself, before anything else — the kept report's content, then those lines as printed — with `put <folder> 'scratch/<unit>-a<m>/revert.md' --from -`. Where it printed none, the revert did not run: run the command once more, which is safe, since §6.2 touches only what differs from the snapshot and the kept report is appended to; where it exits `5` again with no lines, treat it as a failed revert (below), its line `the revert could not run: <the shell's error>`. Then, in a Node project, restore `node_modules` as `${CLAUDE_PLUGIN_ROOT}/references/install-time-code.md`'s "After a revert" says; `tree-note <folder> --tree '<repo>'`, no scope; and re-take the fingerprint of each `pre_existing_dirty` path the kept report names, its earlier runs' lines with this one's, writing the set again (§7.7). The unit's row reports it from that file, in whichever session writes the row (*The unit's row*, below). **Where this run printed a `REVERT-FAILED: ` line, or no `reverted_from:` line** — the tree id gone from git's object store (`git gc` prunes an unreferenced tree once it is old enough, two weeks by default), a submodule's path, a file the script could not remove; or a script that never ran, which prints neither — part of the earlier work may still be in the tree: record them, `fact <folder> <unit>-a<m>-revert-failed --set '<its REVERT-FAILED lines, joined by "; ", or "no reverted_from: line — the revert did not run" where it printed none, or exit 5's line>'`, leave the effect not `done`, and go to step 5. Otherwise `fact <folder> <unit>-inflight --set ''`, then `effect … done`. §6.2 touches only what differs from the snapshot, so running it again finishes what an earlier run of it began.
4. **Redo the unit from its first step**, under attempt `<m>`: its writers are new ids and its `scratch/` files new paths (§7.1), each made again where the unit makes it; each dispatch is made as `run-dispatch` finds its input now; and no step that moved the tree before the unit's first writer — a switch to the base, a branch cut — is made again, whatever the caller's walk would otherwise do: HEAD stands where step 1 found it. Where `vuln-fixer`'s earlier attempt cut the CVE's branch, its branch step finds that branch at HEAD and switches to it, as its rerun exception says.
5. **Where the tree cannot be put back** — HEAD elsewhere (step 1), or a `REVERT-FAILED: ` line (step 3) — do not redo on a guess. Ask, through `AskUserQuestion`, never recorded, so a later session that meets the same tree asks again:

   ```
   <the unit> cannot be put back to where it began: <reason>.
   Stop the run, or redo <the unit> from the tree as it stands?
   choices: ["Stop the run (Recommended)", "Redo <the unit> from the tree as it stands"]
   ```

   `<reason>` is `HEAD is at <the commit it is at>, not at <the commit <unit>-pre-edit holds>` where step 1 sent it, each commit by its short id, or `the revert reported: <the lines <unit>-a<m>-revert-failed holds>` where step 3 did.

   - **Stop the run** — the caller's stop for the user ending the run, through `run-stop-line`; its message names the unit, the reason, and the tree id and commit `<unit>-pre-edit` holds, where the unit began.
   - **Redo the unit from the tree as it stands** — where step 1 sent it here, step 2 first, since step 1 runs before step 2 raises the attempt; where step 3 did, step 2 has already raised it. Then record `fact <folder> <unit>-unclean --set 'redone from a tree that could not be put back to where it began'`, before anything else, so a session that dies after it still finishes the unit unclean; then take §6.1's snapshot again and record it, with HEAD's commit, as `<unit>-pre-edit` (§7.3's `--set`), so a later revert in the unit comes back to this tree and not to one HEAD no longer holds; then, where `<unit>-a<m>-revert` is not `done`, `fact <folder> <unit>-inflight --set ''` and `effect <folder> <unit>-a<m>-revert done`, with no revert, the tree as it stands being the unit's start now; then step 4. The unit's commit may carry what the earlier work left behind, so the unit finishes unclean (*The unit's row*, below).

   A typed answer that is no choice is asked again.

**A writer found `changed`.** `changed` from any of the three writers — a file it wrote now holds what this run did not leave there — is met here, in place of `run-writer`'s own question, whose *Dispatch it again* would send one writer over its own finished work: `upgrade-executor` would apply its plan again over its own upgrade, or refuse it as no longer describing the tree; `vuln-fixer` would refuse the same way, leaving the unit's commit to take the first attempt's work; and `review-fixer` would apply its fixes a second time. A writer cut off is met before the walk reaches the writers before it (above), so a change found here is not the run's own. Ask, through `AskUserQuestion`, never recorded, then `log <folder> 'writer <id> changed: <the answer>'`:

```
<agent> (<writer id>) finished in an earlier session, but <n> file(s) it wrote have changed since, not by this run: <changed.path>, …
Keep them and go on from its saved receipt, redo <the unit> from its starting tree, or stop the run? Redoing reverts every change made in the tree since <the unit> began — these, the unit's own work, and any other edit made meanwhile; the first reverted_from: tree the revert reports holds them all, to bring back by hand.
choices: ["Keep what is there and go on (Recommended)", "Redo <the unit> from its starting tree", "Stop the run"]
```

- **Keep what is there and go on** — read the receipt as `intact` is read.
- **Redo the unit from its starting tree** — steps 1 to 4: HEAD's check, a raised attempt, the revert, the whole unit again; never that writer alone with `--redo`. Where step 1 finds HEAD elsewhere, nothing is reverted: say so, naming both commits, and ask this question again without its *Redo* choice; a `REVERT-FAILED: ` line goes to step 5, as for a writer cut off. The changed files are in the tree the kept report's **first** `reverted_from:` line names (step 3) — a later line, from a re-run, names the tree already reverted — and `git -C "<repo>" restore --source=<that tree> --worktree -- ':(literal)<path>'` brings one back while git still holds that tree (§6.2).
- **Stop the run** — the caller's stop for the user ending the run, through `run-stop-line`.

A typed answer that is no choice is asked again.

**The unit's row.** Whichever session writes a unit's row in the caller's results — the one that finishes the unit, often not the one that reverted it — builds it from the unit's facts and folder files, never from what it remembers. It reports every revert the unit kept, each `scratch/<unit>-a<k>/revert.md` the folder holds, as §6.3's first bullet says: a revert of the unit to where it began, made because a writer was cut off or because the user chose to redo the unit, with the paths it names and the tree its **first** `reverted_from:` line names. And it reads `<unit>-unclean`: where that holds a value, it sets the unit's `clean_finish: false` (§2.9) and says why.

### 7.5 What the revert undoes, and what it leaves

- **Undone: the unit's working-tree edits** — every path §6.2 finds changed since `pre_edit_tree`: what the unit's writers, or the caller itself, created, changed or deleted, and any edit somebody else made in the tree meanwhile, which §6.2 cannot tell from the unit's. None is an effect the run guards; the redo makes the unit's again through its writers' new attempt.
- **Never undone, and never needing to be: a commit.** §6.2 restores files and moves no ref, and the `reset` that would undo a commit is what §1 rule 3 forbids. §7.4 reverts only while HEAD is still the commit the unit began on, which a commit of the unit would have moved, so no revert stands behind a commit of its own unit, and the redo's commit is that unit's first.
- **Never undone, and never needing to be: a push or a pull request.** Each follows a commit — its own unit's on `/vuln`, every unit's on `/upgrade`, whose one push comes after the loop (§2.12) — so none exists for a unit §7.4 reverts, and no redo needs a branch already pushed to take commits that replace the ones pushed. This file never force-pushes (§1 rule 3), and such a branch is the one place it would have had to. Where HEAD has moved — the one way a revert could meet a pushed branch of its own unit — §7.4 asks instead, at its step 5. A push or a pull request an earlier session began keeps its own handling, §7.6's.
- **Left standing: every step that moved the tree before the unit's first writer** — a stash, a switch to the base, a branch cut — which §7.4's step 4 makes none of again.
- **Left standing: an install into an ignored directory** (`node_modules`, `.venv`), which §6.2 never touches: in a Node project §7.4's step 3 restores `node_modules` to the lockfile, and the redo's own install makes again what it needs.
- **Left standing: the earlier attempt's files and saved results**, which the new attempt's paths and ids never read, and which `close-run` removes with the folder.

### 7.6 A call of §2 begun in an earlier session

The caller guards each call of §2 it makes — §2.12's unit-level call and the full one — as a `run-effect`, its id the caller's, carrying the unit where the call belongs to one, and records as facts after it what a later step reads of it — the commit's sha, its §3.1 line — as `run-effect` says. Where the call retired a path from `pre_existing_dirty` (§2.2), the caller writes the set again (§7.7) after those facts and before `effect … done`, so a session that finds the call `done` also finds the set it left. One found `started` is made again, whole: each of its steps is safe to repeat.

- §2.1's gate only reads.
- Where the earlier attempt's commit landed — on a unit's call, HEAD has moved past the commit `<unit>-pre-edit` holds (`git -C "<repo>" rev-list --count <that commit>..HEAD` prints more than `0`, or, where it holds `none`, HEAD now names a commit); a call that belongs to no unit, `/upgrade`'s terminal one, commits nothing of its own (§2.12) — §2.2 finds nothing of it left to commit, and that commit is this call's: a unit-level call returns its sha (§2.12), a full call goes on to §2.4 as §2.2's *Nothing to commit* says for a branch carrying a commit this run made, and every path it carried is retired from `pre_existing_dirty` (§2.2). Where it did not land, the commit is made as on a first call, its secret scan asking again where it finds a hit.
- §2.4's choice is asked only as §2.4 asks it, from the answer the fact below holds.
- §2.5's push of a branch already pushed moves nothing, and is never forced.
- §2.6's probe finds the pull request an earlier attempt opened, and the call reports it as §2.6 reports one already open; only a blocked run's DO-NOT-MERGE comment may be posted on it a second time.

**§2.4's answer is a fact.** It is recorded as soon as it is given, with the `clean_finish` it was given under, `fact <folder> handoff-choice --set '<true or false> <the answer>'`, and a resumed run takes `code_handoff_choice` and its flag from that fact where it holds none of its own — so the choice stays asked once per run and re-asked only on §2.4's triggers, save where a session ended between the answer and the fact, which asks it once more. §2.2's secret-scan question is acted on at once, by the commit it decides, so it is not recorded: a commit that did not land asks it again.

### 7.7 Files

The files this machinery hands on lie in the run folder (`${CLAUDE_PLUGIN_ROOT}/references/context-management.md`, **Hand off by file, not paste**), each kept as `workflows-core:run-folder` §5 says. **A capture a resumed run reads back** — a review's diff and its tree id (§7.8), the tree read of `pre_existing_dirty` — is made and kept in one shell command, which exits `5` where the capture fails, before anything is kept:

    ( t=$(command mktemp -t dw-capture-XXXXXX) || exit 5; trap 'command rm -f -- "$t"' EXIT; <the capture> > "$t" || exit 5; python3 "${CLAUDE_PLUGIN_ROOT}/scripts/run-folder.py" put <folder> 'scratch/<path>' --from "$t" )

`run-folder.py` never exits `5`, so the two failures stay apart. Exit `5` is the capture's, met as the caller meets that capture failing — a tree read that read nothing as the caller's own text says, taken once more and then a stop; a diff that could not be captured as the caller meets an unreadable `review_diff_file`, stopping that unit — and nothing was kept, so no half-written or failed capture is ever found and read. Any other exit but `0` is the `put`'s, met as `workflows-core:run-folder` §2 says.

- **The plan or research file** — `/upgrade`'s `plan_file`, `/vuln`'s `research_file` — is written with `put` where the caller first writes it, from the saved result it holds, and a resumed run reads it back; every dispatch that names it attaches it. It belongs to no attempt, so its path carries none: a revert does not touch it, and the saved result it holds does not change, so a redone unit reads it as it stands, or, where its step comes round again, makes it again from that result, the same bytes either way.
- **The claims file** is the writer's receipt — the `main/results/` file `run-writer` named for the dispatch whose return the review checks, which holds that whole return. The review names it and attaches it by that path; nothing is copied.
- **Each review's diff** is `scratch/<unit>-a<n>/review-<k>.diff`, `<k>` counting the attempt's reviews from `1`, so a re-review's capture never overwrites the one the first review read. A resumed run that finds it reads it and captures nothing again: by then the tree may hold `review-fixer`'s edits, which the capture predates.
- **The tree read that records `pre_existing_dirty`** (§2.2), taken before the first edit, is kept once, and a resumed run reads it back and never reads the tree for it again: the tree then holds the run's own work. As the caller changes the set — a path a commit retires (§2.2), a fingerprint a revert re-takes (§6.3) — it writes the set as it then stands with `put`, to one path of its own, and a resumed run reads it from there. A later tree read — before the next unit, or a test of the tree — is taken where it is read, and may be written directly under `scratch/`.
- **A file made and read within one step stays a `mktemp` file** — the diff capture's index copy, §6.1's and §6.2's, §2.3's commit message, §2.7's pull-request body — and is removed as those sections say.

### 7.8 `test-baseliner` and `code-review`

Neither edits the repository — `test-baseliner` runs its tests, `code-review` reads — so each goes through `run-dispatch` (`Skill(skill: "workflows-core:reference", args: "run-folder run-dispatch")`), never `run-writer`: area `main`; the agent's file, `${CLAUDE_PLUGIN_ROOT}/agents/<agent>.md`; the model the dispatch passes; an inline return, recorded with `done <folder> <id> --from -`; and every file the input names attached. **Each input names the tree it ran on**, on a line of its own, `Tree: <tree id>` — the id §6.1's command prints for the tree as it stood just before the dispatch, naming by version the code the agent reads — so a later session reuses the result only for the tree it was taken on. The id is taken once and kept, since by the time a resumed run reaches the dispatch again a later step may have changed the tree:

- **`test-baseliner`'s capture**, made once per run before the first unit: the fact `baseline-tree`, taken where its `value` is `null`, and named by every capture dispatch of the run, a re-dispatch carrying `command_hint:` among them.
- **A unit's `<k>`-th `code-review`**: the file `scratch/<unit>-a<n>/review-<k>.tree`, the id §6.1's command printed written into it with `put` before the review's diff is captured, and attached beside the diff.

The `test-baseliner` calls `upgrade-executor` and `vuln-fixer` make themselves, for their verify, are part of that writer's dispatch, and nothing saves them apart from it.

### 7.9 The run's own edits

After each change the caller itself makes in the repository once a writer of the run has run there, call `tree-note <folder> --tree '<repo>'`, no scope, so the change never reads as `changed` when a resumed run meets a writer that ran before it (`workflows-core:run-folder` `run-writer`, *The run's own edits*):

- after each call of §2, unit-level or full, once it returns, whatever it committed — a commit hook may have rewritten a file it committed;
- after each revert the caller runs itself — §6.3's last bullet, and §7.4's step 3 — with the `node_modules` restore after it;
- after each move of the tree it makes once a unit has run: a §2.8.1 move or a switch back before a later unit (`/vuln`'s before each later CVE);
- after any other edit of its own there.

A writer's own edits, an agent's own revert among them, need none: `done` records what its dispatch changed.
