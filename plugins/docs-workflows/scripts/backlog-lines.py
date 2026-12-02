#!/usr/bin/env python3
r"""backlog-lines.py — the one line reader of the documentation backlog, <top>/.dev-workflows/docs-backlog.yml, of a
walkthrough, <top>/.dev-workflows/walkthroughs/<id>.yml, and of an interactive capture's record,
<top>/.dev-workflows/records/<id>.yml, and the export of a source repository's commit for the reader a command names:
/docs-verify's claim reader, and /docs-capture's skeleton planner.

  backlog-lines.py check --repo <top>
  backlog-lines.py moved --repo <top> --base <name> --id <id> [--id <id> ...] [--own-moves] [--records]
  backlog-lines.py edit  --repo <top> --id <id> --status <status> [--page-path <rel>] [--from <status>]
                         [--walkthrough <id>] [--block <token>]
  backlog-lines.py export --repo <clone> --commit <oid> --out <dir> --manifest <file> [--whole]
                         [--path <rel> ...]
  backlog-lines.py walk-check  --repo <top> --id <id> [--record [--roles <file>] [--covers <file>]]
  backlog-lines.py walk-stamp  --repo <top> --id <id> --page <rel> --blob <oid> --at <stamp>
  backlog-lines.py walk-record --repo <top> --id <id> --n <n> --answer <file>
  backlog-lines.py walk-new    --repo <top> --id <id> --from <file> [--record --answer <file>]
  backlog-lines.py walk-append --repo <top> --id <id> --from <file> [--record --answer <file> [--after <n>]]
  backlog-lines.py align --repo <top> --right <file> (--left <file> [--id <id>] | --left-record <id>)
  backlog-lines.py id-class --id <id>
  backlog-lines.py --selftest

It never parses the backlog as YAML -- no YAML parser ships with the plugins -- and reads it line by line, in the one
shape docs-workflows' backlog-format reference states in section 1, under "The line shape a backlog run reads.":
every line a whole item, no value continuing past the line it opens on, so that no line inside a value can pass for a
unit entry. This script is that shape's one implementer. A change to the paragraph is a change here and to --selftest,
in the same commit, and --selftest holds the two together: it reads the paragraph's reasons and the section's schema
from the reference itself, and fails where either disagrees with this script. The file is decoded as UTF-8, strictly,
and split on \n alone; a CR ends a line only before its \n. A unit entry spans from its `- id:` line to the line
before the next line at its indent opening `- `, or the next column-0 line that is neither blank nor a comment. A
walkthrough it reads the same way, in the shape docs-workflows' evidence-contract reference states in section 4, under
"The shape a walkthrough is read in.": those line rules, at most 1 MiB, and a walkthrough's own structure in place of
the backlog's units. It is that shape's one implementer too, and --selftest holds the two together as it holds the
backlog's, reading that paragraph's reasons, section 4's example and its stamp from the reference itself. A record it
reads in a walkthrough's shape less two keys, then holds to the form section 4's paragraph "The record." states, whose
reasons and example --selftest reads from the reference too.

check tests the shape. It prints {"shape": "ok", "schema_version": "<digits>"|null, "units": <n>, "duplicates":
[<id>...], "duplicates_outside_class": <n>, "ids_outside_class": <n>}: schema_version the top-level key's plain
digits where it is given once, else null; units the number of entries; duplicates each id two or more entries hold,
in file order, printed only where it is in the unit-id class, ^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$, and otherwise
counted, once per id, in duplicates_outside_class; ids_outside_class the number of entries whose id is outside that
class. Or it prints {"shape": "out", "line": <n>, "reason": "<word>"}: <n> the first line out of shape, 1-based (0 for
too-large, whose reason is the whole file), and <word> the paragraph's reason for it.

moved tells which of the --id units the base, or a branch not merged into it, has moved. It resolves the base as
refs/remotes/origin/<base>, else refs/heads/<base>, and reads HEAD's branch itself. The base moves a unit where it
moved it after HEAD's branch left it: where the unit's status in the base's backlog, read by object id within a kept
ref's limits below, differs from its working status and from its status at every merge base of HEAD with the base
(`git merge-base --all`), read the same way -- no backlog or no entry there being a status that differs. No merge base
is read where no unit's status in the base's backlog differs from its working status, and the base moves nothing where
a merge base's backlog is the base's own blob. An absent backlog on the base, or an entry absent there, moves nothing.
Where that cannot be told -- the base's backlog unreadable as a kept ref's is, no merge base (an orphan branch, a
shallow clone), git failing or timing out on the merge bases, or a merge base's backlog unreadable -- the base is
unreadable, never compared with the working backlog alone, and moves nothing. Where the base resolved as
origin/<base>, a local <base> that holds commits origin/<base> lacks -- one that is no ancestor of it -- is read as the
base is, by the same rule, so a move made there and not pushed is seen; a local <base> that is an ancestor of
origin/<base>, which then holds every move it holds, is not read, nor one HEAD is on, and one git cannot place is
unreadable. A limit: a move the local <base> holds and origin/<base> no longer does -- origin/<base> force-pushed
without it, or a local merge of a branch whose pull request was then closed -- is named as an unpushed move is, since
nothing either history holds tells the two apart. It lists `git for-each-ref
--sort=-committerdate` over refs/heads and refs/remotes/origin, each ref with its object id, full name and short name,
and drops refs/remotes/origin/HEAD, HEAD's branch, <base> and origin/<base> -- by full name, since git shortens
refs/remotes/origin/HEAD to "origin" and shortens a ref another one shadows to "heads/..." or "remotes/..." -- and
every ref whose short name is outside the branch class, ^[A-Za-z0-9_][A-Za-z0-9._/@+-]*$, which is counted in
names_outside_class and named nowhere. Of the rest, newest first, it examines at most 60, and keeps each whose object
id is a full object name, ^[0-9a-f]{40}([0-9a-f]{24})?$, that is not merged into the base and whose backlog differs
from its merge base's (or that shares no merge base with the base), stopping once it has kept 20. A kept ref's backlog
is read by its object id with `git cat-file`, at most 1 MiB, and tested as check tests one. An entry absent there, or
a ref with no backlog, is not moved. A backlog over 1 MiB, out of shape, recorded in the tree as anything but a
regular file (a symbolic link's blob is its target's name, never a file), holding one of the ids twice, or giving one
a status outside ^[a-z][a-z-]{0,31}$ -- or a ref git cannot answer for -- makes the ref unreadable. A unit is moved on
a ref where its status there differs from its status in the working backlog, which must be in shape and hold each --id
exactly once. With --own-moves it is moved only where the ref changed that status itself: where the status there also
differs from the unit's status in the backlog at the ref's merge base with the base, so that a branch cut before the
unit moved on the base, still holding the older status, moves nothing. That backlog is read by its object id within a
kept ref's limits, and one those limits make unreadable makes the ref unreadable; no backlog there, or no entry for
the unit, is a status that differs; and a ref sharing no merge base with the base is compared as without the flag.
Without it a merge base's backlog is compared with the ref's by tree entry alone, never read. The flag does not change
how the base or the local <base> is read. It prints {"moved": {<id>: [<ref>...]}, "unreadable": [<ref>...], "base":
{"moved": {<id>: [<ref>...]}, "unreadable": [<ref>...]}, "read": <n>, "more": <n>, "names_outside_class": <n>}:
moved names only the ids the base or some ref moved, the base first, by the name it resolved as -- origin/<base> or
<base> -- then the local <base>, as <base>, where it is read, then each ref by its short name, newest first; unreadable
lists the base first where it is unreadable, then the local <base> where it is read and unreadable, then each unreadable
ref; base holds the part of moved and unreadable that the base and the local <base> give, so that a caller reads a base
off it and never off a printed name, which a ref can share -- a local branch named origin/<base>, where no
remote-tracking ref shadows it, is printed as origin/<base>; read counts the refs kept, each either compared or
unreadable, and never counts the base or the local <base>; more counts every ref past the point it stopped. With
--records the object also holds, after those keys, "records": {"base": {<id>: [<name>...]}, "refs": {<id>: [{"ref":
<ref>, "ahead": <bool>}...]}, "examined": <n>}, which says what holds each --id's interactive-capture record,
.dev-workflows/records/<id>.yml: any entry a commit's tree holds at that path -- a file, a symbolic link, a directory or
a submodule's entry -- its object never read, so a record whose blob a blobless clone lacks counts; only an id something
holds appears. base names the base that holds it, by the name it resolved as, then the local <base>, as <base>, where
moved reads it. refs names, newest first, each ref that holds it among the first 60 refs past the drops -- the 60 moved
examines at most, read whether or not the 20-kept cap stopped the status read, kept or not -- less each that `git
merge-base --is-ancestor <oid> <base oid>` finds merged into the base (exit 0; any other exit, or none, leaves it in),
the base's own read covering what that one holds; ahead is false only where `git merge-base --is-ancestor <oid> HEAD`
exits 0, HEAD then holding every commit the ref does, and true on any other exit or none. examined counts the refs read,
an unreadable one among them, never the base or the local <base>. The base, the local <base> where it is read, and each
ref read are each asked by one `git ls-tree -z --full-tree <oid> -- <path>...`, every --id's path in that one call, each
id in the unit-id class. One that exits other than 0, or does not answer, is a tree git cannot read locally -- a tree a
treeless clone lacks, whether or not its promisor could answer, since git here fetches nothing -- and is never read as
no record: that base or ref is named in no records entry, and is listed in unreadable as moved lists one it cannot
answer for -- the base or the local <base> in base's unreadable too -- once, in unreadable's order, the refs newest
first, and the read goes on. So under --records unreadable also names a base or a ref whose records are unknown; such a
base or ref may also stand in moved, its status read, and read counts such a ref only where moved kept it. Where one
answers outside its form -- each entry <mode> SP <type> SP <object id> TAB <path> NUL, its mode one of 100644, 100755,
120000, 040000 and 160000, its type blob, tree or commit, its path one asked for and given once, and nothing after the
last NUL -- or where git printed a ref's object id outside the object-id class, moved exits 2. Without --records the
object is what it was before the flag, byte for byte.

edit writes one unit's move. It refuses, exit 3, the file untouched: a backlog out of shape; an --id no entry or two
entries hold; where --from is given, an entry whose status: is another -- tested before the refusals after it; where
--page-path is given, an entry with no page_path: line, or a page_path already set to another path (null, ~ and an
empty value are unset); where --walkthrough is given, an entry with no walkthrough: line, or a walkthrough already set
to another id, unset as page_path is; where --block is given, an entry with no blocked_by: line, or a blocked_by
holding anything but [] or an empty value; and a backlog that changed while it read it. Where the unit already holds
the values asked for, it writes nothing -- the file keeps its bytes and its mtime -- and prints an empty changed.
Otherwise it replaces the status: value -- and the page_path value where --page-path is given and page_path is unset,
the walkthrough value where --walkthrough is given and walkthrough is unset, and the blocked_by value, by [<token>],
where --block is given -- keeping each line's indent, key, trailing comment and line ending and every other byte;
checks that the result reads back as that edit, in shape, each of those keys holding what was asked; and writes it
atomically, a new file beside the backlog renamed over it. Immediately before the rename it reads the backlog again
and refuses, exit 3, one that no longer holds the bytes it read; after it, it reads the backlog back and requires the
bytes it wrote. That narrows the window in which another writer's change is lost to the instant between the last read
and the rename; it does not close it. Then it runs `git -C <top> diff -U0 --no-color --no-ext-diff --no-textconv --
.dev-workflows/docs-backlog.yml`. Where the lines that diff removes and adds are not exactly the lines it changed, all
inside the entry -- or git cannot show them -- it writes back the bytes it read, by the same rename, only where the
file still holds what it wrote, reads them back, and exits 4; where the file no longer holds what it wrote, it writes
nothing back and exits 2. It prints {"first": <n>, "last": <n>, "changed": [<n>...]}, the entry's first and last line
and the lines it changed; on exit 3 {"refused": "<why>", "line": <n>|null, "reason": "<word>"|null}, <why> one of
shape, id-absent, id-twice, status-differs, no-page-path, page-path-set, no-walkthrough, walkthrough-set,
no-blocked-by, blocked and changed-while-reading, and line, where it is not null, the line out of shape, the line
refused or, for a key the entry lacks, the entry's first; on exit 4 {"undone": "<why>", "first": <n>, "last": <n>,
"changed": [<n>...]}, <why> hunk-outside or diff-failed.

export writes one commit of a source repository under --out as regular files, and a manifest of them, for the reader a
command names: /docs-verify's claim reader, and /docs-capture's skeleton planner. Each reads them with Read, Grep and
Glob and runs nothing. --repo must be a clone's top level: <repo>/.git exists -- tested before
any git call, since a directory laid out as a git directory can be committed into any repository, and git run in it
would run the commands its config names -- and `git -c safe.bareRepository=explicit -C <repo> rev-parse --show-toplevel`
prints <repo>'s resolved path. Every git call export makes takes that form. It refuses, exit 3, commit-absent, where
`cat-file -e <oid>^{commit}` fails. Before any git call it opens --out's parent and --manifest's, each a real directory,
without following a link, and it makes both relative to those descriptors, so a parent swapped for a link meanwhile
carries nothing elsewhere. It lists `ls-tree -r -z -l --full-tree <oid>`, each --path a pathspec `:(literal)<p>` where
--whole is absent -- a listing git does not give within 30 seconds, as on a very large tree, is exit 2 -- and leaves
out, counting each and printing none: a symbolic link (link); a submodule (submodule); any other mode but 100644 and
100755 (other); a name not strict UTF-8, holding an empty, . or .. segment, a segment .git in any case, a control
character, U+2028, U+2029 or a bidirectional control, or above 4,096 bytes, or whose written path under --out reaches
the file system's PATH_MAX, so that no reader could open it by its absolute path (name); and a blob above 1 MiB (large).
Where the clone lacks a blob it would write -- a partial clone's, which the listing sizes BAD -- it refuses, exit 3,
blob-absent. Where what remains is above 50,000 files or 512 MiB (536,870,912 bytes) it refuses, exit 3, over-cap. None
of these refusals creates anything. Otherwise it makes --out, mode 0700, and writes each file under it at its repository
path: each directory made, mode 0700, and opened relative to its parent's descriptor without following a link; each file
created exclusively, mode 0600, relative to its directory's descriptor, without following one. A mkdir or a create
failing because the name is taken -- two names one under a file system's case folding -- or a segment is too long for
the file system skips that file, or every file under that directory, counted name; any other failure is exit 2. A path
segment named, in any case, .gitignore, .ignore or .rgignore -- which a search tool would honour, hiding other files --
or .svn, .hg, .bzr, .jj or .sl -- which the Grep tool passes over wherever they stand -- is written with .exported
appended. The contents come raw from one `cat-file --batch`, by object id -- no filter and no textconv runs -- each
header naming a blob of the size the listing gave, else exit 2, or, where it says the clone lacks the blob, blob-absent,
the partial --out left and no manifest written; where it runs past 300 seconds export refuses, exit 3, timeout, the
partial --out left for the caller to remove and no manifest written. It writes --manifest last, created exclusively
without following a link: for each file written, in tree order, its path as written and its repository path, the first
relative to --out and the second to the clone's top level, each followed by a NUL -- the two equal but for a renamed
segment. It checks nothing out, fetches nothing, and leaves the clone's index and working tree alone. It prints
{"files": <n>, "bytes": <n>, "skipped": {"link": <n>, "submodule": <n>, "other": <n>, "name": <n>, "large": <n>},
"paths": {<p>: "exported"|"absent"|"skipped"}}: files and bytes those written; each --path exported where it, or a path
under it, is in the manifest, absent where the listing holds neither, and skipped otherwise, a --path compared as git
reads a pathspec (./, // and /./ collapsed, . the whole tree, a trailing / or /. a directory alone). On exit 3 it prints
{"refused": "<why>", "files": <n>|null, "bytes": <n>|null}, <why> commit-absent, blob-absent, over-cap or timeout, the
counts those of the files it would write, null for commit-absent and blob-absent.

The walk verbs read and write the walkthrough <top>/.dev-workflows/walkthroughs/<id>.yml -- or, under --record, the
record <top>/.dev-workflows/records/<id>.yml (below), which walk-new also reads, and never writes, where its --from
takes from the record -- and run no git. walkthroughs, or records, must be a real directory and the walkthrough, or the
record, a regular file, both by lstat, each opened without following a link, the file never waited on and read to 1 MiB
and one byte, so that a larger one reads as too-large. They take a walkthrough, or a record, by --id and never compare
it with the file's own walkthrough.id, which walk-check prints.

walk-check tests the walkthrough's shape. It prints {"shape": "ok", "id": <id>|null, "unit": <id>|null, "steps":
[<n>...], "outcomes": {"confirmed": [<n>...], "differs": [<n>...], "blocked": [<n>...], "none": [<n>...]},
"differs_no_observed": [<n>...], "blocked_no_note": [<n>...], "stamp": {"state": "none"|"ok"|"out", "page": <path>|null,
"blob": <oid>|null, "reason": "<word>"|null}, "slots": [{"slot": <slot>, "after_step": <n>|null}...],
"slots_outside_class": <n>}: id and unit the walkthrough: block's two, each where it is in the unit-id class and
otherwise null; steps each step's n, in file order; outcomes each step by its result's outcome, none a step with no
result:; differs_no_observed each differs step whose observed is absent or reads as no text -- empty, null, Null, NULL,
~, or a quoted value of whitespace alone, '' and "" among them -- and blocked_no_note each blocked step whose note is;
stamp none where there is no stamp:, ok where it is in its one form -- page and blob then printed -- and otherwise out,
page and blob null and reason one of form (stamp: with anything on its line, nothing under it, or a line under it that
is not two spaces, a key, ": " and a value with nothing after it, a blank line and a comment among them), keys (the keys
under it not page, blob and at, each once, in that order), page (page no plain scalar in the page-path class, or one
above 4,096 bytes), blob (blob no plain scalar in the object-id class) and at (at no double-quoted value in the
stamp-time class, ^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$); slots each captures entry whose slot is in
the unit-id class, in file order, its after_step where that is a step number and otherwise null; slots_outside_class the
number of the others, an entry with no slot among them. Where any capture holds image, the entry of each capture that
holds one gains "image_kind": "path"|"url"|"none", after "image": <path> where that is path -- path where the image, its
scalar as YAML reads it, is in the image-path class, ^[A-Za-z0-9_][A-Za-z0-9._/-]*\.(png|jpg|jpeg|gif|webp|svg)$, with
no empty, . or .. segment, at most 4,096 bytes; url, never printed, where it is a URL by shape, one line opening
https://, at most 2,048 characters, holding no whitespace, no lone surrogate and no character backlog-run.md section 3's
class test's X names; and none otherwise, an empty value among them -- and the object gains "images_outside_class": <n>
after slots_outside_class, the captures whose image is none, one whose slot is outside its class among them. Where no
capture holds image, neither key is printed, and the object is what it was before the key. Or it prints {"shape": "out",
"line": <n>, "reason": "<word>"}, as check does, line 0 for too-large and for a file with no walkthrough: key. A step
number is ^[1-9][0-9]{0,8}$.

walk-stamp stamps the walkthrough for a walk. It removes the stamp: block, where there is one, and every step's
result: with the lines under it, and writes the stamp directly after the walkthrough: block's last line that is
neither blank nor a comment: stamp:, then `  page: <--page>`, `  blob: <--blob>` and `  at: "<--at>"`. It prints
{"stamp_line": <n>, "cleared": [<n>...]}: the stamp: line in the file it wrote, and the steps whose result it removed.

walk-record writes one step's answer. --answer names a JSON object the caller wrote, at most 64 KiB: outcome one of
confirmed, differs and blocked; observed given with differs and note with blocked, each required there and refused
anywhere else, a string holding more than whitespace, at most 2,000 characters, holding no \n, \r, U+0085, U+2028 or
U+2029; no other key. It writes `result: { outcome: <o> }`, with `, observed: "<e>"` or `, note: "<e>"` before its }, at
the step's key indent, in place of the step's result: and the lines under it, or else after the step's last line that is
neither blank nor a comment. <e> is the text on one line, \ and " escaped with \, and every other C0 control, DEL, C1
control and bidirectional control (U+061C, U+200E, U+200F, U+202A to U+202E, U+2066 to U+2069) written \uXXXX, U+FFFE
and U+FFFF too, so the line stays in shape and reads as it shows. It prints {"n": <n>, "line": <n>}, the step and the
line it wrote; its read-back decodes the value it wrote and requires the answer's text.

walk-new creates the walkthrough from --from, a JSON object the caller wrote, at most 1 MiB, holding unit, in
--walkthrough's class since it is written plain, role and environment, preconditions, a list, and steps, 1 to 200
objects, each holding action -- one of navigate, click, type, select and wait --, target -- a string or an object -- and
expect -- an object holding kind --, and no other key. A target's or an expect's keys are in ^[a-z_][a-z0-9_]{0,31}$,
less the words YAML reads as no string (null, true, false, yes, no, on, off, y, n), and every other string -- a value,
or a list's item -- is at most 500 characters and holds no \n, \r, U+0085, U+2028 or U+2029. Without --record, --from
may also hold captures, a list -- [] the same as none -- each entry holding slot, in the unit-id class and no slot
twice, after_step, a JSON integer, never a boolean, from 1 to the number of steps, shows, a string as above that is not
blank, and image, in the image-path class or a URL by shape (walk-check, above), and no other key; "from_record": true,
in place of role, environment and preconditions; and, as a step, {"record_step": <n>}, that key alone, <n> a JSON
integer, never a boolean, in the step-number class. from_record and a record_step take from the record
<top>/.dev-workflows/records/<id>.yml, --id's, which walk-new reads as walk-check --record does and never writes:
from_record its role, environment and preconditions, and a record_step its step <n>'s action, target and expect, its
result dropped, <n> a confirmed step -- each value decoded from the record's lines by the form's own read (--record,
below), held to walk-new's class as though --from had held it, and written by walk-new itself, no line of the record
copied. The file is walkthrough: with id (--id) and unit plain and role and environment double-quoted at a two-space
indent; preconditions:, each item double-quoted at a two-space indent, or [] where there is none; steps:, each
`  - n: <k>` from 1, then action plain, target double-quoted or a one-line flow mapping of double-quoted values, and
expect a flow mapping of double-quoted values, at a four-space indent; captures: only where --from holds them, after the
last step, each `  - { slot: "<slot>", after_step: <n>, shows: "<shows>", image: "<image>" }` in --from's order,
after_step plain digits; each string written as walk-record writes one, and each line ending in \n. It holds --from to
its class first, then, where --from takes from the record, the record -- exit 3, record-absent, record-form and
record-step, tested in that order (below) -- and the walkthrough's name last. It makes walkthroughs where it is absent,
mode 0777 less the umask, and creates the file exclusively: a new file beside it, mode 0666 less the umask, written and
synced, then linked to the walkthrough's name -- which fails where any entry has that name -- and removed. It prints
{"created": true, "steps": [<n>...]}.

walk-append appends the steps of --from, a JSON object holding steps alone, each a full step -- action, target and
expect -- held as walk-new holds one: a record_step is walk-new's alone, and walk-append refuses it, exit 2, as it
refuses captures and from_record. It writes them after the steps: block's last line that is neither blank nor a comment,
numbered from the last step's n + 1, each dash at the steps' indent and each key at the last step's key indent. It
prints {"appended": [<n>...]}.

--record, a bare flag on walk-check, walk-new and walk-append, has each read or write an interactive capture's record,
<top>/.dev-workflows/records/<id>.yml, in place of the walkthrough, by the same tests and the same writes, its exit-2
lines naming the record and records. A record is read in a walkthrough's shape less two keys, captures: and stamp: each
top-key there, then held to walk-new's form, line for line: each line parsed into its values, each value held to the
class of the verb that writes it -- walk-new's for the walkthrough: block, the preconditions and a step, walk-record's
for a result -- and written again as walk-new, walk-append or walk-record would write it, which must give the line's
bytes, every line ending in the file's line ending, its first line's; a blocked step is in the digest form -- its
action, a target that is sha256: and the lowercase hexadecimal SHA-256 of its normalised action and target, no expect,
and its result -- and no other step is in it. The form is out at its first line not so, with one reason: rewrite (a line
those verbs would write otherwise: another indent, quoting or spacing -- a mapping key quoted, a list written in flow, a
mapping as a block under target: or expect: among them --, a trailing comment, a raw bidirectional control, an escape
YAML does not define, a line ending not the file's, or none), line (a comment, a blank line, a key the record does not
take or one out of its place -- line 0 where the file ends before a line the form needs), class (a value outside its
class -- no string where a string goes: empty, a collection, a block under a string's key, or a plain token YAML reads
as no string, such as null, ~, true or 12; a key or a mapping walk-new does not take -- or a target in the digest class
on a step that is not blocked and holds an expect), result (a step with no result, or a result in block form), digest (a
blocked step not in the digest form, or a step with no expect on another outcome) and number (step numbers not 1 to k, k
at most 200, in file order). The normalisation is this script's alone: the action as it stands; a string target, or each
value of a mapping target but its value key, made NFKC, case-folded, NFKC again, and each run of whitespace one space
with none at either end; the bytes hashed the UTF-8 of the compact JSON list [action, target], keys sorted and nothing
escaped to ASCII. walk-check --record prints walk-check's object for the record's shape, and where it is in shape adds
"form": {"state": "written"|"out", "line": <n>|null, "reason": "<word>"|null}; where the form is written, --roles
<file>, a JSON list of 1 to 64 strings each at most 500 characters on one line, adds "role_in_roles": <bool>, whether
the record's role is one of them, whole, as text; and --covers <file>, {"steps": [<a full step walk-new takes, never a
record_step>...], at most 200, "coverage": [{"line": <n>, "steps": [<k>...]} | {"line": <n>, "uncoverable":
"<why>"}...]}, <k> 1-based indexes into steps, at least one, <why> a text of at most 2,000 characters on one line, adds
"covers": {"state": "ok"|"fail", "entries": [<k>...], "differs_without_entry": [<n>...]}: entries each 1-based coverage
entry whose line is no differs step's result: line, or one of whose steps is no step of the file, or holds a target or
expect value, kind aside, that stands in none of that differs step's own target values, expect values (kind aside) or
decoded observed text, each compared whole as its own string; differs_without_entry each differs step whose result: line
no entry names; and ok where both are empty. Where the pairs it compares would count more than 64 MiB of text -- each
pair its recorded step's values joined, times the composed step's values -- it refuses, exit 2, before comparing past
that. walk-new --record and walk-append --record take --from holding exactly one full step, never a record_step, whose
string target is not in the digest class, and --answer <file>, required, held as walk-record holds one, and write that
step with its result in one write, a blocked one in the digest form. walk-new --record, once --from and --answer are
each in their class, refuses a --from whose unit is not --id, exit 2, nothing written, since a record's unit is the id
that names it; it makes records where it is absent, as walk-new makes walkthroughs, and prints {"created": true,
"steps": [1]}. walk-append --record refuses a record out of its form, exit 3, record-form, with the form's line and
reason, then one whose unit is not --id, record-form, line null and reason unit, both before step-absent and no-steps,
and prints {"appended": [<n>]}; with --after <n>, a step number, it writes the step after recorded step <n>, numbered
<n> + 1, drops every step after <n>, and prints {"appended": [<n> + 1], "dropped": [<n>...]}. A record whose steps:
holds no step is in its form; walk-append --record refuses it, exit 3, no-steps, or step-absent under --after. On
walk-check, walk-new and walk-append, --answer, --roles, --covers and --after without --record are a usage error, as
--record on walk-stamp or walk-record is.

A written line takes the file's line ending, its first line's that has one, and a last line with none gains it where
a line is written after it. walk-stamp, walk-record and walk-append keep every line they do not write -- but the steps
walk-append --record --after drops -- byte for byte and in order, and check that before they write, with that the file
they would write reads in shape as the change asked; they write as edit does, a new file beside the walkthrough renamed
over it, the walkthrough read again immediately before the rename and refused, exit 3, changed-while-reading, where it
no longer holds the bytes they read; and after it they read the walkthrough back and require the bytes they wrote. Where
the walkthrough already holds them they write nothing. walk-new reads the file it created back the same way. On exit 3
each prints {"refused": "<why>", "line": <n>|null, "reason": "<word>"|null}, <why> one of shape (the walkthrough, or,
under --record, the record, out of its shape, line and reason as walk-check gives them), record-form (walk-append
--record: the record out of its form, line and reason as walk-check --record gives them, or holding a unit not --id,
line null and reason unit, which no shape or form reason is; walk-new taking from the record: the record out of its
shape or its form, line and reason as walk-check or walk-check --record gives them, or holding a unit not --from's, line
null and reason unit), record-absent (walk-new taking from the record: nothing at the record's path by lstat, records
absent or no entry of that name in it -- anything else standing there is exit 2, as the record's reader refuses it),
record-step (walk-new: a record_step naming no recorded step, or one whose outcome is not confirmed), step-absent
(walk-record: no step is --n; walk-append --record: none is --after), no-steps (walk-append, under --record too where
--after is not given: no steps: block, or no step in it), too-many-steps (walk-append: above 200 steps, or a step number
above 999,999,999, once appended), too-large (the file it would write above 1 MiB), changed-while-reading and exists
(walk-new: an entry has the walkthrough's name, or the record's).

align pairs two lists of walkthrough steps by the normalisation (--record, above) and prints indices alone; it runs no
git and writes nothing. --right names the skeleton's list. The left list is --left's, or the record --left-record names,
read as walk-check --record reads one: all its steps in file order -- confirmed, differs and the digest form of blocked
-- each indexed by its step number, which its form runs 1 to k. --left and --right each name a JSON object, at most
1 MiB, read for its steps member alone, every other key ignored, so that walk-new's --from serves as a left list
unchanged: 1 to 200 entries, each a full step -- action, target and expect -- or, on the left alone, {"record_step":
<n>}, each held as walk-new holds one; a list outside that class is exit 2, with a line of its own for each side. A
record_step takes, from the record --id names, its step <n>'s action, target and expect, decoded by the form's own read,
<n> a confirmed step; one with no --id is exit 2. The record, --left-record's or --id's, is read only where one is asked
for -- --id with no record_step reads none -- and after the list files are held to their class, --left first; it is
refused, exit 3, as walk-new refuses one: record-absent, then record-form, with walk-check's or walk-check --record's
line and reason, or, the record in its form, with line null and reason unit where its unit is not the id that names it,
--left-record's or --id's, its own id compared with no name; then record-step (a record_step naming no recorded step, or
one whose outcome is not confirmed). Two steps pair where their normalised action and target, the bytes the digest form
hashes, are equal; a record's digest step pairs with a step whose action is the action it states, on a line of its own
that the digest does not hold, and whose digest is its target. The pairing has the length of a longest common
subsequence of the two lists, and its pairs are chosen backwards from the last: at each place, of the pairs that can
stand there in a longest pairing, the one with the earliest right-hand index, then the latest left-hand index -- so a
tie leaves more of the skeleton after the last pair, to be asked, never less, and the answer is one. Two paired steps'
expects differ where the mappings of every key, kind included, each value normalised as a target's value is, are
unequal; a digest step holds no expect and is never compared. It prints {"pairs": [[<l>, <r>]...], "expect_differs":
[[<l>, <r>]...], "digest_pairs": [[<l>, <r>]...], "left_unpaired": [<l>...], "right_unpaired": [<r>...], "last_pair":
[<l>, <r>]|null, "left": <n>, "right": <n>}: each index 1-based and each list ascending; pairs the pairing;
expect_differs the pairs whose expects differ, and digest_pairs those a digest step stands in; left_unpaired and
right_unpaired each list's steps no pair holds; last_pair the last pair, null where there is none; left and right each
list's count. On exit 3 it prints {"refused": "<why>", "line": <n>|null, "reason": "<word>"|null}, as walk-new does.

id-class tests --id, reading and running nothing, and prints {"unit_id": <bool>, "walkthrough": <bool>}: whether it is
in the unit-id class, and in --walkthrough's class below, which edit takes and walk-new holds its --id and its unit to.

The arguments are tested before anything is read or run: --id against the unit-id class; --walkthrough against the same
class, less every value YAML reads, written plain as edit writes it, as something other than a string -- a null,
boolean, integer, float or date of YAML 1.1 or of YAML 1.2's core schema, such as null, true, y, 017, 0x1f, 1_000, 1.5,
1e3 or 2026-11-18 -- which would not read back as an id, null as no walkthrough at all (the refusal is a little wider,
refusing a few spellings of digits, _ and . that YAML reads as strings, such as 0_8 or 2026-1-5); --base against the
branch class; --status, --from and --block against ^[a-z][a-z-]{0,31}$, less the words YAML reads as something other
than a string (null, true, false, yes, no, on, off, y, n); --page-path against ^[A-Za-z0-9_][A-Za-z0-9._/-]*\.md$ with
no empty, . or .. segment; --repo, a directory, which moved and edit also hold to being a git work tree's top level, and
export to the absolute-path class -- opening with /, and holding no control character, U+2028, U+2029 or bidirectional
control -- and to being a clone's top level, as its paragraph says; --commit against ^[0-9a-f]{40}([0-9a-f]{24})?$;
--out and --manifest against the absolute-path class, each absent by lstat, in a parent that is a real directory by
lstat, and not naming one entry -- one base name in one directory, however spelled; each --path against the
relative-path class -- not empty, opening with neither / nor -, holding no .. segment and none of those characters --
valid UTF-8 and at most 4,096 bytes. A walk verb's --id is in the unit-id class, walk-new's in --walkthrough's, since it
writes the id plain; align's --id and --left-record in the unit-id class; --page in the page-path class, as --page-path,
and at most 4,096 bytes; --blob in the object-id class, as --commit; --at in the stamp-time class; --n and --after each
a step number; --answer, --from, --roles, --covers, --left and --right in the absolute-path class, the file each names a
regular file by lstat, opened without following a link and never waited on, its content held as its verb's paragraph
says. id-class answers for its --id rather than refusing it. --own-moves, --records, --whole and --record take no value;
export takes --whole, a --path, or both; align takes --right and exactly one of --left and --left-record, and --id with
--left alone; a walk verb takes every flag its usage line names outside brackets, and the flags bracketed after --record
only with it, --answer then required. A flag given twice (--id to moved and --path to export aside), or as --flag=value,
refuses the run. <top>/.dev-workflows must be a real directory and the backlog a regular file, both by lstat: a symbolic
link to either is refused, never followed, and the backlog is opened without following a link and never waited on.

What it prints of the backlog, a walkthrough, a record, a ref or an argument is line numbers, counts, fixed words,
align's step indices, moved --records' booleans, and values that passed a class test: a unit id, a walkthrough's or a
record's id and unit and a slot in the unit-id class, a branch name in the branch class, the schema version's digits, a
--path in the relative-path class, a stamp's page and blob in the page-path and object-id classes, a step number, a
capture's image in the image-path class. A value that fails is counted, never printed, not even in an error; an observed
text or a note is never printed, nor a record's role, environment, precondition, target or expect, nor a --roles or
--covers file's text, nor a capture's shows, nor an image that is a URL, nor any text of align's lists. Outside
--selftest it opens no file but the backlog, a walkthrough under .dev-workflows/walkthroughs/, a record under
.dev-workflows/records/, the JSON files a walk verb or align names and those export makes, and writes nothing but the
backlog, that walkthrough or that record -- walk-new making walkthroughs, or under --record records, where it is absent
-- and, for export, the files under --out and the file --manifest names; it runs git as an argument list, never a shell,
with a 30-second timeout per call -- export's one cat-file --batch, 300 seconds -- in its own environment less every
variable whose name starts with GIT_, plus GIT_TERMINAL_PROMPT=0, GIT_OPTIONAL_LOCKS=0 and GIT_NO_LAZY_FETCH=1. Git's
stderr is never printed.

Exit 0: it ran, and the answer is the one JSON object on stdout -- for check, the shape in or out. Exit 2: it could not
run -- an argument outside its class, a usage error, --repo no directory or no work tree's top level, .dev-workflows or
the backlog refused as above or unreadable, git not run or not answering where moved must have an answer (HEAD, the
base, the branch list, and under --records an ls-tree's reply out of form, or a ref's object id outside its class), the
working backlog out of shape or not holding an --id once (moved), a write that failed (the backlog unchanged), export's
own -- --repo no clone's top level, --out or --manifest refused as above, git not listing the commit or not giving a
blob as it listed it, or a write of the export that failed, a partial --out then left --, a walk verb's own --
walkthroughs or the walkthrough, or under --record, or where walk-new takes from it, records or the record, refused as
above or unreadable, the file --answer, --from, --roles or --covers names outside its class, walk-new --record's --from
holding a unit not --id, the --covers test past its work cap, a write of the walkthrough or the record that failed, the
file as it was, or one not reading back as written --, align's own -- the file --left or --right names outside its
class, a --left record_step with no --id, records or the record refused as above or unreadable -- or an internal error;
stdout is empty and stderr holds one line, "backlog-lines: not run (<why>)", <why> fixed text. Three exits 2 follow
edit's write, each with a <why> of its own: a write -- the edit's or its undo's -- not reading back as written; an undo
not written, since the backlog no longer held the edit's bytes but another writer's; and an undo that failed on its own
write, the backlog then read again and found to hold the edit's bytes exactly -- where that read finds other bytes, the
undo counts as blocked, and where it fails, as a write not reading back. Exit 3: edit refused on the file's content
before writing, the file untouched; export refused the commit -- commit-absent, blob-absent or over-cap, nothing
created, or timeout or a blob-absent its cat-file --batch met, a partial --out left and no manifest; or a walk verb
refused on the walkthrough's content, or the record's, nothing written; or align refused on the record's content --
record-absent, record-form or record-step. Exit 4: edit undone; the file holds the bytes it read. A walk verb never
exits 4. --selftest exits 0 when every case passes and 1 otherwise.

The caller's rule, which fails closed. Any exit but 0, 3 and 4 -- a crash's 1, a signal's -- is read as 2, and so is a
stdout that is not one JSON object. check or moved exiting anything but 0 is a stop, never a skip: never read as in
shape, as no duplicate, as nothing moved or, under --records, as no record held. Under --records a base named in base's
unreadable, or a ref named in unreadable, holds records unknown, never read as holding none. export exiting 3 leaves
that commit unread, and exiting anything else but 0 -- a 4 among them -- is a stop; either way a partial --out is the
caller's to remove with its scratch. edit exiting 3 or 4 ends the unit, the backlog as it was. edit exiting 2 ends the
unit and stops the run, and what the caller then does with the backlog turns on stderr's one line, matched whole. Only
"backlog-lines: not run (the edit was written and its undo failed on its own write, so the backlog still holds the edit,
unchecked; restore the backlog from the copy taken before the edit)" has the caller restore the backlog from the copy it
took before the edit. Every other line -- the read-back and the blocked undo after a write among them, an exit 2 before
any write, and a crash or a stderr it cannot read -- leaves the backlog as it is, to be compared with that copy:
restoring there could overwrite another writer's change, and leaving it is the side that cannot destroy one. A walk verb
exiting 4 is read as exiting 2. walk-check and id-class exiting anything but 0 is a stop, never a skip: never read as in
shape or in class. walk-stamp, walk-record, walk-new and walk-append exiting 3 wrote nothing, and exiting anything else
but 0 stop the run, the walkthrough's state taken as unknown, whatever stderr's line says, since no copy of a
walkthrough is taken and no undo is made. walk-check --record's form out, like its shape out, is a record the caller
refuses and never copies, and the caller reads role_in_roles and covers only where the form is written, the one place
they are printed. walk-new --record exiting 3, exists, leaves the record that stands as it was, never replaced. walk-new
exiting 3, record-absent, record-form or record-step, wrote nothing and left the record as it was, its record-form a
record to refuse, as walk-append --record's is. align exiting 3, record-absent, record-form or record-step, left the
record as it was, its record-form a record to refuse; align exiting anything else but 0 is a stop, never a skip: never
read as an alignment. walk-append --record exiting 3 wrote nothing -- record-form being a record to refuse, as
walk-check --record's form out is -- and exiting anything else but 0 leaves the record's state unknown, as the
walkthrough's is. A caller that passed --roles or --covers and finds no form, or its key absent, reads the record as
refused: never as written, as a role among the roles, or as covered. A capture whose entry reads image_kind none, or
whose slot is outside its class, holds no image a caller uses; one whose entry reads url holds a URL by shape alone,
never backlog-run.md section 11's URL, and a caller holds it to that URL before any page references it.

Python standard library only.
"""

import argparse
import contextlib
import errno
import hashlib
import io
import json
import os
import posixpath
import re
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
BACKLOG_DIR = ".dev-workflows"
BACKLOG_NAME = "docs-backlog.yml"
BACKLOG_PATH = BACKLOG_DIR + "/" + BACKLOG_NAME
SHAPE_CAP = 8 * 1024 * 1024  # bytes: a larger backlog is out of shape, too-large
REF_CAP = 1024 * 1024  # bytes: a larger backlog on a ref is unreadable
EXAMINE_CAP = 60  # refs examined at most, newest first
READ_REFS_CAP = 20  # refs kept and read at most
GIT_TIMEOUT = 30  # seconds, every git call
EXPORT_FILE_CAP = 1048576  # bytes: a larger blob is not exported, counted large
EXPORT_FILES_CAP = 50000  # files: an export that would write more is refused, over-cap
EXPORT_BYTES_CAP = 536870912  # bytes: an export that would write more is refused, over-cap
EXPORT_TIMEOUT = 300  # seconds: export's one cat-file --batch
EXPORT_NAME_CAP = 4096  # bytes: a longer tree name is not exported, counted name; a longer --path is refused
WALK_DIR = "walkthroughs"  # under .dev-workflows: <id>.yml
RECORD_DIR = "records"  # under .dev-workflows: <id>.yml, an interactive capture's record, read and written by --record
RECORD_TREE = BACKLOG_DIR + "/" + RECORD_DIR  # where moved --records asks of a ref's tree for <id>.yml
WALK_CAP = 1024 * 1024  # bytes: a larger walkthrough, or record, is out of shape, too-large
ROLES_CAP = 64  # roles walk-check --record's --roles file holds at most
# characters: the --covers test's work at most -- each pair it compares counts its recorded step's text times the
# composed step's values -- past which it is refused, exit 2, so two files at their 1 MiB caps never run for minutes
COVERS_WORK_CAP = 64 * 1024 * 1024
ANSWER_CAP = 64 * 1024  # bytes: walk-record's --answer file at most
STEPS_FILE_CAP = 1024 * 1024  # bytes: walk-new's and walk-append's --from file at most, and each of align's lists
ANSWER_TEXT_CAP = 2000  # characters: an observed text or a note
STEP_TEXT_CAP = 500  # characters: each string walk-new or walk-append writes
STEPS_CAP = 200  # steps a walkthrough holds once walk-new or walk-append has written
STAMP_PAGE_CAP = 4096  # bytes: a stamp's page, and walk-stamp's --page, at most -- EXPORT_NAME_CAP's figure
IMAGE_PATH_CAP = 4096  # bytes: a capture's image in the image-path class at most
URL_CAP = 2048  # characters: a capture's image that is a URL by shape at most
URL_PREFIX = "https://"  # what a capture's image that is a URL by shape opens with

# Every pattern that tests a whole value is used with fullmatch and is ASCII; digits are [0-9].
UNIT_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", re.ASCII)
STATUS_RE = re.compile(r"[a-z][a-z-]{0,31}", re.ASCII)
STATUS_RESERVED = ("null", "true", "false", "yes", "no", "on", "off", "y", "n")  # YAML reads these as no string
# A plain scalar YAML reads as something other than a string, in every form the unit-id class lets through: YAML 1.1's
# null, bool, int, float and date, by its type repository's expressions (PyYAML resolves the same less y, n and the
# spec's wider float), a date's month and day taken at one digit or two as some loaders read one; and YAML 1.2 core's
# null, bool, int and float. edit writes --walkthrough plain, so such a value would not read back as an id: null, the
# one that matters most, as no walkthrough at all. The pattern is a little wider than those forms: it also takes a few
# spellings of digits, _ and . near them that YAML reads as strings, such as 0_8, as the docstring says.
NON_STRING_RE = re.compile(
    r"null|Null|NULL"
    r"|y|Y|yes|Yes|YES|n|N|no|No|NO|true|True|TRUE|false|False|FALSE|on|On|ON|off|Off|OFF"
    r"|0b[01_]+|0o[0-7]+|0x[0-9a-fA-F_]+|[0-9][0-9_]*"
    r"|[0-9][0-9_]*\.[0-9._]*(?:[eE][-+]?[0-9]+)?|[0-9]+(?:\.[0-9]*)?[eE][-+]?[0-9]+"
    r"|[0-9]{4}-[0-9]{1,2}-[0-9]{1,2}", re.ASCII)
PAGE_PATH_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._/-]*\.md", re.ASCII)
OBJECT_ID_RE = re.compile(r"[0-9a-f]{40}([0-9a-f]{24})?", re.ASCII)
# One entry of `git ls-tree -z`, its NUL set aside: <mode> SP <type> SP <object id> TAB <path>. moved --records holds
# the mode and the type to the sets below, and the path to the ones it asked for.
LS_TREE_RE = re.compile(rb"([0-9]{6}) ([a-z]+) ([0-9a-f]{40}(?:[0-9a-f]{24})?)\t([^\0]*)", re.ASCII)
LS_TREE_MODES = (b"100644", b"100755", b"120000", b"040000", b"160000")  # a file, a link, a tree, a submodule
LS_TREE_TYPES = (b"blob", b"tree", b"commit")
BRANCH_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._/@+-]*", re.ASCII)  # read-only-repos section 3's class
STAMP_AT_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", re.ASCII)  # STAMP_AT: --at
STEP_N_RE = re.compile(r"[1-9][0-9]{0,8}", re.ASCII)  # a step number: a walkthrough's `- n:`, --n and --after
JSON_KEY_RE = re.compile(r"[a-z_][a-z0-9_]{0,31}", re.ASCII)  # a key of a target or an expect walk-new writes
DIGEST_RE = re.compile(r"sha256:[0-9a-f]{64}", re.ASCII)  # a not-done step's target in a record: _digest's
# IMAGE_PATH: a capture's image as a path, with no empty, . or .. segment and at most IMAGE_PATH_CAP bytes besides.
IMAGE_PATH_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._/-]*\.(png|jpg|jpeg|gif|webp|svg)", re.ASCII)
SINGLE_FLAGS = ("--repo", "--base", "--status", "--page-path", "--own-moves", "--from", "--walkthrough",
                "--block", "--commit", "--out", "--manifest", "--whole", "--page", "--blob", "--at", "--n",
                "--answer", "--record", "--roles", "--covers", "--after", "--records", "--left", "--right",
                "--left-record")  # each taken once: a second refuses the run
# backlog-run.md section 3's X: the characters its relative-path and absolute-path classes, and export's names, refuse.
X_RE = re.compile(r"[\x00-\x1f\x7f-\x9f  ‪-‮⁦-⁩]")

# The reasons, one word each, the paragraph's: --selftest holds this tuple to it.
REASONS = ("block-scalar", "anchor", "alias", "tag", "tab", "control", "encoding", "unclosed-quote",
           "unclosed-flow", "trailing", "key", "continuation", "units-twice", "units-not-block", "entry-opener",
           "duplicate-key", "indent", "status", "too-large")
# A walkthrough's reasons, evidence-contract section 4's paragraph's: --selftest holds this tuple to it. The backlog's
# line reasons -- REASONS less units-twice, units-not-block, entry-opener and status, which are its structure's --
# then the walkthrough's structure's own.
WALK_REASONS = ("block-scalar", "anchor", "alias", "tag", "tab", "control", "encoding", "unclosed-quote",
                "unclosed-flow", "trailing", "key", "continuation", "duplicate-key", "indent", "too-large",
                "top-key", "walkthrough", "step-opener", "step-number", "step-key", "action", "outcome", "result",
                "capture")
# Why walk-check reads a stamp as out of its form; the file stays in shape.
STAMP_REASONS = ("form", "keys", "page", "blob", "at")
# Why a record in its shape is out of walk-new's form, evidence-contract section 4's *The record*: --selftest holds
# this tuple to that paragraph.
FORM_REASONS = ("rewrite", "line", "class", "result", "digest", "number")
ACTIONS = ("navigate", "click", "type", "select", "wait")  # evidence-contract section 4's closed vocabulary
OUTCOMES = ("confirmed", "differs", "blocked")
TOP_KEYS = ("walkthrough", "stamp", "preconditions", "steps", "captures")
RECORD_TOP_KEYS = ("walkthrough", "preconditions", "steps")  # a record's: captures: and stamp: are top-key there
STEP_KEYS = ("n", "action", "target", "expect", "result")
RESULT_KEYS = ("outcome", "observed", "note")
CAPTURE_KEYS = ("slot", "after_step", "shows", "image")

# The fixed <why> of every exit 2; none carries a value from the command line, the backlog or a ref.
WHY_USAGE = "usage: an unknown subcommand or flag, a flag without its value, or a flag given twice"
WHY_REPO = "--repo is not a directory"
WHY_ID = "--id is outside the unit-id class"
WHY_BASE = "--base is outside the branch class"
WHY_STATUS = "--status is outside the status class"
WHY_PAGE_PATH = "--page-path is outside the page-path class"
WHY_FROM = "--from is outside the status class"
WHY_WALKTHROUGH = ("--walkthrough is outside the unit-id class, or is a spelling YAML reads as no string, "
                   "or one near such a spelling")
WHY_BLOCK = "--block is outside the status class"
WHY_DIR = "<top>/.dev-workflows is not a real directory (absent, or a symbolic link)"
WHY_FILE = "the backlog is not a regular file (absent, a symbolic link, or another kind of file)"
WHY_READ = "the backlog could not be read"
WHY_NO_GIT = "git could not be run in --repo"
WHY_NOT_TOP = "--repo is not the top level of a git work tree"
WHY_HEAD = "git could not read HEAD in --repo"
WHY_NO_BASE = "--base names neither origin/<base> nor a local branch <base>"
WHY_LIST = "git could not list the branches of --repo"
WHY_WORKING_SHAPE = "the working backlog is out of shape (run check)"
WHY_WORKING_ID = "an --id is not held by exactly one unit of the working backlog"
WHY_WRITE = "the backlog could not be written; it is unchanged"
# After a write, three: only WHY_UNDO tells the caller to restore; the other two leave the backlog as it is.
WHY_UNDO = ("the edit was written and its undo failed on its own write, so the backlog still holds the edit, "
            "unchecked; restore the backlog from the copy taken before the edit")
WHY_RACED = ("a write of the backlog -- the edit's or its undo's -- did not read back as written: another writer's "
             "bytes, or a failed read; leave the backlog as it is and compare it with the copy taken before the edit")
WHY_UNDO_BLOCKED = ("the edit was written, and its undo was not: the backlog no longer held the edit's bytes but "
                    "another writer's, so nothing was written back; leave the backlog as it is and compare it with "
                    "the copy taken before the edit")
WHY_INTERNAL = "internal error"
# export's.
WHY_REPO_ABS = "--repo is outside the absolute-path class"
WHY_COMMIT = "--commit is outside the object-id class"
WHY_OUT = "--out is outside the absolute-path class, already exists, or its parent is not a real directory"
WHY_MANIFEST = ("--manifest is outside the absolute-path class, already exists, its parent is not a real directory, "
                "or it is --out")
WHY_PATH = "--path is outside the relative-path class, is not UTF-8, or is above 4,096 bytes"
WHY_CLONE = "--repo is not a clone's top level: it holds no .git, or git does not name it its top level"
WHY_TREE = "git could not list the commit's tree"
WHY_BLOB = "git did not give a blob of the commit as its listing named it"
WHY_EXPORT_WRITE = "the export could not be written"
# The walk verbs'.
WHY_WALK_ID = ("--id is outside the unit-id class, or is a spelling YAML reads as no string, or one near such a "
               "spelling")
WHY_PAGE = "--page is outside the page-path class"
WHY_BLOB_ARG = "--blob is outside the object-id class"
WHY_AT = "--at is outside the stamp-time class"
WHY_N = "--n is outside the step-number class"
WHY_ANSWER_PATH = "--answer is outside the absolute-path class"
WHY_STEPS_PATH = "--from is outside the absolute-path class"
WHY_WALK_DIR = "<top>/.dev-workflows/walkthroughs is not a real directory (absent, or a symbolic link)"
WHY_WALK_FILE = "the walkthrough is not a regular file (absent, a symbolic link, or another kind of file)"
WHY_WALK_READ = "the walkthrough could not be read"
WHY_ANSWER = "the answer file is outside its class"
WHY_STEPS_FILE = "the --from file is outside its class"
WHY_WALK_WRITE = "the walkthrough could not be written; it is as it was"
WHY_WALK_RACED = ("a write of the walkthrough did not read back as written: another writer's bytes, or a failed "
                  "read; the walkthrough's state is unknown")
# The record's, under --record: the walkthrough's texts, naming the record.
WHY_AFTER = "--after is outside the step-number class"
WHY_ROLES_PATH = "--roles is outside the absolute-path class"
WHY_COVERS_PATH = "--covers is outside the absolute-path class"
WHY_RECORD_DIR = "<top>/.dev-workflows/records is not a real directory (absent, or a symbolic link)"
WHY_RECORD_FILE = "the record is not a regular file (absent, a symbolic link, or another kind of file)"
WHY_RECORD_READ = "the record could not be read"
WHY_ROLES = "the --roles file is outside its class"
WHY_COVERS = "the --covers file is outside its class"
WHY_COVERS_COST = "the --covers test would compare more than 64 MiB of text, so it was not run"
WHY_RECORD_WRITE = "the record could not be written; it is as it was"
WHY_RECORD_RACED = ("a write of the record did not read back as written: another writer's bytes, or a failed read; "
                    "the record's state is unknown")
WHY_RECORDS = ("git could not tell which refs hold a record: its ls-tree of the base or a ref answered outside its "
               "form, or it printed a ref's object id outside the object-id class")
WHY_LEFT_PATH = "--left is outside the absolute-path class"
WHY_RIGHT_PATH = "--right is outside the absolute-path class"
WHY_LEFT_RECORD = "--left-record is outside the unit-id class"
WHY_LEFT = "the --left file is outside its class"
WHY_RIGHT = "the --right file is outside its class"
WHY_LEFT_ID = "the --left file holds a record_step, and no --id names the record it is taken from"
WHY_RECORD_UNIT = "under --record, the --from file's unit is not --id: a record's unit is the id that names it"

_IO = {"git": 0, "reads": 0, "writes": 0}  # what a run did, for --selftest's "nothing read or written"


class NotRun(Exception):
    """The script cannot run; its one argument is the fixed <why>."""


class Out(Exception):
    """A line out of shape: (line, reason), the reason one of REASONS."""

    def __init__(self, line, reason):
        assert reason in REASONS, reason
        super().__init__(line, reason)
        self.line, self.reason = line, reason


class WalkOut(Out):
    """A walkthrough's line out of shape for its structure: (line, reason), the reason one of WALK_REASONS. A line out
    of the backlog's line rules is an Out, whose reason is one of WALK_REASONS too."""

    def __init__(self, line, reason):
        assert reason in WALK_REASONS, reason
        Exception.__init__(self, line, reason)
        self.line, self.reason = line, reason


# ---- the shape: one line at a time ----

class _Value:
    """A value on its key's or its dash's line: kind (empty, plain, squote, dquote or flow), the span [start, end) of
    its token in the line, and the token's text (a plain scalar's without its trailing spaces)."""
    __slots__ = ("kind", "start", "end", "text")

    def __init__(self, kind, start, end, text):
        self.kind, self.start, self.end, self.text = kind, start, end, text


class _Item:
    """A key, or a sequence item, and what may hang under it: opens is True only for a key whose value is empty."""
    __slots__ = ("line", "key", "value", "opens", "had_child", "inner")

    def __init__(self, line, key, value, inner=None):
        self.line, self.key, self.value, self.inner = line, key, value, inner
        self.opens = value is not None and value.kind == "empty"
        self.had_child = False


class _Frame:
    """An open block: its indent, map or seq, its role (root, units, entry or None), its last item, and its entry."""
    __slots__ = ("indent", "kind", "role", "last", "entry")

    def __init__(self, indent, kind, role=None, entry=None):
        self.indent, self.kind, self.role, self.entry, self.last = indent, kind, role, entry, None


class _Entry:
    """A unit entry: its first and last line, its id (a plain scalar's text) and its keys at the entry's key indent."""
    __slots__ = ("first", "last", "id", "keys")

    def __init__(self, first, uid):
        self.first, self.last, self.id, self.keys = first, None, uid, {}


class _Shape:
    __slots__ = ("schema_version", "entries", "texts")

    def __init__(self, schema_version, entries, texts):
        self.schema_version, self.entries, self.texts = schema_version, entries, texts


KEY_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_-]*):(?= |\Z)", re.ASCII)
DIGITS_RE = re.compile(r"[0-9]{1,20}", re.ASCII)
CLOSER = {"[": "]", "{": "}"}


def _chars(n, line):
    """Out where the line holds a tab or a control character: any C0 control, a CR not ending the line before its \\n,
    DEL, a C1 control (U+0080 to U+009F, U+0085 among them), U+2028, U+2029, U+FFFE or U+FFFF."""
    for ch in line:
        o = ord(ch)
        if ch == "\t":
            raise Out(n, "tab")
        if o < 0x20 or 0x7F <= o <= 0x9F or o in (0x2028, 0x2029, 0xFFFE, 0xFFFF):
            raise Out(n, "control")


def _quoted(line, j):
    """The index just past the quoted scalar opening at line[j], closed on this line ('' inside single quotes, a
    backslash escaping the next character inside double quotes); None where it is not closed."""
    q, i = line[j], j + 1
    while i < len(line):
        c = line[i]
        if q == '"' and c == "\\":
            i += 2
            continue
        if c == q:
            if q == "'" and i + 1 < len(line) and line[i + 1] == "'":
                i += 2
                continue
            return i + 1
        i += 1
    return None


def _trailing(n, line, end):
    """Out unless what follows a closed quote or flow collection is nothing, spaces, or spaces and a comment."""
    rest = line[end:]
    tail = rest.lstrip(" ")
    if tail and not (tail[0] == "#" and len(tail) < len(rest)):
        raise Out(n, "trailing")


def _flow(n, line, j):
    """The index just past the flow collection opening at line[j], its brackets balanced outside quotes on this line.
    Two families of YAML tokenizer read a flow collection -- pure-Python PyYAML's, and libyaml's with YAML 1.2's --
    and they disagree about a `?` and about where a quote opens a quoted scalar, which can hide a bracket. The shape
    admits only what both read alike, and on one line:
    - a plain scalar ends at a ` #`, a `,`, `[`, `]`, `{` or `}`, or a `:` before a space, one of `,[]{}` or the line's
      end; spaces do not end it, and a quote or a `#` inside it is the scalar's;
    - a `?` outside quotes anywhere in the collection is out of shape (key): one family ends a plain scalar there and
      opens a key, the other keeps it in the scalar;
    - a quote outside a plain scalar opens a quoted scalar, which must close on this line, and only directly after
      `[`, `{`, `,` or a `:` a space follows, spaces between; a quote anywhere else -- after a closed quote or bracket,
      a `- `, or a `:` with no space after it -- is out of shape (unclosed-quote), since one family opens a quoted
      scalar there and the other does not;
    - a `#` outside a plain scalar, or after a space, opens a comment, which leaves the collection open
      (unclosed-flow); an anchor, an alias or a tag where a token starts is out of shape.
    """
    stack, i, plain = [], j, False
    while i < len(line):
        c = line[i]
        if c == " ":
            i += 1
            continue
        if c == "#" and (line[i - 1] == " " or not plain):  # a comment: the rest of the line is not the collection's
            break
        if c == "?":  # the two tokenizer families read it differently, inside a plain scalar or out of one
            raise Out(n, "key")
        if plain:
            if not (c in ",[]{}" or (c == ":" and (i + 1 == len(line) or line[i + 1] in " ,[]{}"))):
                i += 1
                continue
            plain = False  # the scalar ends here, and c is read as the token it opens
        if c in "&*!":
            raise Out(n, {"&": "anchor", "*": "alias", "!": "tag"}[c])
        if c in "'\"":
            k = i - 1
            while line[k] == " ":
                k -= 1
            if not (line[k] in "[{," or (line[k] == ":" and k + 1 < i)):  # not where both families open a scalar
                raise Out(n, "unclosed-quote")
            end = _quoted(line, i)
            if end is None:
                raise Out(n, "unclosed-quote")
            i = end
            continue
        if c in "[{":
            stack.append(c)
            i += 1
            continue
        if c in "]}":
            if not stack or CLOSER[stack.pop()] != c:
                raise Out(n, "unclosed-flow")
            i += 1
            if not stack:
                return i
            continue
        if c in ",:" or (c == "-" and (i + 1 == len(line) or line[i + 1] == " ")):  # a token of its own
            i += 1
            continue
        i, plain = i + 1, True
    raise Out(n, "unclosed-flow")


def _value(n, line, pos):
    """The value that opens at or after line[pos], once the spaces before it are passed; Out where it is no value
    the shape admits."""
    j = pos
    while j < len(line) and line[j] == " ":
        j += 1
    if j == len(line) or (line[j] == "#" and j > pos):
        return _Value("empty", pos, pos, "")
    c = line[j]
    if c in "|>":
        raise Out(n, "block-scalar")
    if c in "&*!":
        raise Out(n, {"&": "anchor", "*": "alias", "!": "tag"}[c])
    if c in "'\"":
        end = _quoted(line, j)
        if end is None:
            raise Out(n, "unclosed-quote")
        _trailing(n, line, end)
        return _Value("squote" if c == "'" else "dquote", j, end, line[j:end])
    if c in "[{":
        end = _flow(n, line, j)
        _trailing(n, line, end)
        return _Value("flow", j, end, line[j:end])
    # A plain scalar: not opening with a reserved or flow indicator, nor with a -, ? or : that opens a structure.
    if c in "#%@`,]}" or (c in "-?:" and (j + 1 == len(line) or line[j + 1] == " ")):
        raise Out(n, "continuation")
    k = line.find(" #", j)
    body = (line[j:] if k < 0 else line[j:k]).rstrip(" ")
    if ": " in body or body.endswith(":"):  # a mapping inside the value: no plain scalar
        raise Out(n, "continuation")
    return _Value("plain", j, j + len(body), body)


def _mapping(n, line, col):
    """(key, value) where line[col:] is `key:` or `key: value`, the key in the grammar; None where it is no mapping
    line; Out where it is a key outside the grammar, a quoted key or a `? ` key."""
    x = line[col:]
    if x == "?" or x.startswith("? "):
        raise Out(n, "key")
    m = KEY_RE.match(x)
    if m:
        return m.group(1), _value(n, line, col + m.end())
    if x[0] in "'\"":
        end = _quoted(line, col)
        if end is not None:
            after = line[end:].lstrip(" ")
            if after.startswith(":") and (len(after) == 1 or after[1] == " "):
                raise Out(n, "key")
        return None
    if x[0] in "[{":
        return None
    k = x.find(" #")
    body = (x if k < 0 else x[:k]).rstrip(" ")
    if ": " in body or body.endswith(":"):
        raise Out(n, "key")
    return None


def _seq(n, line, col):
    """("map", key, value, key column) or ("value", value) for the item a `- ` line at col opens; Out where the
    item is empty, its value left to the lines below."""
    j = col + 1
    while j < len(line) and line[j] == " ":
        j += 1
    if j == len(line) or line[j] == "#":
        raise Out(n, "continuation")
    got = _mapping(n, line, j)
    if got is not None:
        return "map", got[0], got[1], j
    return "value", _value(n, line, j)


class _Reader:
    """The structure of one backlog, a line at a time: a stack of open blocks, the units key, the entries."""

    def __init__(self):
        self.stack = [_Frame(0, "map", "root")]
        self.entries, self.schema, self.units_item = [], [], None

    def line(self, n, line, i, seq):
        """Place one line that is neither blank nor a comment, at indent i; Out where it is out of shape. Every entry
        the line closes is checked for its status: key only once the line itself has passed, since a line out of
        shape inside an entry -- one under-indented among its keys -- closes nothing."""
        closing = []
        while self.stack[-1].indent > i:
            frame = self.stack.pop()
            if frame.role == "entry":
                frame.entry.last = n - 1
                closing.append(frame.entry)
        self._place(n, line, i, seq)
        for entry in closing:
            if "status" not in entry.keys:
                raise Out(entry.first, "status")

    def end(self, last_line):
        while len(self.stack) > 1:
            frame = self.stack.pop()
            if frame.role == "entry":
                frame.entry.last = last_line
                if "status" not in frame.entry.keys:
                    raise Out(frame.entry.first, "status")

    def _place(self, n, line, i, seq):
        top = self.stack[-1]
        if top.indent < i:  # a block under top's last item
            item = top.last
            if item is None or item.inner is not None:  # nothing to hang under, or between a dash and its keys
                raise Out(n, "indent")
            if not item.opens:  # a value continuing past its line
                raise Out(n, "continuation")
            if item.had_child:  # a second block under one key, at another indent
                raise Out(n, "indent")
            item.had_child = True
            units = item is self.units_item
            if units and not seq:
                raise Out(n, "entry-opener")
            top = _Frame(i, "seq" if seq else "map", "units" if units else None)
            self.stack.append(top)
        if top.kind == "map":
            if seq:  # a block sequence at its key's own indent, or a dash among a mapping's keys
                raise Out(n, "indent")
            got = _mapping(n, line, i)
            if got is None:
                raise Out(n, "continuation")
            key, value = got
            item = _Item(n, key, value)
            if top.role == "root" and key == "units":
                if self.units_item is not None:
                    raise Out(n, "units-twice")
                if not (value.kind == "empty" or (value.kind == "flow" and value.text == "[]")):
                    raise Out(n, "units-not-block")
                self.units_item = item
            elif top.role == "root" and key == "schema_version":
                self.schema.append(value)
            elif top.role == "entry":
                if key in top.entry.keys:
                    raise Out(n, "duplicate-key")
                top.entry.keys[key] = item
                if key == "status" and value.kind != "plain":
                    raise Out(n, "status")
            top.last = item
            return
        if not seq:  # a line at a sequence's indent that does not open `- `
            raise Out(n, "indent")
        got = _seq(n, line, i)
        if top.role == "units" and (got[0] != "map" or got[1] != "id" or got[2].kind != "plain"):
            raise Out(n, "entry-opener")
        if got[0] == "value":
            top.last = _Item(n, None, got[1])
            return
        key, value, col = got[1], got[2], got[3]
        top.last = _Item(n, None, None, inner=col)
        inner = _Frame(col, "map")
        first = _Item(n, key, value)
        if top.role == "units":
            inner.role, inner.entry = "entry", _Entry(n, value.text)
            inner.entry.keys[key] = first
            self.entries.append(inner.entry)
        inner.last = first
        self.stack.append(inner)


def read_shape(data):
    """The backlog's shape, a _Shape, where `data` is in it; Out at the first line out of it."""
    reader = _Reader()
    texts, last = _read_lines(data, SHAPE_CAP, reader)
    reader.end(last)
    sv = None
    if len(reader.schema) == 1 and reader.schema[0].kind == "plain" and DIGITS_RE.fullmatch(reader.schema[0].text):
        sv = reader.schema[0].text
    return _Shape(sv, reader.entries, texts)


def _read_lines(data, cap, reader):
    """The line rules every shape this script reads shares, the backlog's and a walkthrough's: Out(0, too-large)
    above `cap` bytes; each line decoded as UTF-8, strictly, split on \\n alone, a CR ending a line only before its
    \\n, and held to _chars; `---` as line 1 only; indentation ASCII spaces only; a line opening `- ` at column 0 out
    of shape. Each line that is neither blank nor a comment goes to reader.line(n, line, indent, seq). Returns the
    lines' texts, each with its CR, and the number of the last line."""
    if len(data) > cap:
        raise Out(0, "too-large")
    segs = data.split(b"\n")
    texts = []
    for k, raw in enumerate(segs):
        n = k + 1
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            raise Out(n, "encoding")
        texts.append(text)
        line = text[:-1] if text.endswith("\r") and k < len(segs) - 1 else text  # a CRLF line ending
        _chars(n, line)
        if n == 1 and line == "---":
            continue
        i = len(line) - len(line.lstrip(" "))
        rest = line[i:]
        if rest and rest[0].isspace():  # indentation holding anything but ASCII spaces
            raise Out(n, "indent")
        if not rest or rest[0] == "#":
            continue
        seq = rest == "-" or rest.startswith("- ")
        if i == 0 and seq:  # a line opening `- ` at column 0
            raise Out(n, "indent")
        reader.line(n, line, i, seq)
    return texts, len(segs) - 1 if segs[-1] == b"" else len(segs)


# ---- the backlog on disk ----

def _open_dir(top):
    """A descriptor of <top>/.dev-workflows, a real directory by lstat and opened without following a link."""
    path = os.path.join(top, BACKLOG_DIR)
    try:
        st = os.lstat(path)
    except OSError:
        raise NotRun(WHY_DIR)
    if not stat.S_ISDIR(st.st_mode):
        raise NotRun(WHY_DIR)
    try:
        dfd = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0))
    except OSError:
        raise NotRun(WHY_DIR)
    fst = os.fstat(dfd)
    if not stat.S_ISDIR(fst.st_mode) or (fst.st_dev, fst.st_ino) != (st.st_dev, st.st_ino):
        os.close(dfd)
        raise NotRun(WHY_DIR)
    return dfd


def _read_file_at(dfd, name, cap, why_file, why_read):
    """(bytes, mode) of the file `name` in the open directory `dfd` -- at most `cap` + 1 bytes, which is enough to call
    it too large. It is a regular file by lstat, opened without following a link and never waited on; anything else
    is NotRun(why_file), and a failed read NotRun(why_read)."""
    try:
        st = os.stat(name, dir_fd=dfd, follow_symlinks=False)
    except OSError:
        raise NotRun(why_file)
    if not stat.S_ISREG(st.st_mode):
        raise NotRun(why_file)
    try:
        fd = os.open(name, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0), dir_fd=dfd)
    except OSError:
        raise NotRun(why_read)
    try:
        fst = os.fstat(fd)
        if not stat.S_ISREG(fst.st_mode) or (fst.st_dev, fst.st_ino) != (st.st_dev, st.st_ino):
            raise NotRun(why_file)
        chunks, left = [], cap + 1
        while left > 0:
            b = os.read(fd, min(left, 1 << 20))
            if not b:
                break
            chunks.append(b)
            left -= len(b)
    except OSError:
        raise NotRun(why_read)
    finally:
        os.close(fd)
    return b"".join(chunks), stat.S_IMODE(fst.st_mode)


def _read_at(dfd):
    """(bytes, mode) of the backlog in the open .dev-workflows `dfd`, as _read_file_at reads a file, to SHAPE_CAP."""
    return _read_file_at(dfd, BACKLOG_NAME, SHAPE_CAP, WHY_FILE, WHY_READ)


def _read_backlog(top):
    """(bytes, mode) of <top>'s backlog, as _read_at reads it."""
    dfd = _open_dir(top)
    try:
        got = _read_at(dfd)
    finally:
        os.close(dfd)
    _IO["reads"] += 1
    return got


class _Changed(Exception):
    """The backlog no longer held what a write expected to replace, so nothing was written."""


def _replace_at(dfd, name, data, mode, expect, read_now):
    """The shared atomic write, the backlog's and a walkthrough's: replace the file `name` in the open directory `dfd`
    with `data` -- a new file beside it, written, given `mode` and synced, renamed over it, and the rename synced where
    the platform allows. Nothing is written through a link.

    Immediately before the rename it reads the file again with read_now(), through the same directory descriptor, and
    where the file no longer holds `expect` it removes its new file and raises _Changed, the file untouched. That
    narrows the window in which another writer's change is lost to the instant between that read and the rename; it
    does not close it, since no lock is shared with other writers. OSError or NotRun where it cannot write: the rename
    has then not happened."""
    tmpname = None
    try:
        tmpname = ".%s.%d.%s.tmp" % (name, os.getpid(), os.urandom(4).hex())
        fd = os.open(tmpname, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600, dir_fd=dfd)
        try:
            view = memoryview(data)
            while view:
                view = view[os.write(fd, view):]
            os.fchmod(fd, mode)
            os.fsync(fd)
        finally:
            os.close(fd)
        if read_now() != expect:  # the last look before the rename: the window stays open only from here
            raise _Changed()
        os.replace(tmpname, name, src_dir_fd=dfd, dst_dir_fd=dfd)
        tmpname = None
        _IO["writes"] += 1
        with contextlib.suppress(OSError):
            os.fsync(dfd)
    finally:
        if tmpname is not None:
            with contextlib.suppress(OSError):
                os.unlink(tmpname, dir_fd=dfd)


def _write_backlog(top, data, mode, expect):
    """Replace the backlog with `data` by _replace_at, its last look _read_at's. _Changed where the backlog no longer
    holds `expect`; OSError or NotRun where it cannot write."""
    dfd = _open_dir(top)
    try:
        _replace_at(dfd, BACKLOG_NAME, data, mode, expect, lambda: _read_at(dfd)[0])
    finally:
        with contextlib.suppress(OSError):  # so an OSError always means the rename did not happen
            os.close(dfd)


# ---- git ----

GIT_SET = {"GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0", "GIT_NO_LAZY_FETCH": "1"}


def _git_env():
    """The script's environment less every GIT_ variable -- so a stray GIT_DIR, GIT_WORK_TREE or GIT_INDEX_FILE never
    points git away from <top> -- plus no prompt, no optional lock and no fetch of an object a partial clone lacks."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_SET)
    return env


def _git(top, *args):
    """(git's exit code, its stdout) for `git -C <top> <args>`, an argument list and no shell, within GIT_TIMEOUT
    seconds; None where git cannot be started or does not finish. Its stderr is discarded, never printed."""
    _IO["git"] += 1
    try:
        r = subprocess.run(["git", "-C", top, *args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, env=_git_env(), timeout=GIT_TIMEOUT)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.returncode, r.stdout


def _require_top(top):
    """NotRun unless <top> is the top level of a git work tree."""
    r = _git(top, "rev-parse", "--show-toplevel")
    if r is None:
        raise NotRun(WHY_NO_GIT)
    path = r[1].rstrip(b"\n")
    if r[0] != 0 or not path or os.path.realpath(os.fsdecode(path)) != os.path.realpath(top):
        raise NotRun(WHY_NOT_TOP)


def _oid(r):
    """The object id a `git rev-parse` or `git merge-base` answered with; None where it did not."""
    if r is None or r[0] != 0:
        return None
    text = r[1].decode("ascii", "replace").strip()
    return text if OBJECT_ID_RE.fullmatch(text) else None


# ---- check ----

def cmd_check(top):
    data, _ = _read_backlog(top)
    try:
        shape = read_shape(data)
    except Out as o:
        return 0, {"shape": "out", "line": o.line, "reason": o.reason}
    counts = {}
    for e in shape.entries:
        counts[e.id] = counts.get(e.id, 0) + 1
    return 0, {"shape": "ok", "schema_version": shape.schema_version, "units": len(shape.entries),
               "duplicates": [i for i, c in counts.items() if c > 1 and _unit_id(i)],
               "duplicates_outside_class": sum(1 for i, c in counts.items() if c > 1 and not _unit_id(i)),
               "ids_outside_class": sum(1 for e in shape.entries if not _unit_id(e.id))}


# ---- moved ----

ABSENT, ERROR = "absent", "error"
FILE_MODES = (b"100644", b"100755")


def _tree_entry(top, commit):
    """(mode, type, object id) of the backlog in `commit`'s tree; ABSENT where there is none; ERROR where git cannot
    say."""
    r = _git(top, "ls-tree", "-z", "--full-tree", commit, "--", BACKLOG_PATH)
    if r is None or r[0] != 0:
        return ERROR
    for record in r[1].split(b"\0"):
        head, tab, name = record.partition(b"\t")
        fields = head.split(b" ")
        if tab and name == BACKLOG_PATH.encode() and len(fields) == 3:
            return fields[0], fields[1], fields[2].decode("ascii", "replace")
    return ABSENT


def _read_blob(top, entry):
    """The backlog's bytes at a tree entry, read by object id: a regular file's mode, a blob, at most REF_CAP bytes;
    ERROR otherwise."""
    mode, kind, blob = entry
    if mode not in FILE_MODES or kind != b"blob" or not OBJECT_ID_RE.fullmatch(blob):
        return ERROR
    size = _git(top, "cat-file", "-s", blob)
    text = size[1].strip() if size is not None and size[0] == 0 else b""
    if not text.isdigit() or int(text) > REF_CAP:
        return ERROR
    r = _git(top, "cat-file", "blob", blob)
    if r is None or r[0] != 0 or len(r[1]) != int(text):
        return ERROR
    return r[1]


def _ref_blob(top, base_oid, oid, with_base=False):
    """None where the ref is not kept: merged into the base, no backlog in its tree, or the same backlog as its merge
    base's. ERROR where it is kept and cannot be read. Otherwise the backlog's bytes, at most REF_CAP of them, read by
    object id. With with_base, a kept ref's answer is a pair: that answer, and the backlog's tree entry at the ref's
    merge base with the base -- ABSENT where there is no merge base, or no backlog in its tree."""
    if not OBJECT_ID_RE.fullmatch(oid):
        return ERROR
    r = _git(top, "merge-base", "--is-ancestor", oid, base_oid)
    if r is None or r[0] not in (0, 1):
        return ERROR
    if r[0] == 0:
        return None
    entry = _tree_entry(top, oid)
    if entry is ERROR:
        return ERROR
    if entry is ABSENT:
        return None
    mb = _git(top, "merge-base", base_oid, oid)
    if mb is None or mb[0] not in (0, 1):
        return ERROR
    mb_oid, mb_entry = _oid(mb), ABSENT
    if mb_oid is not None:  # with no merge base at all the ref is kept: there is nothing to compare it with
        mb_entry = _tree_entry(top, mb_oid)
        if mb_entry is ERROR:
            return ERROR
        if mb_entry == entry:
            return None
    blob = _read_blob(top, entry)
    return (blob, mb_entry) if with_base else blob


def _statuses(blob, ids):
    """{id: status} of each of `ids` an entry of the backlog `blob` holds; None where the backlog is unreadable: ERROR,
    out of shape, holding one of the ids twice, or giving one a status outside the status class."""
    if blob is ERROR:
        return None
    try:
        shape = read_shape(blob)
    except Out:
        return None
    got = {}
    for uid in ids:
        hits = [e for e in shape.entries if e.id == uid]
        if len(hits) > 1 or (hits and not STATUS_RE.fullmatch(hits[0].keys["status"].value.text)):
            return None
        if hits:
            got[uid] = hits[0].keys["status"].value.text
    return got


UNKNOWN = "unknown"


def _base_moves(top, base_oid, own, ids):
    """The ids the base itself moved since HEAD's branch left it: each whose status in the base's backlog differs from
    its working status and from its status at every merge base of HEAD with the base (`git merge-base --all`), no
    backlog or no entry at a merge base being a status that differs. UNKNOWN where that cannot be told: the base's
    backlog unreadable as a kept ref's is; no merge base (an orphan branch, a shallow clone), or git failing or timing
    out on the merge bases; or a merge base's backlog unreadable. An empty set where no id's status there differs from
    the working one, read before any merge base is, or where a merge base's backlog is the base's own blob."""
    entry = _tree_entry(top, base_oid)
    if entry is ERROR:
        return UNKNOWN
    if entry is ABSENT:
        return set()
    tip = _statuses(_read_blob(top, entry), ids)
    if tip is None:
        return UNKNOWN
    differ = [uid for uid in ids if uid in tip and tip[uid] != own[uid]]
    if not differ:
        return set()
    r = _git(top, "merge-base", "--all", "HEAD", base_oid)
    if r is None or r[0] != 0:
        return UNKNOWN
    forks = r[1].decode("ascii", "replace").split()
    if not forks or not all(OBJECT_ID_RE.fullmatch(f) for f in forks):
        return UNKNOWN
    entries = [_tree_entry(top, fork) for fork in forks]
    if entry in entries:  # the base's backlog is a merge base's: it moved nothing since
        return set()
    if ERROR in entries:
        return UNKNOWN
    at_forks = []
    for fork_entry in entries:
        got = {} if fork_entry is ABSENT else _statuses(_read_blob(top, fork_entry), differ)
        if got is None:
            return UNKNOWN
        at_forks.append(got)
    return {uid for uid in differ if all(tip[uid] != at.get(uid) for at in at_forks)}


def _records(top, members, refs, ids):
    """moved --records' member, and what it could not read: which of `members` -- the base, and the local <base> where
    moved reads it, each a (name, object id) -- and which of `refs` -- the first EXAMINE_CAP refs moved lists past its
    drops, each an (object id, short name), newest first -- hold each id's record, .dev-workflows/records/<id>.yml: any
    entry the tree holds at that path, a file, a link, a tree or a submodule's entry, its object never read. A ref `git
    merge-base --is-ancestor <oid> <base>` finds merged into the base (exit 0) is left out, the base's own read
    covering what it holds; examined counts the refs left. Each member and each ref left is read by one `git ls-tree -z
    --full-tree <oid> -- <path>...`, every id's path in that one call, each id in the unit-id class; a ref holding a
    record carries ahead, false only where `git merge-base --is-ancestor <oid> HEAD` exits 0. A member or a ref whose
    ls-tree exits other than 0, or does not answer, is a tree git cannot read here -- as in a treeless clone, whether
    or not its promisor could answer, since git is run with GIT_NO_LAZY_FETCH and fetches nothing -- so its records
    are unknown, never "no record": it is named in no entry of the member, it is returned among those unread, and the
    read goes on (R11b). NotRun where a ref's object id is outside its class, or where an ls-tree answers outside its
    form: an entry not <mode> SP <type> SP <object id> TAB <path> NUL, its mode or type outside its set, its path one
    not asked for or given twice, or bytes after the last NUL. (the member, the names of the members unread, in
    `members`' order, the indices in `refs` of the refs unread, in `refs`' order)"""
    base_oid = members[0][1]
    read, at = [], []
    for i, (oid, name) in enumerate(refs):
        if not OBJECT_ID_RE.fullmatch(oid):
            raise NotRun(WHY_RECORDS)
        merged = _git(top, "merge-base", "--is-ancestor", oid, base_oid)
        if merged is not None and merged[0] == 0:
            continue
        read.append((name, oid))
        at.append(i)
    paths = {("%s/%s.yml" % (RECORD_TREE, uid)).encode("ascii"): uid for uid in ids}
    by_base, by_ref, members_unread, refs_unread = {}, {}, [], []
    for k, (name, oid) in enumerate(members + read):
        r = _git(top, "ls-tree", "-z", "--full-tree", oid, "--", *(p.decode("ascii") for p in paths))
        if r is None or r[0] != 0:  # a tree git cannot read here: its records unknown, and the read goes on
            if k < len(members):
                members_unread.append(name)
            else:
                refs_unread.append(at[k - len(members)])
            continue
        entries = r[1].split(b"\0")
        if entries[-1] != b"":  # bytes after the last NUL, or an entry with none
            raise NotRun(WHY_RECORDS)
        held = set()
        for entry in entries[:-1]:
            m = LS_TREE_RE.fullmatch(entry)
            if (m is None or m.group(1) not in LS_TREE_MODES or m.group(2) not in LS_TREE_TYPES
                    or m.group(4) not in paths or paths[m.group(4)] in held):
                raise NotRun(WHY_RECORDS)
            held.add(paths[m.group(4)])  # the path resolved against the set asked for, never an id parsed out of it
        holds = [uid for uid in ids if uid in held]
        if not holds:
            continue
        if k < len(members):
            for uid in holds:
                by_base.setdefault(uid, []).append(name)
            continue
        behind = _git(top, "merge-base", "--is-ancestor", oid, "HEAD")
        ahead = behind is None or behind[0] != 0
        for uid in holds:
            by_ref.setdefault(uid, []).append({"ref": name, "ahead": ahead})
    return ({"base": {uid: by_base[uid] for uid in ids if uid in by_base},
             "refs": {uid: by_ref[uid] for uid in ids if uid in by_ref}, "examined": len(read)},
            members_unread, refs_unread)


def cmd_moved(top, base, ids, own_moves=False, records=False):
    _require_top(top)
    data, _ = _read_backlog(top)
    try:
        working = read_shape(data)
    except Out:
        raise NotRun(WHY_WORKING_SHAPE)
    own = {}
    for uid in ids:
        hits = [e for e in working.entries if e.id == uid]
        if len(hits) != 1:
            raise NotRun(WHY_WORKING_ID)
        own[uid] = hits[0].keys["status"].value.text
    head = _git(top, "symbolic-ref", "--quiet", "HEAD")
    if head is None or head[0] not in (0, 1):
        raise NotRun(WHY_HEAD)
    head_ref = head[1].decode("utf-8", "surrogateescape").strip() if head[0] == 0 else None
    base_oid = base_name = None
    for ref, name in (("refs/remotes/origin/" + base, "origin/" + base), ("refs/heads/" + base, base)):
        base_oid = _oid(_git(top, "rev-parse", "--verify", "--quiet", "--end-of-options", ref + "^{commit}"))
        if base_oid is not None:
            base_name = name
            break
    if base_oid is None:
        raise NotRun(WHY_NO_BASE)
    # The full name is listed beside the short one, and the drops compare full names: the short name of
    # refs/remotes/origin/HEAD is "origin", and a local branch can shadow another ref's short name.
    r = _git(top, "for-each-ref", "--sort=-committerdate", "--format=%(objectname) %(refname) %(refname:short)",
             "refs/heads", "refs/remotes/origin")
    if r is None or r[0] != 0:
        raise NotRun(WHY_LIST)
    drop = {"refs/remotes/origin/HEAD", "refs/heads/" + base, "refs/remotes/origin/" + base, head_ref}
    remaining, outside = [], 0
    for row in r[1].decode("utf-8", "surrogateescape").split("\n"):
        if not row:
            continue
        parts = row.split(" ")
        if len(parts) != 3:
            outside += 1
            continue
        oid, full, short = parts
        if full in drop:
            continue
        if not BRANCH_RE.fullmatch(short):
            outside += 1
            continue
        remaining.append((oid, short))
    moved, unreadable, examined, kept = {}, [], 0, 0
    by_base = _base_moves(top, base_oid, own, ids)
    if by_base is UNKNOWN:
        unreadable.append(base_name)
    else:
        for uid in by_base:
            moved[uid] = [base_name]
    base_moved = {uid: list(names) for uid, names in moved.items()}
    base_unreadable = list(unreadable)
    members = [(base_name, base_oid)]
    # A local <base> holding commits origin/<base> lacks -- one that is no ancestor of it, read only where the base
    # resolved as origin/<base> and HEAD is not on the local <base> -- is read as the base is, so a move made there and
    # not pushed is seen. A local <base> that is an ancestor of origin/<base> holds nothing origin/<base> lacks.
    if base_name != base and head_ref != "refs/heads/" + base:
        local_oid = _oid(_git(top, "rev-parse", "--verify", "--quiet", "--end-of-options",
                              "refs/heads/" + base + "^{commit}"))
        if local_oid is not None and local_oid != base_oid:
            behind = _git(top, "merge-base", "--is-ancestor", local_oid, base_oid)
            by_local = UNKNOWN if behind is None or behind[0] not in (0, 1) else (
                set() if behind[0] == 0 else _base_moves(top, local_oid, own, ids))
            if behind is None or behind[0] != 0:  # read, as the base is: its records too
                members.append((base, local_oid))
            if by_local is UNKNOWN:
                unreadable.append(base)
                base_unreadable.append(base)
            else:
                for uid in by_local:
                    moved.setdefault(uid, []).append(base)
                    base_moved.setdefault(uid, []).append(base)
    unread = []  # the index in remaining of each ref unreadable names
    for k, (oid, name) in enumerate(remaining):
        if examined == EXAMINE_CAP or kept == READ_REFS_CAP:
            break
        examined += 1
        got = _ref_blob(top, base_oid, oid, own_moves)
        if got is None:
            continue
        kept += 1
        blob, mb_entry = got if own_moves and got is not ERROR else (got, ABSENT)
        theirs = _statuses(blob, ids)
        # With --own-moves a ref moves a unit only where it changed the unit's status itself: the status at its merge
        # base, read as the ref's own backlog is read, is the other status it must differ from. No backlog there, or
        # no entry for the unit, differs from any status.
        at_base = {}
        if theirs is not None and mb_entry is not ABSENT:
            at_base = _statuses(_read_blob(top, mb_entry), ids)
        if theirs is None or at_base is None:
            unreadable.append(name)
            unread.append(k)
            continue
        for uid, status in theirs.items():
            if status != own[uid] and status != at_base.get(uid):
                moved.setdefault(uid, []).append(name)
    found = None
    if records:  # the first EXAMINE_CAP refs past the drops, whether or not the kept cap stopped the loop above
        found, members_unread, refs_unread = _records(top, members, remaining[:EXAMINE_CAP], ids)
        # R11b: a base member or a ref whose tree git cannot read here is unreadable, as moved lists one it cannot
        # answer for -- the base, then the local <base>, then each ref, newest first, each once.
        base_unreadable = [n for n in dict.fromkeys((base_name, base)) if n in base_unreadable or n in members_unread]
        unreadable = base_unreadable + [remaining[k][1] for k in sorted(set(unread) | set(refs_unread))]
    got = {"moved": {uid: moved[uid] for uid in ids if uid in moved}, "unreadable": unreadable,
           "base": {"moved": {uid: base_moved[uid] for uid in ids if uid in base_moved},
                    "unreadable": base_unreadable},
           "read": kept, "more": len(remaining) - examined, "names_outside_class": outside}
    if found is not None:
        got["records"] = found
    return 0, got


# ---- edit ----

HUNK_RE = re.compile(rb"@@ -([0-9]+)(?:,([0-9]+))? \+([0-9]+)(?:,([0-9]+))? @@")


def _diff_lines(out):
    """(the old side's removed line numbers, the new side's added ones) of a diff's hunks, each hunk's body read
    against its header; None where a body does not match its header."""
    removed, added = set(), set()
    lines = out.split(b"\n")
    k = 0
    while k < len(lines):
        m = HUNK_RE.match(lines[k])
        k += 1
        if not m:
            continue
        old, left_old = int(m.group(1)), int(m.group(2) if m.group(2) is not None else 1)
        new, left_new = int(m.group(3)), int(m.group(4) if m.group(4) is not None else 1)
        while left_old > 0 or left_new > 0:
            if k == len(lines):
                return None
            body = lines[k]
            k += 1
            mark = body[:1]
            if mark == b"\\":
                continue
            if mark == b" " and left_old > 0 and left_new > 0:
                old, new, left_old, left_new = old + 1, new + 1, left_old - 1, left_new - 1
            elif mark == b"-" and left_old > 0:
                removed.add(old)
                old, left_old = old + 1, left_old - 1
            elif mark == b"+" and left_new > 0:
                added.add(new)
                new, left_new = new + 1, left_new - 1
            else:
                return None
    return removed, added


def _scalar_text(value):
    """A scalar value's text -- page_path's or walkthrough's -- as YAML reads it, where this reader can say; None where
    it cannot."""
    if value.kind == "plain":
        return value.text
    if value.kind == "squote":
        return value.text[1:-1].replace("''", "'")
    if value.kind == "dquote" and "\\" not in value.text:
        return value.text[1:-1]
    return None


def _replace(line, value, new):
    """`line` with `value`'s token replaced by `new`; an empty value takes ` <new>` right after its colon. The indent,
    the key, any trailing comment and the line ending are kept."""
    if value.kind == "empty":
        return line[:value.start] + " " + new + line[value.start:]
    return line[:value.start] + new + line[value.end:]


def _undo_failed(top, new_data):
    """The <why> for an undo whose own write failed. The write can fail before its last look at the backlog, so what
    the backlog holds is read here, and WHY_UNDO -- the one text that has the caller restore from its copy -- is
    returned only where that read finds the edit's bytes exactly: any other bytes are another writer's
    (WHY_UNDO_BLOCKED), and a read that fails is a failed read (WHY_RACED). This is the only place WHY_UNDO is
    chosen."""
    try:
        now = _read_backlog(top)[0]
    except Exception:
        return WHY_RACED
    return WHY_UNDO if now == new_data else WHY_UNDO_BLOCKED


def _refuse(why, line=None, reason=None):
    return 3, {"refused": why, "line": line, "reason": reason}


def _set_unset(entry, key, new, texts, absent, taken):
    """Set `key`'s value to `new` in `texts` where it is unset -- null, ~, or an empty value with no block under it --
    and leave it where it already reads as `new`. The refusal where the entry has no such line (`absent`, at the
    entry's first line) or the line holds anything else (`taken`, at its line); None otherwise."""
    item = entry.keys.get(key)
    if item is None:
        return _refuse(absent, entry.first)
    unset = (item.value.kind == "empty" and not item.had_child) or (
        item.value.kind == "plain" and item.value.text in ("null", "~"))
    if unset:
        texts[item.line - 1] = _replace(texts[item.line - 1], item.value, new)
    elif item.had_child or _scalar_text(item.value) != new:
        return _refuse(taken, item.line)
    return None


def cmd_edit(top, uid, status, page_path, from_status=None, walkthrough=None, block=None):
    _require_top(top)
    data, mode = _read_backlog(top)
    try:
        shape = read_shape(data)
    except Out as o:
        return _refuse("shape", o.line, o.reason)
    hits = [e for e in shape.entries if e.id == uid]
    if not hits:
        return _refuse("id-absent")
    if len(hits) > 1:
        return _refuse("id-twice")
    entry = hits[0]
    st = entry.keys["status"]
    if from_status is not None and st.value.text != from_status:  # the move asked for starts from another status
        return _refuse("status-differs", st.line)
    texts = list(shape.texts)
    texts[st.line - 1] = _replace(texts[st.line - 1], st.value, status)
    if page_path is not None:
        refused = _set_unset(entry, "page_path", page_path, texts, "no-page-path", "page-path-set")
        if refused is not None:
            return refused
    if walkthrough is not None:
        refused = _set_unset(entry, "walkthrough", walkthrough, texts, "no-walkthrough", "walkthrough-set")
        if refused is not None:
            return refused
    if block is not None:
        bb = entry.keys.get("blocked_by")
        if bb is None:
            return _refuse("no-blocked-by", entry.first)
        if not ((bb.value.kind == "empty" and not bb.had_child) or (bb.value.kind == "flow" and bb.value.text == "[]")):
            return _refuse("blocked", bb.line)
        texts[bb.line - 1] = _replace(texts[bb.line - 1], bb.value, "[" + block + "]")
    new_data = "\n".join(texts).encode("utf-8")
    changed = [k + 1 for k, (a, b) in enumerate(zip(shape.texts, texts)) if a != b]
    result = {"first": entry.first, "last": entry.last, "changed": changed}
    if not changed:  # the unit already holds these values: nothing is written, and the file keeps its bytes and mtime
        return 0, result
    # What it is about to write must read back as the edit, in shape, the entry where it was, each key asked for
    # holding what was asked.
    try:
        after = read_shape(new_data)
    except Out:
        raise NotRun(WHY_INTERNAL)
    back = [e for e in after.entries if e.id == uid]
    keys = back[0].keys if len(back) == 1 else {}
    if (len(back) != 1 or (back[0].first, back[0].last) != (entry.first, entry.last)
            or keys["status"].value.text != status
            or (page_path is not None and _scalar_text(keys["page_path"].value) != page_path)
            or (walkthrough is not None and _scalar_text(keys["walkthrough"].value) != walkthrough)
            or (block is not None and (keys["blocked_by"].value.kind, keys["blocked_by"].value.text)
                != ("flow", "[" + block + "]"))
            or not all(entry.first <= k <= entry.last for k in changed)):
        raise NotRun(WHY_INTERNAL)
    try:
        _write_backlog(top, new_data, mode, data)
    except _Changed:
        return _refuse("changed-while-reading")
    except OSError:
        raise NotRun(WHY_WRITE)
    # What landed must be what it wrote, byte for byte, before git is asked about it. Where it is not, another writer
    # replaced it after the rename, and writing back the bytes this run read would lose that writer's change too.
    try:
        landed = _read_backlog(top)[0]
    except Exception:
        landed = None
    if landed != new_data:
        raise NotRun(WHY_RACED)
    why = None
    try:
        r = _git(top, "diff", "-U0", "--no-color", "--no-ext-diff", "--no-textconv", "--", BACKLOG_PATH)
        lines = _diff_lines(r[1]) if r is not None and r[0] == 0 else None
        if lines is None:
            why = "diff-failed"
        elif lines[0] != set(changed) or lines[1] != set(changed):
            why = "hunk-outside"
    except Exception:  # whatever went wrong after the write, the write is undone
        why = "diff-failed"
    if why is None:
        return 0, result
    # The undo writes back only over the edit's own bytes. Which of three things went wrong decides what the caller
    # may do: only an undo that failed on its own write, over a backlog read again and found to hold the edit, leaves
    # the edit in place for the caller's copy to replace.
    try:
        _write_backlog(top, data, mode, new_data)
    except (_Changed, NotRun):  # the backlog no longer held the edit's bytes: another writer's change stands
        raise NotRun(WHY_UNDO_BLOCKED)
    except OSError:  # the undo's own write failed, perhaps before its last look: what the backlog holds is read now
        raise NotRun(_undo_failed(top, new_data))
    try:
        landed = _read_backlog(top)[0]
    except Exception:
        landed = None
    if landed != data:  # the undo landed and another writer replaced it, or it cannot be read back
        raise NotRun(WHY_RACED)
    return 4, dict({"undone": why}, **result)


# ---- export ----

XGIT = ("git", "-c", "safe.bareRepository=explicit", "-C")  # every git call export makes in a source repository
# A search tool reads the first three as rules that hide other files, and the Grep tool passes over the other five
# wherever they stand: a segment of any of these names, in any case, is written with RENAMED_SUFFIX appended.
RENAMED = (b".gitignore", b".ignore", b".rgignore", b".svn", b".hg", b".bzr", b".jj", b".sl")
RENAMED_SUFFIX = b".exported"
SKIP_ERRNOS = (errno.EEXIST, errno.ENAMETOOLONG)  # a name taken under case folding, or a segment too long: skipped
_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
_DIR_FLAGS = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | _NOFOLLOW


def _xgit(repo, *args):
    """_git for a source repository: `git -c safe.bareRepository=explicit -C <repo> <args>`, the same environment,
    timeout and discarded stderr."""
    _IO["git"] += 1
    try:
        r = subprocess.run([*XGIT, repo, *args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, env=_git_env(), timeout=GIT_TIMEOUT)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.returncode, r.stdout


def _abs_path(s):
    """backlog-run.md section 3's absolute-path class: --repo, --out and --manifest."""
    return s.startswith("/") and X_RE.search(s) is None


def _rel_path(s):
    """backlog-run.md section 3's relative-path class, valid UTF-8 and at most EXPORT_NAME_CAP bytes: --path."""
    try:
        size = len(s.encode("utf-8"))
    except UnicodeEncodeError:
        return False
    return (s != "" and s[0] not in "/-" and ".." not in s.split("/") and X_RE.search(s) is None
            and size <= EXPORT_NAME_CAP)


def _open_parent(path, why):
    """(a descriptor of `path`'s parent, a real directory opened without following a link, and `path`'s base name as
    bytes), where that base name -- neither empty, . nor .. -- names nothing there by lstat; NotRun(why) otherwise.
    export makes --out and --manifest relative to these descriptors, so a parent swapped for a link after the test
    carries nothing elsewhere."""
    head, base = os.path.split(os.fsencode(path))
    if base in (b"", b".", b".."):
        raise NotRun(why)
    try:
        fd = os.open(head, _DIR_FLAGS)
    except OSError:
        raise NotRun(why)
    try:
        os.stat(base, dir_fd=fd, follow_symlinks=False)
    except FileNotFoundError:
        return fd, base
    except OSError:
        pass
    os.close(fd)
    raise NotRun(why)


def _fresh(path, why):
    """NotRun(why) unless `path` is absent by lstat and its parent is a real directory by lstat: _open_parent's test,
    its descriptor closed."""
    os.close(_open_parent(path, why)[0])


def _same_place(a, b):
    """Whether the paths `a` and `b`, each in a real directory, name one entry: one base name, in one directory."""
    (ha, ba), (hb, bb) = os.path.split(os.fsencode(a)), os.path.split(os.fsencode(b))
    return ba == bb and os.path.samefile(ha, hb)


def _name_in_class(raw):
    """A tree name export writes: strict UTF-8, at most EXPORT_NAME_CAP bytes, no empty, . or .. segment, no segment
    .git in any case, and no character X_RE names."""
    if len(raw) > EXPORT_NAME_CAP:
        return False
    try:
        name = raw.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return X_RE.search(name) is None and all(s not in ("", ".", "..") and s.lower() != ".git"
                                             for s in name.split("/"))


def _written_segment(seg):
    """The segment as export writes it: one of RENAMED, in any case, with RENAMED_SUFFIX appended."""
    return seg + RENAMED_SUFFIX if seg.lower() in RENAMED else seg


def _make_dir(name, dfd):
    """mkdir `name`, mode 0700, in the open directory `dfd`: export's one mkdir, which --selftest wraps."""
    os.mkdir(name, 0o700, dir_fd=dfd)


def _create_file(name, dfd):
    """A descriptor of the new file `name` in the open directory `dfd`: created exclusively, mode 0600, through no
    link. export's one create, which --selftest wraps."""
    return os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW, 0o600, dir_fd=dfd)


def _dir_at(root, want, made, failed):
    """A descriptor of the directory `want`, a tuple of repository segments, under the open directory `root`, each
    level by its written segment: made here where this export has not made it yet, and opened relative to its
    parent's descriptor without following a link. None where a level's mkdir fails EEXIST or ENAMETOOLONG -- that
    level is then in `failed` -- and NotRun on any other failure. A level is keyed by its repository segments, so two
    that write one name -- a renamed segment beside a committed one already ending .exported -- never share a
    directory: the second mkdir fails EEXIST."""
    fd = None
    try:
        fd = os.dup(root)
        for i, seg in enumerate(want):
            key, name = want[:i + 1], _written_segment(seg)
            if key not in made:
                try:
                    _make_dir(name, fd)
                except OSError as e:
                    if e.errno not in SKIP_ERRNOS:
                        raise
                    failed.add(key)
                    return None
                made.add(key)
            child = os.open(name, _DIR_FLAGS, dir_fd=fd)
            os.close(fd)
            fd = child
        got, fd = fd, None
        return got
    except OSError:
        raise NotRun(WHY_EXPORT_WRITE)
    finally:
        if fd is not None:
            os.close(fd)


class _Stream(Exception):
    """cat-file --batch did not answer as asked: killed at the timeout, or a header or a body not as listed."""


class _Missing(Exception):
    """cat-file --batch answered that the clone lacks the object."""


def _blob(proc, oid, size, fd):
    """Copy the blob `oid` from the running cat-file --batch into `fd`: the header naming it, a blob of `size` bytes,
    then its bytes and a line feed. _Missing where the header says the clone lacks it; _Stream where the stream does
    not answer so; NotRun where `fd` cannot be written."""
    try:
        proc.stdin.write(oid + b"\n")
        proc.stdin.flush()
        header = proc.stdout.readline(256)
    except (OSError, ValueError):
        raise _Stream()
    if header == oid + b" missing\n":
        raise _Missing()
    if header != b"%s blob %d\n" % (oid, size):
        raise _Stream()
    left = size
    while left:
        try:
            chunk = proc.stdout.read(min(left, 1 << 20))
        except (OSError, ValueError):
            raise _Stream()
        if not chunk:
            raise _Stream()
        view = memoryview(chunk)
        try:
            while view:
                view = view[os.write(fd, view):]
        except OSError:
            raise NotRun(WHY_EXPORT_WRITE)
        left -= len(chunk)
    try:
        if proc.stdout.read(1) != b"\n":
            raise _Stream()
    except (OSError, ValueError):
        raise _Stream()


def _export_files(repo, keep, out_dir, out_base, skipped):
    """Make --out, `out_base` in the open directory `out_dir`, mode 0700, and write under it each of `keep` --
    (repository path, object id, size), in tree order -- by its written path, its contents from one cat-file --batch.
    ("done", the (written path, repository path, size) of each file written, in tree order); or ("timeout", None)
    where EXPORT_TIMEOUT passed first, or ("blob-absent", None) where cat-file says the clone lacks a blob, --out then
    left as it stands. A mkdir or a create failing EEXIST or ENAMETOOLONG skips the file, counted name in `skipped`;
    any other failure is NotRun."""
    try:
        _make_dir(out_base, out_dir)
        root = os.open(out_base, _DIR_FLAGS, dir_fd=out_dir)
    except OSError:
        raise NotRun(WHY_EXPORT_WRITE)
    _IO["writes"] += 1
    done, made, failed, dirs, dfd, proc, timer, expired = [], set(), set(), None, None, None, None, []
    finished = False
    deadline = time.monotonic() + EXPORT_TIMEOUT
    try:
        try:
            os.fchmod(root, 0o700)
        except OSError:
            raise NotRun(WHY_EXPORT_WRITE)
        if keep:
            _IO["git"] += 1
            try:
                proc = subprocess.Popen([*XGIT, repo, "cat-file", "--batch"], stdin=subprocess.PIPE,
                                        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=_git_env())
            except (OSError, subprocess.SubprocessError):
                raise NotRun(WHY_NO_GIT)

            def expire():
                expired.append(True)
                with contextlib.suppress(OSError):
                    proc.kill()
            timer = threading.Timer(max(deadline - time.monotonic(), 0), expire)
            timer.daemon = True
            timer.start()
        for name, oid, size in keep:
            if expired or time.monotonic() >= deadline:
                return "timeout", None
            segs = name.split(b"/")
            base = _written_segment(segs[-1])
            want = tuple(segs[:-1])
            if any(want[:i] in failed for i in range(1, len(want) + 1)):
                skipped["name"] += 1
                continue
            if want != dirs:
                if dfd is not None:
                    os.close(dfd)
                    dfd = None
                dirs = None
                dfd = _dir_at(root, want, made, failed)
                if dfd is None:
                    skipped["name"] += 1
                    continue
                dirs = want
            try:
                fd = _create_file(base, dfd)
            except OSError as e:
                if e.errno not in SKIP_ERRNOS:
                    raise NotRun(WHY_EXPORT_WRITE)
                skipped["name"] += 1
                continue
            try:
                _blob(proc, oid, size, fd)
            except _Missing:
                return "blob-absent", None
            except _Stream:
                if expired or time.monotonic() >= deadline:
                    return "timeout", None
                raise NotRun(WHY_BLOB)
            finally:
                os.close(fd)
            done.append((b"/".join([_written_segment(s) for s in segs]), name, size))
            _IO["writes"] += 1
        finished = True
        return "done", done
    finally:
        if timer is not None:
            timer.cancel()
        if proc is not None:
            with contextlib.suppress(OSError, ValueError):
                proc.stdin.close()
            if not finished:  # a timeout or a failure: git may be blocked writing a blob nobody will read
                with contextlib.suppress(OSError):
                    proc.kill()
            try:
                proc.wait(timeout=GIT_TIMEOUT)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            with contextlib.suppress(OSError, ValueError):
                proc.stdout.close()
        for fd in (dfd, root):
            if fd is not None:
                with contextlib.suppress(OSError):
                    os.close(fd)


def _path_states(paths, listed, written):
    """{<p>: exported | absent | skipped} for each --path: exported where it, or a path under it, is a repository
    path `written` holds; absent where the listing holds neither; skipped otherwise. A path is compared as git reads
    a pathspec -- ./, // and /./ collapsed, . the whole tree, and a trailing / or /. naming a directory alone."""
    states = {}
    for p in paths:
        raw = p.encode("utf-8")
        norm, dir_only = posixpath.normpath(raw), raw.endswith((b"/", b"/."))

        def under(name):
            return norm == b"." or (name == norm and not dir_only) or name.startswith(norm + b"/")
        states[p] = ("exported" if any(under(n) for n in written) else
                     "absent" if not any(under(n) for n in listed) else "skipped")
    return states


def _path_max(dfd):
    """The longest path, in bytes and counting its terminating NUL, the file system under the open directory `dfd`
    lets a reader open; 4096 where it names no limit."""
    try:
        got = os.fpathconf(dfd, "PC_PATH_MAX")
    except (OSError, ValueError):
        got = None
    return got if got is not None and got > 0 else 4096


def cmd_export(repo, commit, out, manifest, whole, paths):
    out_dir = man_dir = None
    try:
        out_dir, out_base = _open_parent(out, WHY_OUT)
        man_dir, man_base = _open_parent(manifest, WHY_MANIFEST)
        return _export_commit(repo, commit, os.fsencode(out), out_dir, out_base, man_dir, man_base, whole, paths)
    finally:
        for fd in (out_dir, man_dir):
            if fd is not None:
                with contextlib.suppress(OSError):
                    os.close(fd)


def _export_commit(repo, commit, out, out_dir, out_base, man_dir, man_base, whole, paths):
    if not os.path.lexists(os.path.join(repo, ".git")):  # before any git call: see the docstring
        raise NotRun(WHY_CLONE)
    r = _xgit(repo, "rev-parse", "--show-toplevel")
    if r is None:
        raise NotRun(WHY_NO_GIT)
    top = r[1].rstrip(b"\n")
    if r[0] != 0 or not top or os.path.realpath(os.fsdecode(top)) != os.path.realpath(repo):
        raise NotRun(WHY_CLONE)
    r = _xgit(repo, "cat-file", "-e", commit + "^{commit}")
    if r is None:
        raise NotRun(WHY_NO_GIT)
    if r[0] != 0:
        return 3, {"refused": "commit-absent", "files": None, "bytes": None}
    specs = [] if whole else ["--"] + [":(literal)" + p for p in paths]
    r = _xgit(repo, "ls-tree", "-r", "-z", "-l", "--full-tree", commit, *specs)
    if r is None or r[0] != 0:
        raise NotRun(WHY_TREE)
    path_max = _path_max(out_dir)
    listed, keep, absent = [], [], False
    skipped = {"link": 0, "submodule": 0, "other": 0, "name": 0, "large": 0}
    for record in r[1].split(b"\0"):
        if not record:
            continue
        head, tab, name = record.partition(b"\t")
        fields = head.split()
        if not tab or not name or len(fields) != 4:
            raise NotRun(WHY_TREE)
        mode, kind, oid, size = fields
        listed.append(name)
        if mode == b"120000":
            skipped["link"] += 1
        elif mode == b"160000":
            skipped["submodule"] += 1
        elif mode not in FILE_MODES or kind != b"blob":
            skipped["other"] += 1
        elif not _name_in_class(name):
            skipped["name"] += 1
        elif len(out) + 1 + len(b"/".join(_written_segment(s) for s in name.split(b"/"))) >= path_max:
            skipped["name"] += 1  # written, it could not be opened by its absolute path
        elif not OBJECT_ID_RE.fullmatch(oid.decode("ascii", "replace")):
            raise NotRun(WHY_TREE)
        elif size == b"BAD":  # git could not read the blob's size: a partial clone that lacks it
            absent = True
        elif not size.isdigit():
            raise NotRun(WHY_TREE)
        elif int(size) > EXPORT_FILE_CAP:
            skipped["large"] += 1
        else:
            keep.append((name, oid, int(size)))
    if absent:
        return 3, {"refused": "blob-absent", "files": None, "bytes": None}
    total = sum(size for _, _, size in keep)
    if len(keep) > EXPORT_FILES_CAP or total > EXPORT_BYTES_CAP:
        return 3, {"refused": "over-cap", "files": len(keep), "bytes": total}
    how, done = _export_files(repo, keep, out_dir, out_base, skipped)
    if how == "timeout":
        return 3, {"refused": "timeout", "files": len(keep), "bytes": total}
    if how == "blob-absent":
        return 3, {"refused": "blob-absent", "files": None, "bytes": None}
    try:  # last, so a manifest exists only beside a whole export
        fd = os.open(man_base, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _NOFOLLOW, 0o600, dir_fd=man_dir)
    except OSError:
        raise NotRun(WHY_EXPORT_WRITE)
    try:
        view = memoryview(b"".join(written + b"\0" + name + b"\0" for written, name, _ in done))
        while view:
            view = view[os.write(fd, view):]
    except OSError:
        raise NotRun(WHY_EXPORT_WRITE)
    finally:
        os.close(fd)
    _IO["writes"] += 1
    return 0, {"files": len(done), "bytes": sum(size for _, _, size in done), "skipped": skipped,
               "paths": _path_states(paths, listed, [name for _, name, _ in done])}


# ---- the walkthroughs: the shape ----

class _WItem(_Item):
    """An _Item of a walkthrough: also its last line -- its own, or its block's last line that is neither blank nor a
    comment -- the block under it, and, for a flow mapping read key by key, its pairs."""
    __slots__ = ("last", "child", "pairs")

    def __init__(self, line, key, value, inner=None):
        super().__init__(line, key, value, inner)
        self.last, self.child, self.pairs = line, None, None


class _WFrame:
    """An open block of a walkthrough: its indent, map or seq, its role (root, walkthrough, stamp, steps, step,
    result, captures, capture or None), the item it hangs under, its keys, its last item and its last line."""
    __slots__ = ("indent", "kind", "role", "owner", "keys", "item", "end", "step")

    def __init__(self, indent, kind, role, owner=None):
        self.indent, self.kind, self.role, self.owner = indent, kind, role, owner
        self.keys, self.item, self.end, self.step = {}, None, None, None


class _WStep:
    """A step: its number, its first and last line, its dash's and its keys' indent, its _WResult or None, and its
    keys, each to its _WItem, once it closes."""
    __slots__ = ("n", "first", "last", "dash", "col", "result", "keys")

    def __init__(self, n, first, dash, col):
        self.n, self.first, self.last, self.dash, self.col, self.result = n, first, first, dash, col, None
        self.keys = {}


class _WResult:
    """A step's result: its first and last line, its outcome's text, and its observed and note values or None."""
    __slots__ = ("line", "last", "outcome", "observed", "note")


class _Walk:
    """A walkthrough in shape: its lines' texts, its top-level items, its walkthrough: block's keys, its steps, and
    its captures, each its keys to their values, block or flow."""
    __slots__ = ("texts", "top", "wt", "steps", "captures")


def _empty_seq(value):
    """Whether a value on its key's line leaves a block sequence to the lines below it, or is an empty one: empty,
    or [] with spaces between, or none."""
    return value.kind == "empty" or (value.kind == "flow" and value.text[0] == "[" and not value.text[1:-1].strip(" "))


def _flow_pairs(text):
    """[(key, _Value)] of a flow mapping `_flow` admitted, one level deep: `{}`, or `{ key: value, ... }`, each key in
    the key grammar followed by `: ` and each value empty, a quoted scalar or a plain one that opens with no indicator;
    None where it holds anything else -- a nested collection, an entry that is no `key: value`, a trailing comma."""
    if not (text.startswith("{") and text.endswith("}")):
        return None
    end, pairs = len(text) - 1, []

    def skip(i):
        while i < end and text[i] == " ":
            i += 1
        return i
    i = skip(1)
    if i == end:
        return pairs
    while True:
        m = KEY_RE.match(text, i)
        if m is None:
            return None
        j = skip(m.end())
        c = text[j] if j < end else ""
        if c in ("", ","):
            value = _Value("empty", j, j, "")
        elif c in "'\"":
            k = _quoted(text, j)
            if k is None or k > end:
                return None
            value = _Value("squote" if c == "'" else "dquote", j, k, text[j:k])
            j = k
        elif c in "[]{}#%@`|>&*!," or (c in "-?:" and (j + 1 == end or text[j + 1] == " ")):
            return None
        else:
            k = j
            while k < end and text[k] not in ",[]{}" and not (
                    text[k] == ":" and (k + 1 == end or text[k + 1] in " ,[]{}")):
                k += 1
            if k < end and text[k] != ",":
                return None
            body = text[j:k].rstrip(" ")
            value = _Value("plain", j, j + len(body), body)
            j = k
        pairs.append((m.group(1), value))
        j = skip(j)
        if j == end:
            return pairs
        if text[j] != ",":
            return None
        i = skip(j + 1)
        if i == end:
            return None


# A double-quoted scalar's escapes, as YAML defines them: one character each, and \x, \u and \U with their hex digits.
YAML_ESCAPES = {"0": "\x00", "a": "\x07", "b": "\x08", "t": "\x09", "\x09": "\x09", "n": "\x0a", "v": "\x0b",
                "f": "\x0c", "r": "\x0d", "e": "\x1b", " ": " ", "\"": "\"", "/": "/", "\\": "\\", "N": "\x85",
                "_": "\xa0", "L": "\u2028", "P": "\u2029"}
YAML_HEX_ESCAPES = {"x": 2, "u": 4, "U": 8}
NULL_KEY = ("null",)  # the one key every key whose text is null, Null, NULL or ~, and an absent key, counts as
NULL_WORDS = ("null", "Null", "NULL", "~")


def _key_id(key):
    """What a mapping key is compared by, the walkthrough's one rule for a key twice: its text -- a quoted key's as
    its quotes and escapes give it -- so 1 and "1" are one key and yes and true two; except that a key whose text is
    null, Null, NULL or ~, or no key at all, is NULL_KEY. A key that is not text (a collection) is itself."""
    return NULL_KEY if key is None or (isinstance(key, str) and key in NULL_WORDS) else key


def _yaml_text(kind, token):
    """The text YAML reads a scalar token on one line as: a plain one's own, a single-quoted one's with '' read as ',
    a double-quoted one's with its escapes read; None where a double-quoted one holds an escape YAML does not
    define."""
    if kind == "plain":
        return token
    body = token[1:-1]
    if kind == "squote":
        return body.replace("''", "'")
    out, i = [], 0
    while i < len(body):
        c = body[i]
        if c != "\\":
            out.append(c)
            i += 1
            continue
        e = body[i + 1:i + 2]
        if e in YAML_ESCAPES:
            out.append(YAML_ESCAPES[e])
            i += 2
        elif e in YAML_HEX_ESCAPES:
            k = YAML_HEX_ESCAPES[e]
            digits = body[i + 2:i + 2 + k]
            if len(digits) != k or not all(ch in "0123456789abcdefABCDEF" for ch in digits) \
                    or int(digits, 16) > 0x10FFFF:
                return None
            out.append(chr(int(digits, 16)))
            i += 2 + k
        else:
            return None
    return "".join(out)


def _flow_twice(text):
    """Whether the flow collection `text`, as `_flow` admitted it on one line, holds a key twice in one of its
    mappings, at any depth -- a mapping entry's key being the scalar before its `:`, or the whole entry where it has
    none, and two keys being one by _key_id's rule, by their text and never by the value YAML would resolve it to; a
    key with an escape YAML does not define, or a collection, equals no other. A `:` at a token's start is the value
    indicator, as _flow reads it. Each frame is [bracket, keys seen, the entry's key so far, past its `:`]."""
    stack, i, n = [], 0, len(text)

    def seen(frame, key):
        key = _key_id(key)
        if key in frame[1]:
            return True
        frame[1].add(key)
        return False

    def entry_done(frame):  # an entry of a mapping with no `: ` is a key whose value is null
        twice = frame[0] == "{" and not frame[3] and frame[2] is not None and seen(frame, frame[2])
        frame[2], frame[3] = None, False
        return twice
    while i < n:
        c = text[i]
        if c == " ":
            i += 1
        elif c in "[{":
            stack.append([c, set(), None, False])
            i += 1
        elif c in "]}":
            if entry_done(stack.pop()):
                return True
            i += 1
            if not stack:
                return False
            if not stack[-1][3]:
                stack[-1][2] = object()  # a collection as a key
        elif c == ",":
            if entry_done(stack[-1]):
                return True
            i += 1
        elif c == ":":  # at a token's start, the value indicator, as _flow reads one
            frame = stack[-1]
            if frame[0] == "{" and not frame[3]:
                if seen(frame, frame[2]):
                    return True
                frame[3] = True
            i += 1
        elif c in "'\"":
            end = _quoted(text, i)
            if not stack[-1][3]:
                key = _yaml_text("squote" if c == "'" else "dquote", text[i:end])
                stack[-1][2] = object() if key is None else key
            i = end
        else:
            j = i
            while j < n and text[j] not in ",[]{}" and not (
                    text[j] == ":" and (j + 1 == n or text[j + 1] in " ,[]{}")):
                j += 1
            if not stack[-1][3]:
                stack[-1][2] = text[i:j].rstrip(" ")
            i = j
    return False


def _result_check(pairs, line):
    """WalkOut unless a result's pairs, {key: (line, value)}, hold a plain outcome of the three, an observed on
    differs alone and a note on blocked alone; `line` the result's own."""
    if "outcome" not in pairs:
        raise WalkOut(line, "outcome")
    at, value = pairs["outcome"]
    if value.kind != "plain" or value.text not in OUTCOMES:
        raise WalkOut(at, "outcome")
    for key, only in (("observed", "differs"), ("note", "blocked")):
        if key in pairs and value.text != only:
            raise WalkOut(pairs[key][0], "result")


def _scalar_value(value):
    """Whether a value is a scalar on its line: empty, plain or quoted."""
    return value.kind in ("empty", "plain", "squote", "dquote")


class _WalkReader:
    """The structure of one walkthrough, a line at a time, on the backlog's line functions: a stack of open blocks,
    each with its role, and the steps and captures as they close. `top_keys` are the top-level keys it takes: a
    walkthrough's, or a record's."""

    def __init__(self, top_keys=TOP_KEYS):
        self.root = _WFrame(0, "map", "root")
        self.stack, self.placed, self.prev_n = [self.root], 0, 0
        self.steps, self.captures, self.wt, self.top_keys = [], [], None, top_keys

    def line(self, n, line, i, seq):
        while self.stack[-1].indent > i:
            self._close(self.stack.pop())
        self._place(n, line, i, seq)
        self.placed = n

    def end(self, last_line):
        while len(self.stack) > 1:
            self._close(self.stack.pop())
        self._top_done()
        if self.wt is None:
            raise WalkOut(0, "walkthrough")

    def walk(self, texts):
        w = _Walk()
        w.texts, w.top, w.wt, w.steps, w.captures = texts, self.root.keys, self.wt, self.steps, self.captures
        return w

    def _top_done(self):
        """The top-level item before the next, or the last: a walkthrough: with no block under it is out."""
        item = self.root.item
        if item is not None and item.key == "walkthrough" and not item.had_child:
            raise WalkOut(item.line, "walkthrough")

    def _close(self, frame):
        frame.end = self.placed
        frame.owner.last = frame.end
        keys = frame.keys
        if frame.role == "walkthrough":
            if "id" not in keys or "unit" not in keys:
                raise WalkOut(frame.owner.line, "walkthrough")
            self.wt = keys
        elif frame.role == "result":
            _result_check({k: (it.line, it.value) for k, it in keys.items()}, frame.owner.line)
        elif frame.role == "capture":
            self.captures.append({k: it.value for k, it in keys.items()})
        elif frame.role == "step":
            step = frame.step
            step.last, step.keys = frame.end, keys
            if "action" not in keys:
                raise WalkOut(step.first, "action")
            item = keys.get("result")
            if item is not None:
                if item.pairs is not None:
                    pairs = item.pairs
                elif item.child is not None:
                    pairs = {k: (it.line, it.value) for k, it in item.child.keys.items()}
                else:  # `result:` with nothing under it
                    raise WalkOut(item.line, "result")
                r = _WResult()
                r.line, r.last, r.outcome = item.line, item.last, pairs["outcome"][1].text
                r.observed = pairs["observed"][1] if "observed" in pairs else None
                r.note = pairs["note"][1] if "note" in pairs else None
                step.result = r

    def _child_role(self, frame, item, seq, n):
        """The role of a block opening under `item`, a key of `frame`; WalkOut where the block may not open there."""
        role, key = frame.role, item.key
        if role == "root":
            if key == "walkthrough":
                if seq:
                    raise WalkOut(n, "walkthrough")
                return "walkthrough"
            if key == "steps":
                if not seq:
                    raise WalkOut(n, "step-opener")
                return "steps"
            if key == "captures":
                if not seq:
                    raise WalkOut(n, "capture")
                return "captures"
            return "stamp" if key == "stamp" else None
        if role == "step" and key == "result":
            if seq:
                raise WalkOut(n, "result")
            return "result"
        if role in ("result", "capture"):  # one level deep
            raise WalkOut(n, role)
        return "stamp" if role == "stamp" else None

    def _place(self, n, line, i, seq):
        top = self.stack[-1]
        if top.indent < i:  # a block under top's last item
            item = top.item
            if item is None or item.inner is not None:
                raise WalkOut(n, "indent")
            if not item.opens:
                raise WalkOut(n, "continuation")
            if item.had_child:
                raise WalkOut(n, "indent")
            item.had_child = True
            top = _WFrame(i, "seq" if seq else "map", self._child_role(top, item, seq, n), item)
            item.child = top
            self.stack.append(top)
        if top.kind == "map":
            if seq:
                raise WalkOut(n, "indent")
            got = _mapping(n, line, i)
            if got is None:
                raise WalkOut(n, "continuation")
            item = _WItem(n, got[0], got[1])
            self._key(top, item, n)
            self._flow_once(top, item.value, n, item.key)
            top.keys[item.key] = item
            top.item = item
            return
        if not seq:
            raise WalkOut(n, "indent")
        got = _seq(n, line, i)
        self._entry(top, got, n)
        self._flow_once(top, got[1] if got[0] == "value" else got[2], n, None)

    def _flow_once(self, frame, value, n, key):
        """WalkOut(duplicate-key) where a flow collection on the line holds a key twice in one of its mappings -- a
        target's, an expect's or any other -- the stamp's aside, which is read, never refused."""
        in_stamp = frame.role == "stamp" or (frame.role == "root" and key == "stamp")
        if value.kind == "flow" and not in_stamp and _flow_twice(value.text):
            raise WalkOut(n, "duplicate-key")

    def _key(self, frame, item, n):
        """WalkOut where a key may not stand in `frame`, or its value may not stand after it."""
        role, key, value = frame.role, item.key, item.value
        if role == "root":
            self._top_done()
            if key not in self.top_keys:
                raise WalkOut(n, "top-key")
        elif role == "step" and key not in STEP_KEYS:
            raise WalkOut(n, "step-key")
        elif role == "result" and key not in RESULT_KEYS:
            raise WalkOut(n, "result")
        elif role == "capture" and key not in CAPTURE_KEYS:
            raise WalkOut(n, "capture")
        # _key_id's rule, as flow mappings take it, in constant time: a block key is plain text, so the rule makes it
        # one with another only where the two are equal, or both null words.
        if role != "stamp" and (key in frame.keys or (_key_id(key) is NULL_KEY
                                                      and any(w in frame.keys for w in NULL_WORDS))):
            raise WalkOut(n, "duplicate-key")
        if role == "root":
            if key == "walkthrough" and value.kind != "empty":
                raise WalkOut(n, "walkthrough")
            if key == "steps" and not _empty_seq(value):
                raise WalkOut(n, "step-opener")
            if key == "captures" and not _empty_seq(value):
                raise WalkOut(n, "capture")
        elif role == "walkthrough":
            if key in ("id", "unit") and value.kind != "plain":
                raise WalkOut(n, "walkthrough")
        elif role == "step":
            if key == "action" and not (value.kind in ("plain", "squote", "dquote")
                                        and _scalar_text(value) in ACTIONS):
                raise WalkOut(n, "action")
            if key == "result":
                item.pairs = self._flow_result(value, n)
        elif role in ("result", "capture") and not _scalar_value(value):
            raise WalkOut(n, role)

    def _flow_result(self, value, n):
        """A result on its key's line: its pairs where it is a flow mapping in shape; None where it is empty, a block
        mapping to follow; WalkOut otherwise."""
        if value.kind == "empty":
            return None
        pairs = _flow_pairs(value.text) if value.kind == "flow" else None
        if pairs is None:
            raise WalkOut(n, "result")
        got = {}
        for key, v in pairs:
            if key not in RESULT_KEYS:
                raise WalkOut(n, "result")
            if key in got:
                raise WalkOut(n, "duplicate-key")
            got[key] = (n, v)
        _result_check(got, n)
        return got

    def _entry(self, frame, got, n):
        """A `- ` line in the sequence `frame`: a step, a capture, or an item of any other sequence."""
        role, num = frame.role, None
        if role == "steps":
            if got[0] != "map" or got[1] != "n" or got[2].kind != "plain" or not STEP_N_RE.fullmatch(got[2].text):
                raise WalkOut(n, "step-opener")
            num = int(got[2].text)
            if num <= self.prev_n:
                raise WalkOut(n, "step-number")
            self.prev_n = num
        elif role == "captures":
            if got[0] == "value":
                pairs = _flow_pairs(got[1].text) if got[1].kind == "flow" else None
                if pairs is None:
                    raise WalkOut(n, "capture")
                seen = {}
                for key, v in pairs:
                    if key not in CAPTURE_KEYS:
                        raise WalkOut(n, "capture")
                    if key in seen:
                        raise WalkOut(n, "duplicate-key")
                    seen[key] = v
                self.captures.append(seen)
            elif got[1] not in CAPTURE_KEYS or not _scalar_value(got[2]):
                raise WalkOut(n, "capture")
        if got[0] == "value":
            frame.item = _WItem(n, None, got[1])
            return
        key, value, col = got[1], got[2], got[3]
        frame.item = _WItem(n, None, None, inner=col)
        inner_role = {"steps": "step", "captures": "capture", "stamp": "stamp"}.get(role)
        inner = _WFrame(col, "map", inner_role, frame.item)
        first = _WItem(n, key, value)
        inner.keys[key], inner.item = first, first
        if inner_role == "step":
            inner.step = _WStep(num, n, frame.indent, col)
            self.steps.append(inner.step)
        self.stack.append(inner)


def read_walk(data):
    """The walkthrough, a _Walk, where `data` is in evidence-contract section 4's shape; Out at the first line out of
    it, its reason one of WALK_REASONS."""
    reader = _WalkReader()
    texts, last = _read_lines(data, WALK_CAP, reader)
    reader.end(last)
    return reader.walk(texts)


def read_record(data):
    """The record, a _Walk, where `data` is in a record's shape: a walkthrough's, less captures: and stamp:, each
    top-key there, so that holding text alone is a property of the shape; Out at the first line out of it."""
    reader = _WalkReader(RECORD_TOP_KEYS)
    texts, last = _read_lines(data, WALK_CAP, reader)
    reader.end(last)
    return reader.walk(texts)


def _no_text(value):
    """Whether a result's observed or note value reads as no text: absent, empty, null, ~, or a quoted scalar holding
    whitespace alone ('' and "" among them). A double-quoted one whose escapes YAML does not define counts as none."""
    if value is None or value.kind == "empty":
        return True
    if value.kind == "plain":
        return value.text in ("null", "Null", "NULL", "~")
    text = _yaml_text(value.kind, value.text)
    return text is None or not text.strip()


def _stamp_state(w):
    """{"state", "page", "blob", "reason"} of the walkthrough's stamp: none, ok in its one form, or out with a reason
    of STAMP_REASONS -- read, never refused."""
    item = w.top.get("stamp")
    if item is None:
        return {"state": "none", "page": None, "blob": None, "reason": None}

    def out(reason):
        assert reason in STAMP_REASONS, reason
        return {"state": "out", "page": None, "blob": None, "reason": reason}
    lines = [t[:-1] if t.endswith("\r") else t for t in w.texts[item.line - 1:item.last]]
    if lines[0] != "stamp:" or len(lines) < 2:
        return out("form")
    got = []
    for line in lines[1:]:
        m = KEY_RE.match(line, 2) if line.startswith("  ") and line[2:3] not in (" ", "#", "-", "") else None
        if m is None:
            return out("form")
        value = _value(0, line, m.end())
        if value.end != len(line) or value.kind not in ("plain", "dquote"):
            return out("form")
        got.append((m.group(1), value))
    if [k for k, _ in got] != ["page", "blob", "at"]:
        return out("keys")
    page, blob, at = (v for _, v in got)
    if page.kind != "plain" or not _stamp_page(page.text):
        return out("page")
    if blob.kind != "plain" or not OBJECT_ID_RE.fullmatch(blob.text):
        return out("blob")
    if at.kind != "dquote" or not STAMP_AT_RE.fullmatch(at.text[1:-1]):
        return out("at")
    return {"state": "ok", "page": page.text, "blob": blob.text, "reason": None}


def _image_class(s):
    """The class a capture's image is in, walk-new's test of one and walk-check's alike: "path" where it is in
    IMAGE_PATH -- ASCII, its extension lowercase, with no empty, . or .. segment, at most IMAGE_PATH_CAP bytes; "url"
    where it is a URL by shape -- one line opening URL_PREFIX, at most URL_CAP characters, holding no whitespace, no
    character X_RE names and no lone surrogate (_one_line's test); None where it is in neither, or is no string.
    backlog-run.md section 11's URL stays the one test of a URL a page may reference: this is not it."""
    if not isinstance(s, str):
        return None
    if (IMAGE_PATH_RE.fullmatch(s) and len(s) <= IMAGE_PATH_CAP
            and all(seg not in ("", ".", "..") for seg in s.split("/"))):
        return "path"
    if (s.startswith(URL_PREFIX) and _one_line(s, URL_CAP) and X_RE.search(s) is None
            and not any(ch.isspace() for ch in s)):
        return "url"
    return None


def _image_kind(value):
    """(kind, text) of a capture's image value on read: its text as YAML reads the scalar, and the kind _image_class
    gives it -- "none" where it is in neither class, empty, or a double-quoted scalar holding an escape YAML does not
    define."""
    text = _yaml_text(value.kind, value.text) if value.kind in ("plain", "squote", "dquote") else None
    return (_image_class(text) or "none"), text


def _walk_report(w):
    """walk-check's object for a walkthrough in shape: counts, step numbers and values in their classes only. Where a
    capture holds image, its slot's entry gains image_kind -- and image, printed, where that is path -- and the
    object images_outside_class, the captures whose image is none, one whose slot is outside its class among them;
    where none holds image, neither key is printed, so the object is what it was before the key."""
    outcomes = {o: [] for o in OUTCOMES + ("none",)}
    no_observed, no_note = [], []
    for s in w.steps:
        r = s.result
        outcomes["none" if r is None else r.outcome].append(s.n)
        if r is not None and r.outcome == "differs" and _no_text(r.observed):
            no_observed.append(s.n)
        if r is not None and r.outcome == "blocked" and _no_text(r.note):
            no_note.append(s.n)
    slots, outside, images, images_outside = [], 0, False, 0
    for c in w.captures:
        slot, after, image = c.get("slot"), c.get("after_step"), c.get("image")
        kind = path = None
        if image is not None:  # R12: the image keys, where a capture holds image
            images = True
            kind, path = _image_kind(image)
            images_outside += kind == "none"
        text = _scalar_text(slot) if slot is not None and slot.kind != "empty" else None
        if text is None or not _unit_id(text):
            outside += 1
            continue
        step = _scalar_text(after) if after is not None and after.kind != "empty" else None
        entry = {"slot": text, "after_step": int(step) if step and STEP_N_RE.fullmatch(step) else None}
        if kind == "path":  # in IMAGE_PATH, so printed; a URL never is
            entry["image"] = path
        if kind is not None:
            entry["image_kind"] = kind
        slots.append(entry)
    wid, unit = w.wt["id"].value.text, w.wt["unit"].value.text
    report = {"shape": "ok", "id": wid if _unit_id(wid) else None, "unit": unit if _unit_id(unit) else None,
              "steps": [s.n for s in w.steps], "outcomes": outcomes, "differs_no_observed": no_observed,
              "blocked_no_note": no_note, "stamp": _stamp_state(w), "slots": slots, "slots_outside_class": outside}
    if images:
        report["images_outside_class"] = images_outside
    return report


# ---- the walkthroughs: the escape ----

# Unicode's Bidi_Control characters.
BIDI_CONTROLS = frozenset("؜‎‏‪‫‬‭‮⁦⁧⁨⁩")
NO_LINE = frozenset("\n\r\x85  ")  # what no string a walk verb writes may hold


def _dq(text):
    """`text` as a YAML double-quoted scalar on one line: \\ and " escaped with \\, and every C0 control, DEL, C1
    control, bidirectional control, U+2028, U+2029, U+FFFE and U+FFFF written \\uXXXX -- none of them reaches the file
    raw, so the line stays in the line shape and reads as it shows."""
    out = []
    for ch in text:
        o = ord(ch)
        if ch in "\\\"":
            out.append("\\" + ch)
        elif o < 0x20 or 0x7F <= o <= 0x9F or ch in BIDI_CONTROLS or o in (0x2028, 0x2029, 0xFFFE, 0xFFFF):
            out.append("\\u%04X" % o)
        else:
            out.append(ch)
    return "\"" + "".join(out) + "\""


DQ_U_RE = re.compile(r"[0-9A-Fa-f]{4}", re.ASCII)


def _dq_text(token):
    """The text of a double-quoted scalar `token` as _dq writes one -- \\\\, \\" and \\uXXXX its only escapes; None
    where it holds anything else."""
    if len(token) < 2 or token[0] != "\"" or token[-1] != "\"":
        return None
    body, out, i = token[1:-1], [], 0
    while i < len(body):
        c = body[i]
        if c == "\"":
            return None
        if c != "\\":
            out.append(c)
            i += 1
        elif body[i + 1:i + 2] in ("\\", "\""):
            out.append(body[i + 1])
            i += 2
        elif body[i + 1:i + 2] == "u" and DQ_U_RE.fullmatch(body[i + 2:i + 6]):
            out.append(chr(int(body[i + 2:i + 6], 16)))
            i += 6
        else:
            return None
    return "".join(out)


def _one_line(value, cap, empty_ok=True):
    """Whether `value` is a string a walk verb writes: at most `cap` characters, holding no line break -- \\n, \\r,
    U+0085, U+2028 or U+2029 -- and no lone surrogate, and not empty unless `empty_ok`."""
    if not isinstance(value, str) or len(value) > cap or (not value and not empty_ok):
        return False
    if any(ch in NO_LINE for ch in value):
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


# ---- the record: the normalisation and the form ----

def _norm(s):
    """A label as the normalisation compares it: NFKC, case-folded, NFKC again, each run of whitespace one space and
    none at either end. The expression is the rule."""
    return " ".join(unicodedata.normalize("NFKC", unicodedata.normalize("NFKC", s).casefold()).split())


def _norm_key(action, target):
    """The bytes a step is compared and digested by -- the one implementation of the normalisation: the action as it
    stands, and the target normalised, a mapping's keys sorted and its `value` set aside, as one compact JSON list in
    UTF-8."""
    t = _norm(target) if isinstance(target, str) else {k: _norm(v) for k, v in target.items() if k != "value"}
    return json.dumps([action, t], ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _digest(action, target):
    """A not-done step's target in a record: sha256: and the lowercase hexadecimal SHA-256 of its _norm_key."""
    return "sha256:" + hashlib.sha256(_norm_key(action, target)).hexdigest()


class _FormOut(Exception):
    """A record's line out of walk-new's form: (line, reason), the reason one of FORM_REASONS."""

    def __init__(self, line, reason):
        assert reason in FORM_REASONS, reason
        Exception.__init__(self, line, reason)
        self.line, self.reason = line, reason


class _Form:
    """A record's lines in file order, taken one at a time by the form check."""

    def __init__(self, w):
        self.texts, self.k = w.texts, 0
        self.count = len(w.texts) - 1 if w.texts[-1] == "" else len(w.texts)  # a last \n opens no line
        self.crlf = w.texts[0].endswith("\r")  # the file's line ending, its first line's

    def _text(self, k):
        """Line k's (0-based) text, its line ending set aside, and whether it ends in the file's line ending -- a
        line with none never does."""
        raw = self.texts[k]
        ended = k < len(self.texts) - 1
        cr = ended and raw.endswith("\r")
        return (raw[:-1] if cr else raw), ended and cr == self.crlf

    def take(self, *keys):
        """The next line, (n, text, key, value), its line ending set aside: key and value its mapping's, or, for a
        `- ` line, "-" and its value, or "- " and its first key, and that key's value. _FormOut(0, line) at the file's
        end, and (line) where it is blank, a comment, or none of `keys` -- any `- ` line where `keys` holds "- *" --
        then (rewrite) where its line ending is not the file's."""
        if self.k == self.count:
            raise _FormOut(0, "line")
        n, (text, ended) = self.k + 1, self._text(self.k)
        self.k += 1
        rest = text.lstrip(" ")
        if not rest or rest[0] == "#":
            raise _FormOut(n, "line")
        col, key, value = len(text) - len(rest), None, None
        try:
            if rest == "-" or rest.startswith("- "):
                got = _seq(n, text, col)
                key, value = ("-", got[1]) if got[0] == "value" else ("- " + got[1], got[2])
            else:
                got = _mapping(n, text, col)
                if got is not None:
                    key, value = got
        except Out:  # the shape read this line already, so none raises; a line that would is no key here
            key = None
        if key not in keys and not ("- *" in keys and key is not None and key.startswith("-")):
            raise _FormOut(n, "line")
        if not ended:
            raise _FormOut(n, "rewrite")
        return n, text, key, value

    def item(self):
        """Whether a next line stands and opens a `- ` item."""
        if self.k == self.count:
            return False
        rest = self._text(self.k)[0].lstrip(" ")
        return rest == "-" or rest.startswith("- ")

    def end(self):
        """_FormOut(line) where a line is left after the last step."""
        if self.k < self.count:
            raise _FormOut(self.k + 1, "line")


def _form_line(n, text, written):
    """_FormOut(rewrite) unless the line is what the walk verbs would write for its values."""
    if text != written:
        raise _FormOut(n, "rewrite")


def _form_text(n, value, cap, empty_ok=True):
    """The text of a one-line string value, held to the class its writing verb holds it to; _FormOut(class) where it
    is no string -- empty, a collection, or a plain token YAML reads as no string (null, ~, a boolean, a number, a
    date: NON_STRING_RE's) -- or outside that class, and (rewrite) where it is a double-quoted scalar holding an
    escape YAML does not define."""
    if value is None or value.kind not in ("plain", "squote", "dquote") or (
            value.kind == "plain" and (value.text in NULL_WORDS or NON_STRING_RE.fullmatch(value.text))):
        raise _FormOut(n, "class")
    text = _yaml_text(value.kind, value.text)
    if text is None:
        raise _FormOut(n, "rewrite")
    if not _one_line(text, cap, empty_ok) or not (empty_ok or text.strip()):
        raise _FormOut(n, "class")
    return text


def _flow_loose(text):
    """[(key, _Value)] of a one-level flow mapping `_flow` admitted that _flow_pairs does not read -- a key quoted, a
    `:` with no space after a quoted key, a trailing comma -- each key as its quotes give it; None where an entry has
    no `:`, a key holds an escape YAML does not define, or a value is itself a collection."""
    if not (text.startswith("{") and text.endswith("}")):
        return None
    end, pairs = len(text) - 1, []

    def skip(i):
        while i < end and text[i] == " ":
            i += 1
        return i
    i = skip(1)
    while i < end:
        if text[i] in "'\"":
            j = _quoted(text, i)
            if j is None or j > end:
                return None
            key = _yaml_text("squote" if text[i] == "'" else "dquote", text[i:j])
        else:
            j = i
            while j < end and text[j] not in ",[]{}" and not (text[j] == ":" and text[j + 1:j + 2] in (" ", ",", "}")):
                j += 1
            key = text[i:j].rstrip(" ")
        j = skip(j)
        if key is None or j >= end or text[j] != ":":
            return None
        j = skip(j + 1)
        c = text[j] if j < end else ""
        if c in ("", ","):
            value = _Value("empty", j, j, "")
        elif c in "'\"":
            k = _quoted(text, j)
            if k is None or k > end:
                return None
            value, j = _Value("squote" if c == "'" else "dquote", j, k, text[j:k]), k
        elif c in "[]{}":
            return None
        else:
            k = j
            while k < end and text[k] not in ",[]{}":
                k += 1
            if k < end and text[k] != ",":
                return None
            body = text[j:k].rstrip(" ")
            value, j = _Value("plain", j, j + len(body), body), k
        pairs.append((key, value))
        j = skip(j)
        if j == end:
            return pairs
        if text[j] != ",":
            return None
        i = skip(j + 1)
    return pairs  # {} or a trailing comma


def _form_map(n, value, item):
    """A target's or an expect's mapping, {key: text}, in the file's order, held to walk-new's class: _FormOut(rewrite)
    where it is a block under its key, and (class) where it is null, no mapping walk-new writes, a key outside its
    class, or a value no string in its class."""
    if value.kind == "empty":
        raise _FormOut(n, "rewrite" if item.child is not None else "class")
    # A mapping walk-new would write otherwise -- a key quoted, no space after a `:`, a trailing comma -- is read by
    # _flow_loose, so that it is held to the class first and then, rewritten, does not give the line's bytes.
    pairs = _flow_pairs(value.text) if value.kind == "flow" else None
    if pairs is None and value.kind == "flow":
        pairs = _flow_loose(value.text)
    if pairs is None:
        raise _FormOut(n, "class")
    got = {}
    for key, v in pairs:
        if not JSON_KEY_RE.fullmatch(key) or key in STATUS_RESERVED:
            raise _FormOut(n, "class")
        got[key] = _form_text(n, v, STEP_TEXT_CAP)
    return got


def _record_form(w, values=None):
    """None where the record `w`, in a record's shape, is in walk-new's form, line for line; otherwise (line, reason),
    its first line out of the form -- line 0 where the file ends before a line the form needs -- and the reason, one
    of FORM_REASONS. Each line is parsed into its values, each value held to its writing verb's class, and the line
    written again as walk-new, walk-append or walk-record would write those values, which must give its bytes. A dict
    `values` is given what those lines hold, decoded, for walk-new to write again, and is read only where the form is
    written: role, environment and preconditions, and steps, each recorded step's n to (its outcome, its action,
    target and expect -- for a blocked step, its target the digest and its expect None, since it holds none)."""
    f, got = _Form(w), {} if values is None else values
    try:
        n, text, _, _ = f.take("walkthrough")
        _form_line(n, text, "walkthrough:")
        for name in ("id", "unit"):  # each written plain, so each in --walkthrough's class
            n, text, _, value = f.take(name)
            if value.kind != "plain" or not _walkthrough(value.text):
                raise _FormOut(n, "class")
            _form_line(n, text, "  %s: %s" % (name, value.text))
        for name in ("role", "environment"):
            n, text, _, value = f.take(name)
            got[name] = _form_text(n, value, STEP_TEXT_CAP)
            _form_line(n, text, "  %s: %s" % (name, _dq(got[name])))
        n, text, _, value = f.take("preconditions")
        got["preconditions"] = []
        if value.kind == "flow" and value.text[0] == "[":  # walk-new writes [] alone in flow
            _form_line(n, text, "preconditions: []")
        elif value.kind != "empty":
            raise _FormOut(n, "class")
        else:
            _form_line(n, text, "preconditions:")
            at = n
            while f.item():
                n, text, key, value = f.take("- *")
                if key != "-":  # a mapping, which no --from's preconditions hold
                    raise _FormOut(n, "class")
                got["preconditions"].append(_form_text(n, value, STEP_TEXT_CAP))
                _form_line(n, text, "  - " + _dq(got["preconditions"][-1]))
            if n == at:  # no item: null, which no --from holds
                raise _FormOut(at, "class")
        n, text, _, _ = f.take("steps")
        _form_line(n, text, "steps:")
        got["steps"] = {}
        for k, s in enumerate(w.steps, 1):
            _form_step(f, k, s, got["steps"])
        f.end()
    except _FormOut as e:
        return e.line, e.reason
    return None


def _form_step(f, k, s, steps):
    """The k-th step `s` in walk-new's form, its result as walk-record writes one, a blocked step in the digest form
    and no other step in it; _FormOut at its first line not so. `steps` is given s.n's (outcome, step) once the step
    is in its form: its action, target and expect, decoded -- a blocked step's target its digest, its expect None."""
    n, text, _, _ = f.take("- n")
    if n != s.first:
        raise _FormOut(n, "line")
    _form_line(n, text, "  - n: %d" % s.n)
    if s.n != k or k > STEPS_CAP:  # 1 to k, k at most 200, as no walk verb writes more
        raise _FormOut(n, "number")
    if s.result is None:
        raise _FormOut(n, "result")
    blocked = s.result.outcome == "blocked"
    n, text, _, value = f.take("action")
    action = _scalar_text(value)
    _form_line(n, text, "    action: " + action)
    n, text, _, value = f.take("target")
    if value.kind == "empty" or (value.kind == "flow" and value.text[0] == "{"):
        target = _form_map(n, value, s.keys["target"])
    else:
        target = _form_text(n, value, STEP_TEXT_CAP)
    digest = isinstance(target, str) and DIGEST_RE.fullmatch(target) is not None
    if blocked and not digest:
        raise _FormOut(n, "digest")
    if digest and not blocked:  # the digest form's target is the blocked step's alone (m14)
        raise _FormOut(n, "class" if "expect" in s.keys else "digest")
    _form_line(n, text, "    target: " + (_dq(target) if isinstance(target, str) else _flow_map(target)))
    n, text, key, value = f.take("expect", "result")
    if blocked == (key == "expect"):  # an expect on a blocked step, or none on another
        raise _FormOut(n, "digest")
    expect = None
    if key == "expect":
        expect = _form_map(n, value, s.keys["expect"])
        if "kind" not in expect:
            raise _FormOut(n, "class")
        _form_line(n, text, "    expect: " + _flow_map(expect))
        n, text, key, value = f.take("result")
    if value.kind != "flow":  # a result in block form
        raise _FormOut(n, "result")
    answer = {"outcome": s.result.outcome}
    for name, outcome in (("observed", "differs"), ("note", "blocked")):
        if s.result.outcome == outcome:  # walk-record's answer class: required there, a text, not whitespace alone
            answer[name] = _form_text(n, getattr(s.result, name), ANSWER_TEXT_CAP, False)
    _form_line(n, text, _result_line(4, answer, ""))
    steps[s.n] = (s.result.outcome, {"action": action, "target": target, "expect": expect})


# ---- the walkthroughs on disk ----

class _Place:
    """Where a walk verb reads and writes, under .dev-workflows: a walkthrough under walkthroughs, or, under --record,
    a record under records -- its directory, its fixed exit-2 texts, and its shape's reader."""
    __slots__ = ("dir", "why_dir", "why_file", "why_read", "why_write", "why_raced", "read")

    def __init__(self, *fields):
        for name, value in zip(self.__slots__, fields):
            setattr(self, name, value)


WALK_PLACE = _Place(WALK_DIR, WHY_WALK_DIR, WHY_WALK_FILE, WHY_WALK_READ, WHY_WALK_WRITE, WHY_WALK_RACED, read_walk)
RECORD_PLACE = _Place(RECORD_DIR, WHY_RECORD_DIR, WHY_RECORD_FILE, WHY_RECORD_READ, WHY_RECORD_WRITE,
                      WHY_RECORD_RACED, read_record)


def _walk_dir(dfd, create=False, place=WALK_PLACE):
    """A descriptor of the place's directory -- walkthroughs, or records -- in the open .dev-workflows `dfd`: a real
    directory by lstat, opened without following a link; with `create`, made first where absent, mode 0777 less the
    umask. NotRun otherwise."""
    try:
        st = os.stat(place.dir, dir_fd=dfd, follow_symlinks=False)
    except FileNotFoundError:
        if not create:
            raise NotRun(place.why_dir)
        try:
            os.mkdir(place.dir, 0o777, dir_fd=dfd)
        except FileExistsError:  # made meanwhile: tested below as any other
            pass
        except OSError:
            raise NotRun(place.why_write)
        try:
            st = os.stat(place.dir, dir_fd=dfd, follow_symlinks=False)
        except OSError:
            raise NotRun(place.why_dir)
    except OSError:
        raise NotRun(place.why_dir)
    if not stat.S_ISDIR(st.st_mode):
        raise NotRun(place.why_dir)
    try:
        wfd = os.open(place.dir, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0),
                      dir_fd=dfd)
    except OSError:
        raise NotRun(place.why_dir)
    fst = os.fstat(wfd)
    if not stat.S_ISDIR(fst.st_mode) or (fst.st_dev, fst.st_ino) != (st.st_dev, st.st_ino):
        os.close(wfd)
        raise NotRun(place.why_dir)
    return wfd


def _walk_probe(dfd, place=WALK_PLACE):
    """NotRun(the place's why_dir) where its directory in the open .dev-workflows `dfd` is there and no real
    directory."""
    try:
        st = os.stat(place.dir, dir_fd=dfd, follow_symlinks=False)
    except FileNotFoundError:
        return
    except OSError:
        raise NotRun(place.why_dir)
    if not stat.S_ISDIR(st.st_mode):
        raise NotRun(place.why_dir)


def _nothing_at(top, wid, place):
    """Whether nothing stands at the place's file <id>.yml, by lstat: its directory absent, or, that a real directory,
    no entry of that name in it. Anything else that stands there -- a link, one to nothing among them, a FIFO, a
    directory, or the directory itself a link or a file -- is the reader's to refuse, with its own line."""
    dfd = _open_dir(top)
    try:
        try:
            st = os.stat(place.dir, dir_fd=dfd, follow_symlinks=False)
        except FileNotFoundError:
            return True
        except OSError:
            return False
        if not stat.S_ISDIR(st.st_mode):
            return False
        wfd = _walk_dir(dfd, False, place)
        try:
            os.stat(wid + ".yml", dir_fd=wfd, follow_symlinks=False)
        except FileNotFoundError:
            return True
        except OSError:
            return False
        finally:
            os.close(wfd)
        return False
    finally:
        os.close(dfd)


def _walk_read_at(wfd, wid, place=WALK_PLACE):
    return _read_file_at(wfd, wid + ".yml", WALK_CAP, place.why_file, place.why_read)


def _walk_read(top, wid, place=WALK_PLACE):
    """(bytes, mode) of <top>'s walkthrough <id>, or its record, as _read_file_at reads a file, to WALK_CAP."""
    dfd = _open_dir(top)
    try:
        wfd = _walk_dir(dfd, False, place)
        try:
            got = _walk_read_at(wfd, wid, place)
        finally:
            os.close(wfd)
    finally:
        os.close(dfd)
    _IO["reads"] += 1
    return got


def _write_walk(top, wid, data, mode, expect, place=WALK_PLACE):
    """Replace the walkthrough, or the record, with `data` by _replace_at, its last look _walk_read_at's. _Changed
    where the file no longer holds `expect`; OSError or NotRun where it cannot write."""
    dfd = _open_dir(top)
    try:
        wfd = _walk_dir(dfd, False, place)
        try:
            _replace_at(wfd, wid + ".yml", data, mode, expect, lambda: _walk_read_at(wfd, wid, place)[0])
        finally:
            with contextlib.suppress(OSError):
                os.close(wfd)
    finally:
        with contextlib.suppress(OSError):
            os.close(dfd)


def _create_walk(top, wid, data, place=WALK_PLACE):
    """Create the walkthrough, or the record, holding `data`, exclusively: a new file beside it, mode 0666 less the
    umask, written and synced, linked to its name -- which fails where any entry has that name -- then removed. Makes
    the place's directory where it is absent. False where the name is taken; NotRun where it cannot write."""
    dfd = _open_dir(top)
    tmpname = wfd = None
    try:
        wfd = _walk_dir(dfd, True, place)
        tmpname = ".%s.yml.%d.%s.tmp" % (wid, os.getpid(), os.urandom(4).hex())
        fd = os.open(tmpname, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o666, dir_fd=wfd)
        try:
            view = memoryview(data)
            while view:
                view = view[os.write(fd, view):]
            os.fsync(fd)
        finally:
            os.close(fd)
        try:
            os.link(tmpname, wid + ".yml", src_dir_fd=wfd, dst_dir_fd=wfd, follow_symlinks=False)
        except FileExistsError:
            return False
        _IO["writes"] += 1
        with contextlib.suppress(OSError):
            os.fsync(wfd)
        return True
    except OSError:
        raise NotRun(place.why_write)
    finally:
        if tmpname is not None:
            with contextlib.suppress(OSError):
                os.unlink(tmpname, dir_fd=wfd)
        for fd in (wfd, dfd):
            if fd is not None:
                with contextlib.suppress(OSError):
                    os.close(fd)


def _no_dup(pairs):
    keys = [k for k, _ in pairs]
    if len(set(keys)) != len(keys):
        raise ValueError("a key twice")
    return dict(pairs)


def _no_constant(name):
    raise ValueError("not JSON")


def _read_json(path, cap, why):
    """The JSON value in the file `path` names -- a regular file by lstat, opened without following a link and never
    waited on, at most `cap` bytes, UTF-8, strictly, no key twice in an object and no NaN or Infinity; NotRun(why)
    for any of it."""
    try:
        st = os.lstat(path)
        if not stat.S_ISREG(st.st_mode):
            raise NotRun(why)
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    except OSError:
        raise NotRun(why)
    try:
        fst = os.fstat(fd)
        if not stat.S_ISREG(fst.st_mode) or (fst.st_dev, fst.st_ino) != (st.st_dev, st.st_ino):
            raise NotRun(why)
        chunks, left = [], cap + 1
        while left > 0:
            b = os.read(fd, min(left, 1 << 16))
            if not b:
                break
            chunks.append(b)
            left -= len(b)
    except OSError:
        raise NotRun(why)
    finally:
        os.close(fd)
    _IO["reads"] += 1
    data = b"".join(chunks)
    if len(data) > cap:
        raise NotRun(why)
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=_no_dup, parse_constant=_no_constant)
    except Exception:  # a decode, a parse, a key twice, a constant, a nesting too deep: all one answer
        raise NotRun(why)


def _answer(path):
    """walk-record's answer: {"outcome", "observed"?, "note"?}, held to its class; NotRun(WHY_ANSWER) otherwise."""
    a = _read_json(path, ANSWER_CAP, WHY_ANSWER)
    if not isinstance(a, dict) or a.get("outcome") not in OUTCOMES:
        raise NotRun(WHY_ANSWER)
    want = {"confirmed": set(), "differs": {"observed"}, "blocked": {"note"}}[a["outcome"]]
    if set(a) != {"outcome"} | want or not all(_one_line(a[k], ANSWER_TEXT_CAP, False) and a[k].strip()
                                               for k in want):  # whitespace alone is no observed text, and no note
        raise NotRun(WHY_ANSWER)
    return a


def _flow_object(value):
    """Whether `value` is an object walk-new writes as a flow mapping: each key in JSON_KEY_RE, less the words YAML
    reads as no string, and each value a string walk-new writes."""
    return isinstance(value, dict) and all(
        JSON_KEY_RE.fullmatch(k) and k not in STATUS_RESERVED and _one_line(v, STEP_TEXT_CAP)
        for k, v in value.items())


def _step_class(s):
    """Whether `s` is a step walk-new writes: action one of the five, target a string or an object, expect an object
    holding kind, and no other key."""
    return (isinstance(s, dict) and set(s) == {"action", "target", "expect"} and s["action"] in ACTIONS
            and (_one_line(s["target"], STEP_TEXT_CAP) or _flow_object(s["target"]))
            and _flow_object(s["expect"]) and "kind" in s["expect"])


def _record_step(s):
    """Whether `s` is a step a recorded step stands for: {"record_step": <n>}, that key alone, n a JSON integer --
    never a boolean -- in the step-number class. Which step it names, and whether that one may be written, is the
    record's to say (_from_record)."""
    return (isinstance(s, dict) and set(s) == {"record_step"} and type(s["record_step"]) is int
            and STEP_N_RE.fullmatch(str(s["record_step"])) is not None)


def _steps_class(steps, record_step=False):
    """Whether `steps` is a list of 1 to STEPS_CAP steps, each a full step walk-new writes or, where `record_step`,
    a {"record_step": <n>}: walk-new's --from's, walk-append's and align's."""
    return isinstance(steps, list) and 1 <= len(steps) <= STEPS_CAP and all(
        _step_class(s) or (record_step and _record_step(s)) for s in steps)


def _head_class(head):
    """Whether walk-new's role, environment and preconditions are in its class: two strings it writes and a list of
    them."""
    return (_one_line(head["role"], STEP_TEXT_CAP) and _one_line(head["environment"], STEP_TEXT_CAP)
            and isinstance(head["preconditions"], list)
            and all(_one_line(p, STEP_TEXT_CAP) for p in head["preconditions"]))


def _captures_class(captures, count):
    """Whether --from's captures are in walk-new's class: a list, each entry an object holding CAPTURE_KEYS alone --
    slot in the unit-id class, each slot once; after_step a JSON integer, never a boolean, from 1 to `count`, the
    steps the file will hold; shows a string walk-new writes that is not blank; image in one of _image_class's
    classes."""
    if not isinstance(captures, list):
        return False
    slots = set()
    for c in captures:
        if not (isinstance(c, dict) and set(c) == set(CAPTURE_KEYS)
                and isinstance(c["slot"], str) and _unit_id(c["slot"]) and c["slot"] not in slots
                and type(c["after_step"]) is int and 1 <= c["after_step"] <= count
                and _one_line(c["shows"], STEP_TEXT_CAP, False) and c["shows"].strip()
                and _image_class(c["image"]) is not None):
            return False
        slots.add(c["slot"])
    return True


def _steps_spec(path, new, capture=False):
    """walk-new's --from object, `new`, or walk-append's, held to its class; NotRun(WHY_STEPS_FILE) otherwise. With
    `capture` -- walk-new's without --record, and no other verb's -- it also takes captures, [] the same as none; a
    step {"record_step": <n>}; and "from_record": true in place of role, environment and preconditions. Every test
    here is of --from alone: the record those name is read after it, by _from_record."""
    spec = _read_json(path, STEPS_FILE_CAP, WHY_STEPS_FILE)
    from_record = capture and isinstance(spec, dict) and "from_record" in spec
    keys = ({"unit", "from_record", "steps"} if from_record
            else {"unit", "role", "environment", "preconditions", "steps"} if new else {"steps"})
    if capture and isinstance(spec, dict) and "captures" in spec:
        keys = keys | {"captures"}
    if not isinstance(spec, dict) or set(spec) != keys or (from_record and spec["from_record"] is not True):
        raise NotRun(WHY_STEPS_FILE)
    steps = spec["steps"]
    ok = _steps_class(steps, capture)
    if ok and new:
        ok = (isinstance(spec["unit"], str) and _walkthrough(spec["unit"])  # written plain, as --id is
              and (from_record or _head_class(spec)))
    if ok and "captures" in keys:
        ok = _captures_class(spec["captures"], len(steps))
    if not ok:
        raise NotRun(WHY_STEPS_FILE)
    return spec


def _record_answer(spec, path):
    """Under --record, the one step --from holds and the answer --answer gives it: --from holding more than one step,
    or a step whose string target is in the digest class, which is the digest form's alone (m14), is outside its class,
    NotRun(WHY_STEPS_FILE); then the answer, held as walk-record holds one."""
    steps = spec["steps"]
    if len(steps) != 1 or (isinstance(steps[0]["target"], str) and DIGEST_RE.fullmatch(steps[0]["target"])):
        raise NotRun(WHY_STEPS_FILE)
    return _answer(path)


def _roles_spec(path):
    """walk-check --record's --roles: a JSON list of 1 to 64 strings, each one a walk verb writes, at most 500
    characters on one line; NotRun(WHY_ROLES) otherwise."""
    roles = _read_json(path, STEPS_FILE_CAP, WHY_ROLES)
    if not (isinstance(roles, list) and 1 <= len(roles) <= ROLES_CAP
            and all(_one_line(r, STEP_TEXT_CAP) for r in roles)):
        raise NotRun(WHY_ROLES)
    return roles


def _line_number(v):
    """A line or step number in a JSON file: an integer -- never a boolean -- from 1 to 999,999,999."""
    return type(v) is int and 1 <= v <= 999999999


def _cover_entry(e):
    """Whether `e` is a coverage entry: {"line", "steps"}, the steps 1-based indices, at least one; or {"line",
    "uncoverable"}, the why a text on one line, at most 2,000 characters, more than whitespace."""
    if not isinstance(e, dict) or "line" not in e or not _line_number(e["line"]):
        return False
    if set(e) == {"line", "steps"}:
        return isinstance(e["steps"], list) and len(e["steps"]) >= 1 and all(_line_number(k) for k in e["steps"])
    return (set(e) == {"line", "uncoverable"} and _one_line(e["uncoverable"], ANSWER_TEXT_CAP, False)
            and bool(e["uncoverable"].strip()))


def _covers_spec(path):
    """walk-check --record's --covers: {"steps": [<a step walk-new writes>...], at most 200, "coverage": [<entry>...]},
    the held composer return's steps and coverage; NotRun(WHY_COVERS) otherwise."""
    spec = _read_json(path, STEPS_FILE_CAP, WHY_COVERS)
    if not (isinstance(spec, dict) and set(spec) == {"steps", "coverage"} and isinstance(spec["steps"], list)
            and len(spec["steps"]) <= STEPS_CAP and all(_step_class(s) for s in spec["steps"])
            and isinstance(spec["coverage"], list) and all(_cover_entry(e) for e in spec["coverage"])):
        raise NotRun(WHY_COVERS)
    return spec


# ---- the walk verbs ----

def _flow_map(obj):
    """A one-line flow mapping of double-quoted values."""
    return "{ " + ", ".join("%s: %s" % (k, _dq(v)) for k, v in obj.items()) + " }" if obj else "{}"


def _result_line(col, answer, eol):
    """A step's result as walk-record writes one, at `col`: `result: { outcome: <o> }`, with `, observed: "<e>"` or
    `, note: "<e>"` before its }."""
    extra = "".join(", %s: %s" % (k, _dq(answer[k])) for k in ("observed", "note") if k in answer)
    return " " * col + "result: { outcome: " + answer["outcome"] + extra + " }" + eol


def _step_lines(n, step, dash, col, eol, answer=None):
    """A step's lines, its dash at `dash` and its keys at `col`: `- n: <n>`, then action plain, target double-quoted
    or a flow mapping, and expect a flow mapping. With an `answer` -- a record's step -- its result follows, and a
    blocked step is the digest form: action, its _digest as its target, no expect."""
    pad, target = " " * col, step["target"]
    opener = " " * dash + "-" + " " * (col - dash - 1) + "n: %d" % n + eol
    action = pad + "action: " + step["action"] + eol
    if answer is None:
        return [opener, action,
                pad + "target: " + (_dq(target) if isinstance(target, str) else _flow_map(target)) + eol,
                pad + "expect: " + _flow_map(step["expect"]) + eol]
    if answer["outcome"] == "blocked":
        lines = [opener, action, pad + "target: " + _dq(_digest(step["action"], target)) + eol]
    else:
        lines = _step_lines(n, step, dash, col, eol)
    return lines + [_result_line(col, answer, eol)]


def _answered(w, n, step, answer):
    """Whether the record `w`'s step n holds `step` and `answer` as --record writes them, read back from its lines:
    the outcome, its observed text or note decoded to the answer's, and a blocked step's target its digest, with no
    expect, where every other step holds one."""
    s = next((x for x in w.steps if x.n == n), None)
    if s is None or s.result is None or s.result.outcome != answer["outcome"]:
        return False
    for key in ("observed", "note"):
        value = getattr(s.result, key)
        if (value is None) != (key not in answer):
            return False
        if value is not None and (value.kind != "dquote" or _dq_text(value.text) != answer[key]):
            return False
    if answer["outcome"] != "blocked":
        return "expect" in s.keys
    target = s.keys.get("target")
    return ("expect" not in s.keys and target is not None and target.value.kind == "dquote"
            and _dq_text(target.value.text) == _digest(step["action"], step["target"]))


def _lines_of(texts):
    """The file as lines, each holding its line ending -- \\n, or \\r\\n -- but the last, which may hold none."""
    return [t + "\n" for t in texts[:-1]] + ([texts[-1]] if texts[-1] else [])


def _eol(lines):
    """The file's line ending: its first line's that has one, \\n where none has."""
    for line in lines:
        if line.endswith("\n"):
            return "\r\n" if line.endswith("\r\n") else "\n"
    return "\n"


def _splice(lines, edits, eol):
    """(the new lines, the old lines' indexes it removed, the new lines' indexes it wrote) for `edits`, each (start,
    stop, new lines) replacing the old lines [start, stop), sorted and apart. A kept last line with no line ending
    that a line is written after gains `eol`, and counts as removed and written."""
    gone = set(k for start, stop, _ in edits for k in range(start, stop))
    if lines and not lines[-1].endswith("\n") and len(lines) - 1 not in gone and any(
            start == len(lines) and new for start, _, new in edits):
        edits = sorted(edits + [(len(lines) - 1, len(lines), [lines[-1] + eol])])
        gone.add(len(lines) - 1)
    out, added, at = [], set(), 0
    for start, stop, new in sorted(edits, key=lambda e: (e[0], e[1])):
        assert at <= start <= stop
        out.extend(lines[at:start])
        added.update(range(len(out), len(out) + len(new)))
        out.extend(new)
        at = stop
    out.extend(lines[at:])
    return out, gone, added


def _kept(old, new, gone, added):
    """Whether every old line the edit does not remove stands in the new lines, byte for byte and in order, and no
    new line stands but those it wrote: checked on the lines themselves, apart from how the edit built them."""
    return [old[k] for k in range(len(old)) if k not in gone] == [new[k] for k in range(len(new)) if k not in added]


def _walk_load(top, wid, place=WALK_PLACE):
    """(bytes, mode, _Walk) of the walkthrough, or the record; (bytes, mode, Out) where it is out of its shape."""
    data, mode = _walk_read(top, wid, place)
    try:
        return data, mode, place.read(data)
    except Out as o:
        return data, mode, o


def _walk_write(top, wid, data, mode, lines, edits, check, place=WALK_PLACE):
    """Write the walkthrough's edit, or the record's: the new lines, checked before anything is written -- every line
    the edit does not write kept, and `check(new _Walk)` true -- then written by _write_walk, and read back. (new
    data, new _Walk), or the refusal (exit 3) as (code, object)."""
    new, gone, added = _splice(lines, edits, _eol(lines))
    new_data = "".join(new).encode("utf-8")
    if len(new_data) > WALK_CAP:
        return _refuse("too-large")
    try:
        after = place.read(new_data)
    except Out:
        raise NotRun(WHY_INTERNAL)
    if not _kept(lines, new, gone, added) or not check(after):
        raise NotRun(WHY_INTERNAL)
    if new_data == data:  # the walkthrough already holds it: nothing is written
        return new_data, after
    try:
        _write_walk(top, wid, new_data, mode, data, place)
    except _Changed:
        return _refuse("changed-while-reading")
    except OSError:
        raise NotRun(place.why_write)
    try:
        landed = _walk_read(top, wid, place)[0]
        back = place.read(landed)
    except Exception:
        raise NotRun(place.why_raced)
    if landed != new_data:
        raise NotRun(place.why_raced)
    return new_data, back


def cmd_walk_check(top, wid, record=False, roles_path=None, covers_path=None):
    if record:
        return _record_check(top, wid, roles_path, covers_path)
    data, _, w = _walk_load(top, wid)
    if isinstance(w, Out):
        return 0, {"shape": "out", "line": w.line, "reason": w.reason}
    return 0, _walk_report(w)


def _record_values(target, expect):
    """A step's string values the covers test compares: its target's -- the string, or each value of the mapping --
    and its expect's, `kind` aside."""
    return ([target] if isinstance(target, str) else list(target.values())) + [
        v for k, v in expect.items() if k != "kind"]


def _covers(w, spec):
    """--covers' answer for the record `w`, in its form: the 1-based coverage entries that fail -- whose line is no
    differs step's result: line, or one of whose steps holds a value, `kind` aside, that stands in none of that
    differs step's own target values, expect values (`kind` aside) or decoded observed text, each compared whole as
    its own string -- and each differs step whose result: line no entry names. NotRun(WHY_COVERS_COST) where the
    pairs it compares would pass COVERS_WORK_CAP: each pair counts its recorded step's joined text times the composed
    step's values, before it is compared."""
    differs = {s.result.line: s for s in w.steps if s.result.outcome == "differs"}
    joined, memo, failing, work = {}, {}, [], 0
    for j, entry in enumerate(spec["coverage"], 1):
        s = differs.get(entry["line"])
        ok = s is not None
        for k in entry.get("steps", ()) if ok else ():
            if k > len(spec["steps"]):
                ok = False
                break
            if s.n not in joined:  # each value is one line, so \n joins them without a value standing across two
                target = s.keys["target"].value
                own = ({key: _dq_text(v.text) for key, v in _flow_pairs(target.text)} if target.kind == "flow"
                       else _dq_text(target.text))
                expect = {key: _dq_text(v.text) for key, v in _flow_pairs(s.keys["expect"].value.text)}
                joined[s.n] = "\n".join(_record_values(own, expect) + [_dq_text(s.result.observed.text)])
            if (k, s.n) not in memo:
                step = spec["steps"][k - 1]
                values = _record_values(step["target"], step["expect"])
                work += len(joined[s.n]) * len(values)
                if work > COVERS_WORK_CAP:
                    raise NotRun(WHY_COVERS_COST)
                memo[(k, s.n)] = all(v in joined[s.n] for v in values)
            if not memo[(k, s.n)]:
                ok = False
                break
        if not ok:
            failing.append(j)
    named = {entry["line"] for entry in spec["coverage"]}
    without = [s.n for s in differs.values() if s.result.line not in named]
    return {"state": "ok" if not failing and not without else "fail", "entries": failing,
            "differs_without_entry": without}


def _record_check(top, wid, roles_path, covers_path):
    """walk-check --record: the record's shape, as walk-check prints a walkthrough's; then, in shape, its form, and,
    where that is written, role_in_roles and covers as asked."""
    data, _, w = _walk_load(top, wid, RECORD_PLACE)
    roles = None if roles_path is None else _roles_spec(roles_path)
    covers = None if covers_path is None else _covers_spec(covers_path)
    if isinstance(w, Out):
        return 0, {"shape": "out", "line": w.line, "reason": w.reason}
    report, form = _walk_report(w), _record_form(w)
    report["form"] = ({"state": "written", "line": None, "reason": None} if form is None
                      else {"state": "out", "line": form[0], "reason": form[1]})
    if form is not None:
        return 0, report
    if roles is not None:  # the role whole, as text, never printed
        report["role_in_roles"] = _dq_text(w.wt["role"].value.text) in roles
    if covers is not None:
        report["covers"] = _covers(w, covers)
    return 0, report


def cmd_walk_stamp(top, wid, page, blob, at):
    data, mode, w = _walk_load(top, wid)
    if isinstance(w, Out):
        return _refuse("shape", w.line, w.reason)
    lines = _lines_of(w.texts)
    eol = _eol(lines)
    edits = [(s.result.line - 1, s.result.last, []) for s in w.steps if s.result is not None]
    if "stamp" in w.top:
        edits.append((w.top["stamp"].line - 1, w.top["stamp"].last, []))
    at_k = w.top["walkthrough"].last
    edits.append((at_k, at_k, ["stamp:" + eol, "  page: " + page + eol, "  blob: " + blob + eol,
                               "  at: \"" + at + "\"" + eol]))
    edits.sort(key=lambda e: (e[0], e[1]))
    cleared = [s.n for s in w.steps if s.result is not None]

    def check(after):
        return (_stamp_state(after) == {"state": "ok", "page": page, "blob": blob, "reason": None}
                and [s.n for s in after.steps] == [s.n for s in w.steps]
                and all(s.result is None for s in after.steps))
    got = _walk_write(top, wid, data, mode, lines, edits, check)
    if isinstance(got[0], int):
        return got
    return 0, {"stamp_line": got[1].top["stamp"].line, "cleared": cleared}


def cmd_walk_record(top, wid, n, answer_path):
    data, mode, w = _walk_load(top, wid)
    answer = _answer(answer_path)
    if isinstance(w, Out):
        return _refuse("shape", w.line, w.reason)
    step = next((s for s in w.steps if s.n == n), None)
    if step is None:
        return _refuse("step-absent")
    lines = _lines_of(w.texts)
    outcome = answer["outcome"]
    line = _result_line(step.col, answer, _eol(lines))
    if step.result is not None:
        edit = (step.result.line - 1, step.result.last, [line])
    else:
        edit = (step.last, step.last, [line])

    def recorded(after):
        """The step's result as the answer gave it, its text decoded from what was written."""
        s = next((x for x in after.steps if x.n == n), None)
        if s is None or s.result is None or s.result.outcome != outcome:
            return False
        for key in ("observed", "note"):
            value = getattr(s.result, key)
            if (value is None) != (key not in answer):
                return False
            if value is not None and (value.kind != "dquote" or _dq_text(value.text) != answer[key]):
                return False
        return [x.n for x in after.steps] == [x.n for x in w.steps]
    got = _walk_write(top, wid, data, mode, lines, [edit], recorded)
    if isinstance(got[0], int):
        return got
    if not recorded(got[1]):  # the read-back, decoded
        raise NotRun(WHY_WALK_RACED)
    return 0, {"n": n, "line": next(x for x in got[1].steps if x.n == n).result.line}


def _unit_refused(w, unit):
    """record-form, line null and reason unit -- a word no shape or form reason is -- where the record `w`'s unit is
    not `unit`; None where it is. A record's unit is the unit's id, the id that names it; its own id is compared with
    no name, the form holding it to its class alone."""
    return None if w.wt["unit"].value.text == unit else _refuse("record-form", None, "unit")


def _record_in_form(top, wid, unit):
    """The record <id> read as walk-check --record reads it, held to its form and its unit to `unit`: (None, its
    _Walk, the values _record_form read from it), or the refusal (exit 3) as (code, object, None) -- record-absent,
    nothing at the record's path by lstat; record-form, the record out of its shape (walk-check's line and reason) or
    its form (walk-check --record's), or holding another unit (_unit_refused) -- in that order. Anything else standing
    at the path is refused, exit 2, by the reader."""
    if _nothing_at(top, wid, RECORD_PLACE):
        return _refuse("record-absent") + (None,)
    _, _, w = _walk_load(top, wid, RECORD_PLACE)  # anything else standing there is refused, exit 2, by the reader
    if isinstance(w, Out):
        return _refuse("record-form", w.line, w.reason) + (None,)
    values = {}
    form = _record_form(w, values)
    if form is not None:
        return _refuse("record-form", form[0], form[1]) + (None,)
    other = _unit_refused(w, unit)
    if other is not None:
        return other + (None,)
    return None, w, values


def _taken_steps(steps, values):
    """`steps` with each {"record_step": <n>} replaced by the record's step n, from its form's `values` -- its
    action, target and expect, n a confirmed step: (None, the steps), or the refusal (exit 3) record-step, as (code,
    object), where one names no recorded step or one whose outcome is not confirmed."""
    taken = []
    for s in steps:
        if "record_step" in s:
            outcome, s = values["steps"].get(s["record_step"], (None, None))
            if outcome != "confirmed":  # no recorded step, or one differs or blocked
                return _refuse("record-step")
        taken.append(s)
    return None, taken


def _from_record(top, wid, spec):
    """walk-new's --from, `spec`, with each record_step and from_record taken from the record <id>: (None, the spec
    resolved), or the refusal (exit 3) as (code, object) -- record-absent, nothing at the record's path; record-form,
    the record out of its shape (walk-check's line and reason) or its form (walk-check --record's), or holding a unit
    not --from's (line null, reason unit, a word no shape or form reason is); record-step, a record_step naming no
    recorded step, or one whose outcome is not confirmed -- in that order. Each value is the form's own read of the
    record's lines, decoded, never a line copied: from_record's role, environment and preconditions, and a
    record_step's action, target and expect, its result dropped; and each is held to walk-new's class, as though it
    had come in --from, before walk-new's own writer writes it."""
    code, w, values = _record_in_form(top, wid, spec["unit"])  # another unit's record: record-form, unit
    if code is not None:
        return code, w
    code, steps = _taken_steps(spec["steps"], values)
    if code is not None:
        return code, steps
    head = values if spec.get("from_record") else spec
    resolved = {"unit": spec["unit"], "role": head["role"], "environment": head["environment"],
                "preconditions": head["preconditions"], "steps": steps}
    if "captures" in spec:
        resolved["captures"] = spec["captures"]
    if not (_head_class(resolved) and all(_step_class(s) for s in steps)):  # the form's class is walk-new's
        raise NotRun(WHY_INTERNAL)
    return None, resolved


def _capture_line(c):
    """A capture as walk-new writes one: `  - { slot: "<slot>", after_step: <n>, shows: "<shows>", image: "<image>" }`,
    each text as walk-record writes one and after_step plain digits."""
    return "  - { slot: %s, after_step: %d, shows: %s, image: %s }\n" % (
        _dq(c["slot"]), c["after_step"], _dq(c["shows"]), _dq(c["image"]))


def _captured(w, captures):
    """Whether the walkthrough `w` holds exactly `captures`, read back from its lines: each capture's keys
    CAPTURE_KEYS, its slot, shows and image decoded to the ones asked, its after_step their number; and walk-check
    counting no slot and no image outside its class."""
    if len(w.captures) != len(captures):
        return False
    for got, want in zip(w.captures, captures):
        if set(got) != set(CAPTURE_KEYS) or got["after_step"].kind != "plain" or (
                got["after_step"].text != str(want["after_step"])):
            return False
        if any(got[k].kind != "dquote" or _dq_text(got[k].text) != want[k] for k in ("slot", "shows", "image")):
            return False
    report = _walk_report(w)
    return report["slots_outside_class"] == 0 and report.get("images_outside_class", 0) == 0


def cmd_walk_new(top, wid, from_path, record=False, answer_path=None):
    place = RECORD_PLACE if record else WALK_PLACE
    dfd = _open_dir(top)
    try:
        _walk_probe(dfd, place)
    finally:
        os.close(dfd)
    spec = _steps_spec(from_path, True, not record)  # captures, record_step and from_record: not under --record
    answer = _record_answer(spec, answer_path) if record else None
    if record and spec["unit"] != wid:  # a record's unit is the id that names it: none written otherwise
        raise NotRun(WHY_RECORD_UNIT)
    if "from_record" in spec or any("record_step" in s for s in spec["steps"]):  # --from's class held first
        code, got = _from_record(top, wid, spec)
        if code is not None:
            return code, got
        spec = got
    captures = spec.get("captures", [])
    lines = ["walkthrough:\n", "  id: %s\n" % wid, "  unit: %s\n" % spec["unit"],
             "  role: %s\n" % _dq(spec["role"]), "  environment: %s\n" % _dq(spec["environment"])]
    if spec["preconditions"]:
        lines += ["preconditions:\n"] + ["  - %s\n" % _dq(p) for p in spec["preconditions"]]
    else:
        lines.append("preconditions: []\n")
    lines.append("steps:\n")
    for k, step in enumerate(spec["steps"], 1):
        lines += _step_lines(k, step, 2, 4, "\n", answer)
    if captures:  # after the last step, under one captures:, in --from's order; [] writes none
        lines += ["captures:\n"] + [_capture_line(c) for c in captures]
    data = "".join(lines).encode("utf-8")
    numbers = list(range(1, len(spec["steps"]) + 1))
    if len(data) > WALK_CAP:
        return _refuse("too-large")
    try:
        w = place.read(data)
    except Out:
        raise NotRun(WHY_INTERNAL)
    if ([s.n for s in w.steps] != numbers or w.wt["id"].value.text != wid
            or w.wt["unit"].value.text != spec["unit"] or not _captured(w, captures) or "stamp" in w.top
            or (answer is None and any(s.result is not None for s in w.steps))):
        raise NotRun(WHY_INTERNAL)
    if record and (_record_form(w) is not None or not _answered(w, 1, spec["steps"][0], answer)):
        raise NotRun(WHY_INTERNAL)
    if not _create_walk(top, wid, data, place):
        return _refuse("exists")
    try:
        landed = _walk_read(top, wid, place)[0]
    except Exception:
        raise NotRun(place.why_raced)
    if landed != data:
        raise NotRun(place.why_raced)
    return 0, {"created": True, "steps": numbers}


def cmd_walk_append(top, wid, from_path, record=False, answer_path=None, after=None):
    place = RECORD_PLACE if record else WALK_PLACE
    data, mode, w = _walk_load(top, wid, place)
    spec = _steps_spec(from_path, False)
    answer = _record_answer(spec, answer_path) if record else None
    if isinstance(w, Out):
        return _refuse("shape", w.line, w.reason)
    if record:
        form = _record_form(w)
        if form is not None:  # a record out of its form is refused, never appended to
            return _refuse("record-form", form[0], form[1])
        other = _unit_refused(w, wid)  # another unit's record: its answers are never dropped or added to
        if other is not None:
            return other
    kept = w.steps
    if after is not None:  # --record's alone: the steps after recorded step <after> are dropped
        at = next((k for k, s in enumerate(w.steps) if s.n == after), None)
        if at is None:
            return _refuse("step-absent")
        kept = w.steps[:at + 1]
    elif not w.steps:
        return _refuse("no-steps")
    last, add, dropped = kept[-1], spec["steps"], [s.n for s in w.steps[len(kept):]]
    numbers = list(range(last.n + 1, last.n + 1 + len(add)))
    if len(kept) + len(add) > STEPS_CAP or not STEP_N_RE.fullmatch(str(numbers[-1])):
        return _refuse("too-many-steps")
    lines = _lines_of(w.texts)
    eol = _eol(lines)
    new = [line for k, step in zip(numbers, add) for line in _step_lines(k, step, last.dash, last.col, eol, answer)]
    at_k = w.top["steps"].last
    start = last.last if dropped else at_k  # in form, the dropped steps run from there to the steps block's end

    def check(after_w):
        return [s.n for s in after_w.steps] == [s.n for s in kept] + numbers and (answer is None or (
            _record_form(after_w) is None and _answered(after_w, numbers[0], add[0], answer)))
    got = _walk_write(top, wid, data, mode, lines, [(start, at_k, new)], check, place)
    if isinstance(got[0], int):
        return got
    if answer is not None and not check(got[1]):  # the read-back, decoded
        raise NotRun(place.why_raced)
    return 0, {"appended": numbers} if after is None else {"appended": numbers, "dropped": dropped}


# ---- align ----

def _align_steps(path, why, record_step=False):
    """One of align's lists: the JSON object the file names, at most STEPS_FILE_CAP bytes, read for its steps member
    alone -- every other key ignored, so walk-new's --from serves unchanged -- held as walk-new holds its steps: 1 to
    STEPS_CAP, each a full step or, where `record_step` (the left list's alone), a {"record_step": <n>}; NotRun(why)
    otherwise."""
    spec = _read_json(path, STEPS_FILE_CAP, why)
    if not isinstance(spec, dict) or not _steps_class(spec.get("steps"), record_step):
        raise NotRun(why)
    return spec["steps"]


def _alignment(left, right):
    """R6's one answer for two lists of steps, left and right, each step {action, target, expect}: a left step whose
    expect is None is a record's digest step. Two steps pair where their _norm_key bytes are equal; a digest step pairs
    with a right step whose action is its stated action -- a line of its own, which its digest does not hold -- and
    whose _digest is its target. The pairing has the length of a longest common subsequence, d[i][j] for the first i
    left steps and the first j right ones. Its pairs are chosen backwards from the last: at each place, of the pairs
    that can stand there in a longest pairing -- two steps that pair, both before the pair already chosen for the place
    after it, with room before them for a pair at every earlier place -- the one with the earliest right-hand index,
    then the latest left-hand index. No two of those candidates lie one after the other, or the pairing would be
    longer, so the second rule decides only between candidates sharing a right-hand index. Two paired steps' expects
    differ where the mappings of every key, kind included, each value _norm'd, are unequal; a digest pair is never
    compared. Indices are 1-based, and the object holds them and counts alone."""
    m, n = len(left), len(right)
    lkeys = [None if s["expect"] is None else _norm_key(s["action"], s["target"]) for s in left]
    rkeys = [_norm_key(s["action"], s["target"]) for s in right]
    rdigests = [_digest(s["action"], s["target"]) for s in right]

    def pairs_with(i, j):  # 0-based
        if lkeys[i] is None:  # a record's digest step
            return left[i]["action"] == right[j]["action"] and left[i]["target"] == rdigests[j]
        return lkeys[i] == rkeys[j]
    match = [[pairs_with(i, j) for j in range(n)] for i in range(m)]
    d = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            d[i][j] = d[i - 1][j - 1] + 1 if match[i - 1][j - 1] else max(d[i - 1][j], d[i][j - 1])
    # last[i][j]: the latest left index i' <= i that pairs with right index j, 0 where none does (both 1-based)
    last = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            last[i][j] = i if match[i - 1][j - 1] else last[i - 1][j]
    pairs, bi, bj = [], m + 1, n + 1
    for place in range(d[m][n], 0, -1):
        # The earliest right index whose latest pairing left index before bi leaves room for the places before it:
        # d grows with i, so where that latest left index leaves no room, no earlier one does.
        i, j = next((last[bi - 1][j], j) for j in range(1, bj)
                    if last[bi - 1][j] and d[last[bi - 1][j] - 1][j - 1] >= place - 1)
        pairs.append([i, j])
        bi, bj = i, j
    pairs.reverse()
    digest = [p for p in pairs if left[p[0] - 1]["expect"] is None]
    differ = [p for p in pairs if left[p[0] - 1]["expect"] is not None and (
        {k: _norm(v) for k, v in left[p[0] - 1]["expect"].items()}
        != {k: _norm(v) for k, v in right[p[1] - 1]["expect"].items()})]
    lp, rp = {p[0] for p in pairs}, {p[1] for p in pairs}
    return {"pairs": pairs, "expect_differs": differ, "digest_pairs": digest,
            "left_unpaired": [k for k in range(1, m + 1) if k not in lp],
            "right_unpaired": [k for k in range(1, n + 1) if k not in rp],
            "last_pair": pairs[-1] if pairs else None, "left": m, "right": n}


def cmd_align(top, right_path, left_path=None, wid=None, left_record=None):
    """align: --left's list, or the record --left-record names, against --right's, by _alignment. --left is held to
    its class, then --right; then, where --left holds a record_step, --id must be given and the record it names is
    read, or the record --left-record names, its unit held to that id: record-absent, record-form, then record-step,
    as walk-new reads one."""
    left = None if left_path is None else _align_steps(left_path, WHY_LEFT, True)
    right = _align_steps(right_path, WHY_RIGHT)
    if left_record is not None:
        code, got, values = _record_in_form(top, left_record, left_record)
        if code is not None:
            return code, got
        left = [step for _, step in values["steps"].values()]  # by its form, its step numbers run 1 to k in order
    elif any("record_step" in s for s in left):
        if wid is None:
            raise NotRun(WHY_LEFT_ID)
        code, got, values = _record_in_form(top, wid, wid)
        if code is not None:
            return code, got
        code, left = _taken_steps(left, values)
        if code is not None:
            return code, left
    return 0, _alignment(left, right)


def cmd_id_class(value):
    return 0, {"unit_id": _unit_id(value), "walkthrough": _walkthrough(value)}


# ---- the command line ----

class _Parser(argparse.ArgumentParser):
    """argparse, whose refusal is the one fixed usage line: its own message can echo an argument."""

    def error(self, message):
        raise NotRun(WHY_USAGE)


def _unit_id(s):
    return UNIT_ID_RE.fullmatch(s) is not None


def _status(s):
    """The status class, less the words YAML reads as something other than a string: --status, --from and --block."""
    return STATUS_RE.fullmatch(s) is not None and s not in STATUS_RESERVED


def _walkthrough(s):
    """The unit-id class, less every value YAML reads, written plain, as something other than a string, and a few
    spellings of digits, _ and . that YAML reads as strings: --walkthrough."""
    return _unit_id(s) and NON_STRING_RE.fullmatch(s) is None


def _page_path(s):
    return PAGE_PATH_RE.fullmatch(s) is not None and all(seg not in ("", ".", "..") for seg in s.split("/"))


def _stamp_page(s):
    """A stamp's page, and walk-stamp's --page: the page-path class, at most STAMP_PAGE_CAP bytes, so walk-check never
    prints a longer one."""
    return _page_path(s) and len(s) <= STAMP_PAGE_CAP  # the class is ASCII: a character is a byte


def _args(argv):
    """(the subcommand's function, its arguments), every flag checked; NotRun names the first that fails, and nothing
    is read or run before every flag has passed."""
    # argparse takes --name=value as the flag and its value, and the last of a repeated flag, so a value a caller
    # lets through after its own could replace it. A value is always its own argument, and never opens with -.
    if any(t.startswith("--") and "=" in t for t in argv) or any(argv.count(f) > 1 for f in SINGLE_FLAGS):
        raise NotRun(WHY_USAGE)
    ap = _Parser(prog="backlog-lines.py", add_help=False, allow_abbrev=False)
    sub = ap.add_subparsers(dest="verb")
    cp = sub.add_parser("check", add_help=False, allow_abbrev=False)
    cp.add_argument("--repo")
    mp = sub.add_parser("moved", add_help=False, allow_abbrev=False)
    mp.add_argument("--repo")
    mp.add_argument("--base")
    mp.add_argument("--id", action="append")
    mp.add_argument("--own-moves", action="store_true")
    mp.add_argument("--records", action="store_true")
    ep = sub.add_parser("edit", add_help=False, allow_abbrev=False)
    ep.add_argument("--repo")
    ep.add_argument("--id", action="append")
    ep.add_argument("--status")
    ep.add_argument("--page-path")
    ep.add_argument("--from", dest="from_status")
    ep.add_argument("--walkthrough")
    ep.add_argument("--block")
    xp = sub.add_parser("export", add_help=False, allow_abbrev=False)
    xp.add_argument("--repo")
    xp.add_argument("--commit")
    xp.add_argument("--out")
    xp.add_argument("--manifest")
    xp.add_argument("--whole", action="store_true")
    xp.add_argument("--path", action="append")
    lp = sub.add_parser("align", add_help=False, allow_abbrev=False)
    lp.add_argument("--repo")
    lp.add_argument("--right")
    lp.add_argument("--left")
    lp.add_argument("--left-record", dest="left_record")
    lp.add_argument("--id", action="append")
    for verb, flags in WALK_FLAGS.items():
        wp = sub.add_parser(verb, add_help=False, allow_abbrev=False)
        wp.add_argument("--repo")
        wp.add_argument("--id", action="append")
        for flag in flags:
            wp.add_argument(flag, dest=flag[2:] + "_arg")
        if verb in RECORD_FLAGS:
            wp.add_argument("--record", action="store_true")
            for flag in RECORD_FLAGS[verb]:
                wp.add_argument(flag, dest=flag[2:] + "_arg")
    ip = sub.add_parser("id-class", add_help=False, allow_abbrev=False)
    ip.add_argument("--id", action="append")
    a = ap.parse_args(argv)
    if a.verb == "id-class":  # tests its --id, reading and running nothing
        if not a.id or len(a.id) != 1:
            raise NotRun(WHY_USAGE)
        return cmd_id_class, (a.id[0],)
    if a.verb not in ("check", "moved", "edit", "export", "align") + tuple(WALK_FLAGS) or not a.repo:
        raise NotRun(WHY_USAGE)
    if a.verb in WALK_FLAGS:
        return _walk_args(a)
    if a.verb == "check":
        checks = []
    elif a.verb == "moved":
        if a.base is None or not a.id:
            raise NotRun(WHY_USAGE)
        checks = [(all(_unit_id(i) for i in a.id), WHY_ID), (BRANCH_RE.fullmatch(a.base) is not None, WHY_BASE)]
    elif a.verb == "edit":
        if a.status is None or not a.id or len(a.id) != 1:
            raise NotRun(WHY_USAGE)
        checks = [(_unit_id(a.id[0]), WHY_ID),
                  (_status(a.status), WHY_STATUS),
                  (a.page_path is None or _page_path(a.page_path), WHY_PAGE_PATH),
                  (a.from_status is None or _status(a.from_status), WHY_FROM),
                  (a.walkthrough is None or _walkthrough(a.walkthrough), WHY_WALKTHROUGH),
                  (a.block is None or _status(a.block), WHY_BLOCK)]
    elif a.verb == "align":  # --right, and exactly one of --left and --left-record; --id with --left alone, once
        if a.right is None or (a.left is None) == (a.left_record is None) or (
                a.id is not None and (a.left is None or len(a.id) != 1)):
            raise NotRun(WHY_USAGE)
        checks = [(_abs_path(a.right), WHY_RIGHT_PATH),
                  (a.left is None or _abs_path(a.left), WHY_LEFT_PATH),
                  (a.left_record is None or _unit_id(a.left_record), WHY_LEFT_RECORD),
                  (a.id is None or _unit_id(a.id[0]), WHY_ID)]
    else:
        if a.commit is None or a.out is None or a.manifest is None or not (a.whole or a.path):
            raise NotRun(WHY_USAGE)
        checks = [(_abs_path(a.repo), WHY_REPO_ABS),
                  (OBJECT_ID_RE.fullmatch(a.commit) is not None, WHY_COMMIT),
                  (_abs_path(a.out), WHY_OUT),
                  (_abs_path(a.manifest), WHY_MANIFEST),
                  (all(_rel_path(p) for p in a.path or ()), WHY_PATH)]
    for ok, why in checks:
        if not ok:
            raise NotRun(why)
    if not os.path.isdir(a.repo):
        raise NotRun(WHY_REPO)
    if a.verb == "check":
        return cmd_check, (a.repo,)
    if a.verb == "moved":
        return cmd_moved, (a.repo, a.base, list(dict.fromkeys(a.id)), a.own_moves, a.records)
    if a.verb == "edit":
        return cmd_edit, (a.repo, a.id[0], a.status, a.page_path, a.from_status, a.walkthrough, a.block)
    if a.verb == "align":
        return cmd_align, (a.repo, a.right, a.left, a.id[0] if a.id else None, a.left_record)
    _fresh(a.out, WHY_OUT)
    _fresh(a.manifest, WHY_MANIFEST)
    if _same_place(a.out, a.manifest):
        raise NotRun(WHY_MANIFEST)
    return cmd_export, (a.repo, a.commit, a.out, a.manifest, a.whole, list(dict.fromkeys(a.path or ())))


# Each walk verb's flags besides --repo and --id, every one required.
WALK_FLAGS = {"walk-check": (), "walk-stamp": ("--page", "--blob", "--at"), "walk-record": ("--n", "--answer"),
              "walk-new": ("--from",), "walk-append": ("--from",)}
# The verbs that take the bare --record, and the flags each takes only with it: --answer required under it.
RECORD_FLAGS = {"walk-check": ("--roles", "--covers"), "walk-new": ("--answer",),
                "walk-append": ("--answer", "--after")}


def _walk_args(a):
    """A walk verb's (function, arguments), every flag checked before anything is read."""
    got = {flag: getattr(a, flag[2:] + "_arg") for flag in WALK_FLAGS[a.verb]}
    if not a.id or len(a.id) != 1 or any(v is None for v in got.values()):
        raise NotRun(WHY_USAGE)
    record = getattr(a, "record", False)
    opt = {flag: getattr(a, flag[2:] + "_arg") for flag in RECORD_FLAGS.get(a.verb, ())}
    if (not record and any(v is not None for v in opt.values())) or (
            record and "--answer" in opt and opt["--answer"] is None):
        raise NotRun(WHY_USAGE)
    wid = a.id[0]
    # walk-new writes the id plain, as edit writes --walkthrough, so it takes that class.
    checks = [(_walkthrough(wid), WHY_WALK_ID) if a.verb == "walk-new" else (_unit_id(wid), WHY_ID)]
    if a.verb == "walk-stamp":
        checks += [(_stamp_page(got["--page"]), WHY_PAGE), (OBJECT_ID_RE.fullmatch(got["--blob"]) is not None,
                                                          WHY_BLOB_ARG),
                   (STAMP_AT_RE.fullmatch(got["--at"]) is not None, WHY_AT)]
    elif a.verb == "walk-record":
        checks += [(STEP_N_RE.fullmatch(got["--n"]) is not None, WHY_N), (_abs_path(got["--answer"]), WHY_ANSWER_PATH)]
    elif a.verb in ("walk-new", "walk-append"):
        checks.append((_abs_path(got["--from"]), WHY_STEPS_PATH))
    for flag, test, why in (("--answer", _abs_path, WHY_ANSWER_PATH), ("--after", STEP_N_RE.fullmatch, WHY_AFTER),
                            ("--roles", _abs_path, WHY_ROLES_PATH), ("--covers", _abs_path, WHY_COVERS_PATH)):
        if opt.get(flag) is not None:
            checks.append((bool(test(opt[flag])), why))
    for ok, why in checks:
        if not ok:
            raise NotRun(why)
    if not os.path.isdir(a.repo):
        raise NotRun(WHY_REPO)
    verb = {"walk-check": cmd_walk_check, "walk-stamp": cmd_walk_stamp, "walk-record": cmd_walk_record,
            "walk-new": cmd_walk_new, "walk-append": cmd_walk_append}[a.verb]
    rest = {"walk-stamp": lambda: (got["--page"], got["--blob"], got["--at"]),
            "walk-record": lambda: (int(got["--n"]), got["--answer"])}.get(a.verb, lambda: tuple(got.values()))()
    if record:  # --record, then the verb's record flags in its RECORD_FLAGS order, --after a number
        rest += (True,) + tuple(int(v) if f == "--after" and v is not None else v for f, v in opt.items())
    return verb, (a.repo, wid) + rest


def _drop_stdout():
    """Point stdout's descriptor at the null device, so the interpreter's own flush at exit has nothing left to fail
    on and prints nothing of its own."""
    try:
        null = os.open(os.devnull, os.O_WRONLY)
        os.dup2(null, sys.stdout.fileno())
        os.close(null)
    except (OSError, ValueError, AttributeError, io.UnsupportedOperation):
        pass


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    try:
        verb, args = _args(argv)
        code, obj = verb(*args)
        text = json.dumps(obj, indent=2, ensure_ascii=True) + "\n"
    except NotRun as e:
        sys.stderr.write("backlog-lines: not run (%s)\n" % e.args[0])
        return 2
    except Exception:  # anything else is a defect here; its text could carry the backlog's, so it is never printed
        sys.stderr.write("backlog-lines: not run (%s)\n" % WHY_INTERNAL)
        return 2
    try:
        sys.stdout.write(text)
        sys.stdout.flush()
    except BrokenPipeError:  # the reader closed stdout first: nobody is left to read it
        _drop_stdout()
        return code
    except Exception:  # a full disk, an I/O error: stdout may hold part of the object, and the line says so
        _drop_stdout()
        sys.stderr.write("backlog-lines: not run (%s)\n" % WHY_INTERNAL)
        return 2
    return code


# ==== selftest ====

BF_PATH = os.path.join(HERE, os.pardir, "references", "docs-audit", "backlog-format.md")
FH_PATH = os.path.join(HERE, os.pardir, "references", "finish-and-handoff.md")
VIS_PATH = os.path.join(HERE, os.pardir, "references", "docs-workflow", "visibility.md")
DW_PATH = os.path.join(HERE, os.pardir, "commands", "docs-write.md")
DV_PATH = os.path.join(HERE, os.pardir, "commands", "docs-verify.md")
DC_PATH = os.path.join(HERE, os.pardir, "commands", "docs-capture.md")
BR_PATH = os.path.join(HERE, os.pardir, "references", "docs-iteration", "backlog-run.md")
EC_PATH = os.path.join(HERE, os.pardir, "references", "docs-audit", "evidence-contract.md")
UB_PATH = os.path.join(HERE, os.pardir, "references", "docs-iteration", "unit-brief.md")
WC_PATH = os.path.join(HERE, os.pardir, "agents", "walkthrough-composer.md")
BF_LEAD = "**The line shape a backlog run reads.**"
WALK_LEAD = "**The shape a walkthrough is read in.**"
# The image-slot comment's opening, page text a program matches: unit-brief section 3.3's step 5 gives the comment, and
# docs-verify.md's slot program finds it on a page by this opening.
SLOT_COMMENT = "<!-- docs-image-slot: "
# The rule for when a walkthrough step states a claim, with what an instruction's own effect is, held in two copies:
# unit-brief section 2.1 and walkthrough-composer's Method step 3. Each copy runs from STATES_LEAD to the first
# STATES_END after it, and holds EFFECT_LEAD, the own effect's definition, once.
STATES_LEAD = "**A step states a claim**"
EFFECT_LEAD = "**An instruction's own effect**"
STATES_END = "and states the instruction all the same."
# backlog-run.md's two marker programs, section 10.1's read and section 10.2's test, find the page-level marker in
# evidence-contract section 3 by this phrase; /docs-write runs them at its Phase 0 and Phase 9, and /docs-verify at
# its Phase 0 and its Phases 1 and 4. docs-verify.md's own marker program, which removes the marker, finds it by the
# same phrase.
EC_MARKER_PHRASE = "this page-level marker, character for character: "
# An internal page's first line after its frontmatter, which backlog-run.md's section 10.2 program, and docs-verify.md's
# marker program and frontmatter program, match as page text.
VISIBILITY_MARKER = "<!-- docs-visibility: internal -->"
MINI = ("schema_version: 1\n"                          # 1
        "units:\n"                                     # 2
        "  - id: U-001\n"                              # 3
        "    title: \"Place an order\"\n"              # 4
        "    roles: [customer]\n"                      # 5
        "    status: missing             # missing|drafted\n"  # 6
        "    page_path: null\n"                        # 7
        "    blocked_by: []\n"                         # 8
        "threshold: 2\n")                              # 9
DRAFTED = MINI.replace("status: missing", "status: drafted")
STATUS6 = "    status: missing             # missing|drafted\n"
WALK8 = "    walkthrough: null\n"
MINI_W = MINI.replace("    page_path: null\n", "    page_path: null\n" + WALK8)  # the entry is lines 3 to 9


class _Fail(Exception):
    pass


def _eq(got, want, what=""):
    if got != want:
        raise _Fail("%s: got %r, want %r" % (what, got, want))


def _true(cond, what):
    if not cond:
        raise _Fail(what)


def _bf_sample():
    """BF section 1's schema block, verbatim: the text between its ```yaml fence and the fence closing it."""
    with open(BF_PATH, encoding="utf-8") as fh:
        text = fh.read()
    section = text.split("\n## 1. The schema\n", 1)[1]
    return section.split("\n```yaml\n", 1)[1].split("\n```\n", 1)[0] + "\n"


def _put(top, data):
    d = os.path.join(top, BACKLOG_DIR)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, BACKLOG_NAME), "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def _get(top):
    with open(os.path.join(top, BACKLOG_DIR, BACKLOG_NAME), "rb") as fh:
        return fh.read()


def _fx(cwd, *args, date=None):
    """A fixture's git command, its stdout; HOME is the case's empty directory, so no user configuration is read. A
    `date` (seconds since the epoch) fixes the author and committer dates, for a fixture whose shape turns on them."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({"GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"})
    if date is not None:
        env.update({"GIT_AUTHOR_DATE": "@%d +0000" % date, "GIT_COMMITTER_DATE": "@%d +0000" % date})
    r = subprocess.run(["git", "-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid",
                        "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false",
                        *args], cwd=cwd, env=env, check=True, stdin=subprocess.DEVNULL, capture_output=True)
    return r.stdout.decode("utf-8", "replace")


def _repo(tmp, data, name="top", branch="main"):
    """A git repository at <tmp>/<name> whose one commit holds the backlog `data`."""
    top = os.path.join(tmp, name)
    os.makedirs(top)
    _fx(top, "init", "-q", "-b", branch)
    _put(top, data)
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "backlog")
    return top


def _branch_with(top, name, data, start="main"):
    """A branch `name` cut from `start` whose one commit sets the backlog to `data` (None removes it); HEAD stays."""
    head = _fx(top, "symbolic-ref", "--short", "HEAD").strip()
    _fx(top, "switch", "-q", "-c", name, start)
    if data is None:
        _fx(top, "rm", "-q", BACKLOG_PATH)
    else:
        _put(top, data)
        _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "backlog on a branch")
    _fx(top, "switch", "-q", head)


def _call(argv):
    """(exit code, stdout, stderr) of main(argv), run in this process with _IO reset first."""
    for k in _IO:
        _IO[k] = 0
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


def _obj(out):
    obj = json.loads(out)
    _true(isinstance(obj, dict), "stdout is one JSON object")
    return obj


def _refused(code, out, err, why):
    _eq((code, out, err), (2, "", "backlog-lines: not run (%s)\n" % why), "exit 2")


def _check(top):
    code, out, err = _call(["check", "--repo", top])
    _eq((code, err), (0, ""), "check's exit and stderr")
    return _obj(out)


def _shape(tmp, data, name="top"):
    top = os.path.join(tmp, name)
    _put(top, data)
    return _check(top)


def _out(tmp, data, line, reason, name="top"):
    _eq(_shape(tmp, data, name), {"shape": "out", "line": line, "reason": reason}, name)


def _ok(units=1, schema="1", duplicates=(), dup_out=0, ids_out=0):
    return {"shape": "ok", "schema_version": schema, "units": units, "duplicates": list(duplicates),
            "duplicates_outside_class": dup_out, "ids_outside_class": ids_out}


def _moved(top, *ids, base="main", own_moves=False, records=False):
    argv = ["moved", "--repo", top, "--base", base]
    for i in ids:
        argv += ["--id", i]
    if own_moves:
        argv.append("--own-moves")
    if records:
        argv.append("--records")
    return _call(argv)


def _moved_ok(top, *ids, base="main", own_moves=False, bases=None):
    """moved's object less its `base` member, which is checked here: against `bases`, given as {"moved": ...,
    "unreadable": ...}, or, where none is given, against the entries of `moved` and `unreadable` named <base> or
    origin/<base> -- right only where no ref is printed under a base's name, which a case that makes one says."""
    code, out, err = _moved(top, *ids, base=base, own_moves=own_moves)
    _eq((code, err), (0, ""), "moved's exit and stderr")
    obj = _obj(out)
    _true("base" in obj, "moved prints a base member")
    got = obj.pop("base")
    if bases is None:
        names = (base, "origin/" + base)
        bases = {"moved": {uid: [n for n in refs if n in names] for uid, refs in obj["moved"].items()
                           if any(n in names for n in refs)},
                 "unreadable": [n for n in obj["unreadable"] if n in names]}
    _eq(got, bases, "moved's base member")
    return obj


def _edit(top, uid, status, page_path=None, frm=None, walkthrough=None, block=None):
    argv = ["edit", "--repo", top, "--id", uid, "--status", status]
    for flag, value in (("--page-path", page_path), ("--from", frm), ("--walkthrough", walkthrough),
                        ("--block", block)):
        if value is not None:
            argv += [flag, value]
    return _call(argv)


# ---- the shape ----

def case_bf_sample_in_shape(tmp):
    """BF section 1's own schema, read from the reference itself, is in shape: one unit, schema_version 1."""
    _eq(_shape(tmp, _bf_sample()), _ok(units=1, schema="1"))


def case_crlf_ok(tmp):
    _eq(_shape(tmp, _bf_sample().replace("\n", "\r\n")), _ok(units=1, schema="1"))


def case_quoted_scalars_in(tmp):
    data = MINI.replace("    title: \"Place an order\"\n",
                        "    title: 'it''s'\n" + r'    priority_reason: "a \" b"' + "\n"
                        + r'    note: "ends \\"' + "\n")
    _eq(_shape(tmp, data), _ok())


def case_block_scalar_out(tmp):
    """A hand-edited priority_reason block holding a line that looks like an entry."""
    _out(tmp, MINI.replace("    roles: [customer]\n", "    priority_reason: |\n      - id: U-002\n"), 5,
         "block-scalar")


def case_quoted_multiline_out(tmp):
    _out(tmp, MINI.replace("    title: \"Place an order\"\n", "    title: \"Place an\n      order\"\n"), 4,
         "unclosed-quote")
    # In a flow collection a quote opens a quoted scalar only directly after [, {, , or `: `, where both tokenizer
    # families open one; anywhere else outside a plain scalar one family opens a scalar there and the other does not,
    # so the quote is out of shape, closed or not. Inside a plain scalar a quote is the scalar's.
    for name, line in (("after-quote", "    roles: [\"a\"' b]\n"), ("after-closed-quote", "    roles: [\"a\" 'b']\n"),
                       ("after-colon", "    roles: [a, :'b]\n"), ("after-colon-closed", "    roles: [a, :'b']\n"),
                       ("after-dash", "    roles: [- 'b]\n"),
                       ("after-bracket", "    roles: [[a]'b']\n")):
        _out(tmp, MINI.replace("    roles: [customer]\n", line), 5, "unclosed-quote", name)
    for name, line in (("in-plain", "    roles: [it's, a 'b c, x:'y]\n"),
                       ("token-starts", "    roles: [ 'a', \"b\" , ['c'], {d: 'e', f:  \"g\"}]\n")):
        _eq(_shape(tmp, MINI.replace("    roles: [customer]\n", line), name), _ok(), name)


def case_flow_question_out(tmp):
    """A `?` outside quotes in a flow collection is out of shape. libyaml keeps it inside a plain scalar and pure-Python
    PyYAML opens a key there, so a quote after it hides a bracket from one family and not from the other: here libyaml
    reads lines 6 to 9 as one string inside U-001's roles, while a reader taking the quote as a scalar would see a
    second entry, U-002, and edit its status outside any entry a YAML reader knows."""
    data = ("schema_version: 1\n"
            "units:\n"
            "  - id: U-001\n"
            "    status: missing\n"
            "    page_path: null\n"
            "    roles: [a?', [' ]\n"
            "  - id: U-002\n"
            "    status: missing\n"
            "    page_path: null\n"
            "    title: ', ]] # '\n"
            "threshold: 2\n")
    _out(tmp, data, 6, "key", "check")
    top = _repo(tmp, data, "edit")
    code, out, err = _edit(top, "U-002", "drafted", "docs/x.md")
    _eq((code, err), (3, ""), "edit on U-002")
    _eq(_obj(out), {"refused": "shape", "line": 6, "reason": "key"}, "edit on U-002")
    _eq(_get(top), data.encode("utf-8"), "untouched")
    code, out, err = _moved(top, "U-002")
    _refused(code, out, err, WHY_WORKING_SHAPE)
    for name, line in (("mapping", "    roles: {a?', {': 1 }\n"), ("first", "    roles: [?'[']\n"),
                       ("in-plain", "    roles: [what?]\n"), ("after-space", "    roles: [a ?b]\n")):
        _out(tmp, MINI.replace("    roles: [customer]\n", line), 5, "key", name)
    _eq(_shape(tmp, MINI.replace("    title: \"Place an order\"\n", "    title: what? 'yes'\n"), "block"), _ok(),
        "a ? outside a flow collection")


def case_flow_multiline_out(tmp):
    _out(tmp, MINI.replace("    roles: [customer]\n", "    roles: [customer,\n      admin]\n"), 5, "unclosed-flow")
    # A # between a flow's tokens opens a comment to a YAML reader, so the collection goes on to the next line.
    for name, line in (("bracket", "    roles: [#customer]\n"), ("quote", "    roles: [\"a\"#b]\n"),
                       ("comma", "    roles: [a,#b]\n")):
        _out(tmp, MINI.replace("    roles: [customer]\n", line), 5, "unclosed-flow", name)
    _eq(_shape(tmp, MINI.replace("    roles: [customer]\n", "    roles: [a#b, c]\n"), "in-plain"), _ok())


def case_continuation_out(tmp):
    _out(tmp, MINI.replace("    title: \"Place an order\"\n", "    title: Place an\n      order\n"), 5,
         "continuation", "deeper")
    _out(tmp, MINI.replace("    title: \"Place an order\"\n", "    title: Place an\n    order\n"), 5,
         "continuation", "level")


def case_nested_continuation_out(tmp):
    """A deeper `- ` line under a key with a value on its line is that value's plain continuation to a YAML reader --
    status "missing - drafted" -- so it is out of shape, never read as a list under the key."""
    _out(tmp, MINI.replace(STATUS6, STATUS6 + "      - drafted\n"), 7, "continuation")


def case_anchor_alias_tag_tab_out(tmp):
    title = "    title: \"Place an order\"\n"
    for name, line, reason in (("anchor", "    title: &t Place an order\n", "anchor"),
                               ("alias", "    title: *t\n", "alias"),
                               ("tag", "    title: !!str Place an order\n", "tag"),
                               ("tab", "    title:\t\"Place an order\"\n", "tab"),
                               ("flow-anchor", "    title: [&t a]\n", "anchor")):
        _out(tmp, MINI.replace(title, line), 4, reason, name)


def case_control_out(tmp):
    title = "    title: \"Place an order\"\n"
    for name, ch in (("cr", "\r"), ("vt", "\x0b"), ("del", "\x7f"), ("c1-first", "\x80"), ("nel", "\x85"),
                     ("c1-last", "\x9f"), ("ls", "\u2028"), ("ps", "\u2029"), ("fffe", "\ufffe"), ("ffff", "\uffff")):
        _out(tmp, MINI.replace(title, "    title: a%sb\n" % ch), 4, "control", name)
    _out(tmp, MINI + "# the end\r", 10, "control", "cr-at-eof")
    _eq(_shape(tmp, MINI.replace(title, "    title: \"caf\u00e9 \u00a0 \ufffd\"\n"), "printable"), _ok(),
        "printable non-ASCII")


def case_encoding_out(tmp):
    _out(tmp, MINI.encode("utf-8").replace(b"Place an order", b"caf\xe9"), 4, "encoding")


def case_key_out(tmp):
    _out(tmp, MINI.replace(STATUS6, "    \"status\": drafted\n" + STATUS6), 6, "key", "quoted")
    _out(tmp, MINI.replace(STATUS6, "    status : missing\n"), 6, "key", "spaced")
    _out(tmp, MINI.replace(STATUS6, "    ? x\n" + STATUS6), 6, "key", "complex")


def case_second_id_out(tmp):
    _out(tmp, MINI.replace("    roles: [customer]\n", "    id: U-002\n    roles: [customer]\n"), 5, "duplicate-key")


def case_duplicate_status_out(tmp):
    _out(tmp, MINI.replace("    page_path: null\n", "    page_path: null\n    status: drafted\n"), 8,
         "duplicate-key")


def case_column0_entries_out(tmp):
    """units: followed by its entries at column 0, a block sequence at its key's own indent -- and the same inside an
    entry, roles: followed by its items at the entry's key indent."""
    _out(tmp, "schema_version: 1\nunits:\n- id: U-001\n  status: missing\n", 3, "indent")
    _out(tmp, MINI.replace("    roles: [customer]\n", "    roles:\n    - customer\n"), 6, "indent", "in-entry")


def case_nbsp_indent_out(tmp):
    """An entry key indented with U+00A0: after the key indent's spaces, and in place of them."""
    _out(tmp, MINI.replace(STATUS6, "    \u00a0status: missing\n"), 6, "indent", "after")
    _out(tmp, MINI.replace(STATUS6, "\u00a0\u00a0\u00a0\u00a0status: missing\n"), 6, "indent", "instead")


def case_trailing_text_out(tmp):
    _out(tmp, MINI.replace("    title: \"Place an order\"\n", "    title: \"a\" b\n"), 4, "trailing", "quote")
    _out(tmp, MINI.replace("    roles: [customer]\n", "    roles: [a] b\n"), 5, "trailing", "flow")


def case_status_missing_out(tmp):
    _out(tmp, MINI.replace(STATUS6, ""), 3, "status")


def case_status_flow_out(tmp):
    _out(tmp, MINI.replace(STATUS6, "    status: [missing]\n"), 6, "status")


def case_document_start_line_one_only(tmp):
    """BF section 1's `---` as line 1 only: in shape on line 1, a CRLF ending included; out of shape on a later line,
    or with anything after it on line 1 -- so each side of the reader's line-1 test turns a case red."""
    _eq(_shape(tmp, "---\n" + MINI, "first"), _ok(), "line 1")
    _eq(_shape(tmp, "---\r\n" + MINI, "first-crlf"), _ok(), "line 1, CRLF")
    _out(tmp, "schema_version: 1\n---\n" + MINI.split("\n", 1)[1], 2, "continuation", "second")
    _out(tmp, MINI + "---\n", 10, "continuation", "last")
    _out(tmp, "--- x\n" + MINI, 1, "continuation", "first-trailing")


def case_entry_indent_non_id_out(tmp):
    _out(tmp, MINI.replace("threshold: 2\n", "  - title: x\n    status: missing\nthreshold: 2\n"), 9, "entry-opener")


def case_too_large_out(tmp):
    data = MINI.encode("utf-8") + (b"# " + b"x" * 1021 + b"\n") * 8193
    _true(len(data) > SHAPE_CAP, "the fixture is above 8 MiB")
    _out(tmp, data, 0, "too-large")


def case_units_twice_out(tmp):
    _out(tmp, MINI + "units:\n  - id: U-002\n    status: missing\n", 10, "units-twice")


def case_units_flow_out(tmp):
    _out(tmp, "schema_version: 1\nunits: [{id: U-1}]\n", 2, "units-not-block")


def case_units_empty_ok(tmp):
    _eq(_shape(tmp, "schema_version: 1\nunits: []\n"), _ok(units=0))


def case_under_indent_out(tmp):
    _out(tmp, MINI.replace("threshold: 2\n", " stray: x\nthreshold: 2\n"), 9, "indent", "under-units")
    _out(tmp, MINI.replace("    title: \"Place an order\"\n", "   title: \"Place an order\"\n"), 4, "indent",
         "under-key")


def case_id_quoted_out(tmp):
    _out(tmp, MINI.replace("  - id: U-001\n", "  - id: \"U-001\"\n"), 3, "entry-opener")


def case_duplicate_id(tmp):
    more = "  - id: U-001\n    status: drafted\n  - id: x y\n    status: missing\nthreshold: 2\n"
    _eq(_shape(tmp, MINI.replace("threshold: 2\n", more), "one"), _ok(units=3, duplicates=["U-001"], ids_out=1))
    twice = "  - id: x y\n    status: drafted\n  - id: x y\n    status: missing\nthreshold: 2\n"
    top = os.path.join(tmp, "two")
    _put(top, MINI.replace("threshold: 2\n", twice))
    code, out, err = _call(["check", "--repo", top])
    _eq(_obj(out), _ok(units=3, dup_out=1, ids_out=2), "outside the class")
    _true("x y" not in out + err, "an id outside the class is never printed")


def case_symlink_refused(tmp):
    """A symbolic link at the backlog, or at .dev-workflows, is refused, never followed: exit 2, nothing read."""
    elsewhere = os.path.join(tmp, "elsewhere")
    _put(elsewhere, MINI)
    target = os.path.join(elsewhere, BACKLOG_DIR, BACKLOG_NAME)
    for name, why in (("file", WHY_FILE), ("dir", WHY_DIR)):
        top = _repo(tmp, MINI, name)
        if name == "file":
            os.remove(os.path.join(top, BACKLOG_DIR, BACKLOG_NAME))
            os.symlink(target, os.path.join(top, BACKLOG_DIR, BACKLOG_NAME))
        else:
            os.remove(os.path.join(top, BACKLOG_DIR, BACKLOG_NAME))
            os.rmdir(os.path.join(top, BACKLOG_DIR))
            os.symlink(os.path.join(elsewhere, BACKLOG_DIR), os.path.join(top, BACKLOG_DIR))
        for argv in (["check", "--repo", top], ["moved", "--repo", top, "--base", "main", "--id", "U-001"],
                     ["edit", "--repo", top, "--id", "U-001", "--status", "drafted"]):
            code, out, err = _call(argv)
            _refused(code, out, err, why)
            _eq((_IO["reads"], _IO["writes"]), (0, 0), "%s %s: nothing read or written" % (name, argv[0]))
    _eq(_get(elsewhere), MINI.encode("utf-8"), "the link's target")


def case_not_regular_refused(tmp):
    """A directory or a FIFO at the backlog's path is no regular file: exit 2 at once, nothing read."""
    for name in ("directory", "fifo"):
        top = os.path.join(tmp, name)
        os.makedirs(os.path.join(top, BACKLOG_DIR))
        path = os.path.join(top, BACKLOG_DIR, BACKLOG_NAME)
        os.mkdir(path) if name == "directory" else os.mkfifo(path)
        code, out, err = _call(["check", "--repo", top])
        _refused(code, out, err, WHY_FILE)
        _eq(_IO["reads"], 0, name)


# ---- moved ----

def case_moved_on_branch(tmp):
    seed = _repo(tmp, MINI, "seed")
    up = os.path.join(tmp, "up.git")
    _fx(tmp, "clone", "-q", "--bare", seed, up)
    top = os.path.join(tmp, "top")
    _fx(tmp, "clone", "-q", up, top)
    _branch_with(top, "feat/a", DRAFTED)
    _eq(_moved_ok(top, "U-001"), {"moved": {"U-001": ["feat/a"]}, "unreadable": [], "read": 1, "more": 0,
                                  "names_outside_class": 0}, "on a branch")
    _fx(top, "switch", "-q", "feat/a")  # HEAD's own branch is never examined: the working backlog is its
    _eq(_moved_ok(top, "U-001"), {"moved": {}, "unreadable": [], "read": 0, "more": 0, "names_outside_class": 0},
        "HEAD's branch")
    _fx(top, "switch", "-q", "-c", "ahead", "main")  # a local <base> ahead of origin/<base> is read as the base is
    _fx(top, "switch", "-q", "main")
    _put(top, DRAFTED)
    _fx(top, "commit", "-qam", "unpushed move on main")
    _fx(top, "switch", "-q", "ahead")
    _eq(_moved_ok(top, "U-001")["moved"], {"U-001": ["main", "feat/a"]}, "a local base ahead of its remote")
    _fx(top, "switch", "-q", "main")
    _fx(top, "reset", "-q", "--hard", "origin/main")
    _fx(top, "switch", "-q", "-c", "work")
    _fx(top, "switch", "-q", "main")
    _fx(top, "merge", "-q", "--no-ff", "-m", "merge feat/a", "feat/a")
    _fx(top, "push", "-q", "origin", "main")
    _fx(top, "switch", "-q", "work")
    # work was cut before the merge, so origin/main moved U-001 after work left it: the base names it.
    _eq(_moved_ok(top, "U-001"), {"moved": {"U-001": ["origin/main"]}, "unreadable": [], "read": 0, "more": 0,
                                  "names_outside_class": 0}, "merged into origin/main")


def case_ref_name_outside_class(tmp):
    top = _repo(tmp, MINI)
    _branch_with(top, "x$(id)", DRAFTED)
    code, out, err = _moved(top, "U-001")
    _eq((code, err), (0, ""))
    _eq(_obj(out), {"moved": {}, "unreadable": [], "base": {"moved": {}, "unreadable": []}, "read": 0, "more": 0,
                    "names_outside_class": 1})
    _true("$(" not in out + err and "x$" not in out + err, "the name is printed nowhere")


def case_ref_unreadable(tmp):
    top = _repo(tmp, MINI)
    _branch_with(top, "bad-shape",
                 MINI.replace("    roles: [customer]\n", "    priority_reason: |\n      - id: U-002\n"))
    big = DRAFTED + ("# " + "x" * 1021 + "\n") * 1127
    _true(REF_CAP < len(big.encode("utf-8")) < 2 * REF_CAP, "the fixture is about 1.1 MiB")
    _branch_with(top, "big", big)
    _branch_with(top, "twice", DRAFTED.replace("threshold: 2\n", "  - id: U-001\n    status: drafted\nthreshold: 2\n"))
    _branch_with(top, "odd-status", MINI.replace("status: missing", "status: Drafted!"))
    # A committed symbolic link whose target text is itself a backlog moving the unit: git's blob for it is that
    # text, never a file, so it is unreadable and never read as the backlog.
    _fx(top, "switch", "-q", "-c", "linked")
    os.remove(os.path.join(top, BACKLOG_PATH))
    os.symlink(DRAFTED, os.path.join(top, BACKLOG_PATH))
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "a link")
    _fx(top, "switch", "-q", "main")
    res = _moved_ok(top, "U-001")
    _eq(sorted(res["unreadable"]), ["bad-shape", "big", "linked", "odd-status", "twice"])
    _eq((res["moved"], res["read"]), ({}, 5))


def case_absent_not_moved(tmp):
    top = _repo(tmp, MINI)
    _branch_with(top, "gone", None)
    _branch_with(top, "other", MINI.replace("U-001", "U-009"))
    _eq(_moved_ok(top, "U-001"), {"moved": {}, "unreadable": [], "read": 1, "more": 0, "names_outside_class": 0})


def case_twenty_cap(tmp):
    top = _repo(tmp, MINI)
    _branch_with(top, "b00", DRAFTED)
    tree = _fx(top, "rev-parse", "b00^{tree}").strip()
    main_oid = _fx(top, "rev-parse", "main").strip()
    for k in range(1, 22):
        _fx(top, "branch", "b%02d" % k, _fx(top, "commit-tree", tree, "-p", main_oid, "-m", "b%02d" % k).strip())
    res = _moved_ok(top, "U-001")
    _eq((res["read"], res["more"], len(res["moved"]["U-001"]), res["unreadable"]), (20, 2, 20, []))


def case_examined_cap(tmp):
    """70 in-class refs, none qualifying -- 35 merged into the base, 35 not merged whose backlog is the merge base's,
    newest first -- so 60 are examined, none kept."""
    top = _repo(tmp, MINI)
    main_oid = _fx(top, "rev-parse", "main").strip()
    _fx(top, "switch", "-q", "-c", "side")
    with open(os.path.join(top, "other.txt"), "w", encoding="utf-8") as fh:
        fh.write("not the backlog\n")
    _fx(top, "add", "other.txt")
    _fx(top, "commit", "-qm", "another file")
    side_oid = _fx(top, "rev-parse", "HEAD").strip()
    _fx(top, "switch", "-q", "main")
    _fx(top, "branch", "-q", "-D", "side")
    for k in range(70):
        _fx(top, "update-ref", "refs/heads/m%02d" % k, main_oid if k % 2 else side_oid)
    _eq(_moved_ok(top, "U-001"), {"moved": {}, "unreadable": [], "read": 0, "more": 10, "names_outside_class": 0})


def case_no_base(tmp):
    top = _repo(tmp, MINI, branch="trunk")
    code, out, err = _moved(top, "U-001", base="main")
    _refused(code, out, err, WHY_NO_BASE)


def case_moved_working_refused(tmp):
    """moved compares against the working backlog, so one out of shape, or one not holding an --id once, stops it."""
    top = _repo(tmp, MINI)
    _put(top, MINI.replace("    roles: [customer]\n", "    roles: |\n"))
    code, out, err = _moved(top, "U-001")
    _refused(code, out, err, WHY_WORKING_SHAPE)
    _put(top, MINI)
    code, out, err = _moved(top, "U-001", "U-404")
    _refused(code, out, err, WHY_WORKING_ID)


# ---- edit ----

def case_edit_two_keys(tmp):
    """status and a null page_path changed, every other byte equal, CRLF kept, the diff inside the entry."""
    sample = _bf_sample().replace("docs/guides/place-an-order.md", "null").replace("\n", "\r\n")
    top = _repo(tmp, sample)
    before = _get(top)
    code, out, err = _edit(top, "U-001", "drafted", "docs/guides/new-page.md")
    _eq((code, err), (0, ""), "edit")
    res = _obj(out)
    old = before.split(b"\n")
    st = next(k for k, ln in enumerate(old) if ln.startswith(b"    status: missing"))
    pp = next(k for k, ln in enumerate(old) if ln.startswith(b"    page_path: null"))
    want = list(old)
    want[st] = old[st].replace(b"status: missing", b"status: drafted", 1)
    want[pp] = old[pp].replace(b"page_path: null", b"page_path: docs/guides/new-page.md", 1)
    _true(want[st].endswith(b"\r") and want[pp].endswith(b"\r") and b"#" in want[pp], "CRLF and the comment kept")
    _eq(_get(top).split(b"\n"), want, "every other byte")
    first = old.index(b"  - id: U-001\r") + 1
    last = next(k for k, ln in enumerate(old) if ln.startswith(b"tutorial_candidates:"))
    _eq(res, {"first": first, "last": last, "changed": [st + 1, pp + 1]})
    _eq(_fx(top, "diff", "--numstat"), "2\t2\t%s\n" % BACKLOG_PATH, "git's own count")


def case_edit_tilde_null(tmp):
    for name, line in (("tilde", "    page_path: ~\n"), ("empty", "    page_path:\n")):
        top = _repo(tmp, MINI.replace("    page_path: null\n", line), name)
        code, out, err = _edit(top, "U-001", "drafted", "docs/a.md")
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), {"first": 3, "last": 8, "changed": [6, 7]}, name)
        _eq(_get(top), DRAFTED.replace("    page_path: null\n", "    page_path: docs/a.md\n").encode("utf-8"), name)


def case_edit_page_path_set(tmp):
    data = MINI.replace("page_path: null", "page_path: docs/old.md")
    top = _repo(tmp, data)
    code, out, err = _edit(top, "U-001", "drafted", "docs/new.md")
    _eq((code, err), (3, ""))
    _eq(_obj(out), {"refused": "page-path-set", "line": 7, "reason": None})
    _eq(_get(top), data.encode("utf-8"), "untouched")


def case_edit_page_path_same(tmp):
    data = MINI.replace("page_path: null", "page_path: docs/a.md")
    top = _repo(tmp, data)
    code, out, err = _edit(top, "U-001", "drafted", "docs/a.md")
    _eq((code, err), (0, ""))
    _eq(_obj(out), {"first": 3, "last": 8, "changed": [6]})
    _eq(_get(top), data.replace("status: missing", "status: drafted").encode("utf-8"))


def case_edit_no_page_path_key(tmp):
    data = MINI.replace("    page_path: null\n", "")
    top = _repo(tmp, data)
    code, out, err = _edit(top, "U-001", "drafted", "docs/a.md")
    _eq((code, err), (3, ""))
    _eq(_obj(out), {"refused": "no-page-path", "line": 3, "reason": None})
    _eq(_get(top), data.encode("utf-8"), "untouched")


def case_edit_refused_content(tmp):
    """Out of shape, an id no entry holds, an id two entries hold: exit 3 each, the file byte-equal."""
    two = MINI.replace("threshold: 2\n", "  - id: U-001\n    status: drafted\nthreshold: 2\n")
    for name, data, uid, want in (
            ("shape", MINI.replace("    roles: [customer]\n", "    roles: >\n"), "U-001",
             {"refused": "shape", "line": 5, "reason": "block-scalar"}),
            ("absent", MINI, "U-404", {"refused": "id-absent", "line": None, "reason": None}),
            ("twice", two, "U-001", {"refused": "id-twice", "line": None, "reason": None})):
        top = _repo(tmp, data, name)
        code, out, err = _edit(top, uid, "drafted")
        _eq((code, err), (3, ""), name)
        _eq(_obj(out), want, name)
        _eq(_get(top), data.encode("utf-8"), name + " untouched")


def _with(name, wrapper, thunk):
    """thunk() with this module's global `name` replaced by `wrapper`; the original comes back however it ends."""
    real = globals()[name]
    globals()[name] = wrapper
    try:
        return thunk()
    finally:
        globals()[name] = real


def case_edit_changed_while_reading(tmp):
    """Another writer changes the backlog after the edit read it: the last look before the rename sees it, so the
    edit is refused, exit 3, the other writer's bytes stand and no new file is left beside them."""
    top = _repo(tmp, MINI)
    theirs = MINI.replace("threshold: 2\n", "threshold: 3\n").encode("utf-8")
    calls = []
    real = _read_backlog

    def racing(path):
        got = real(path)
        if not calls:
            _put(top, theirs)
        calls.append(path)
        return got
    code, out, err = _with("_read_backlog", racing, lambda: _edit(top, "U-001", "drafted"))
    _eq((code, err), (3, ""))
    _eq(_obj(out), {"refused": "changed-while-reading", "line": None, "reason": None})
    _eq(_get(top), theirs, "the other writer's change stands")
    _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR))), [BACKLOG_NAME], "no new file left")


def case_edit_changed_after_write(tmp):
    """Another writer replaces the backlog after the edit's rename: the read-back finds bytes it did not write, so the
    edit stops, exit 2, and writes nothing back, which would lose that writer's change too."""
    top = _repo(tmp, MINI)
    theirs = MINI.replace("threshold: 2\n", "threshold: 3\n").encode("utf-8")
    calls = []
    real = _read_backlog

    def racing(path):
        if len(calls) == 1:  # the read-back after the write
            _put(top, theirs)
        calls.append(path)
        return real(path)
    code, out, err = _with("_read_backlog", racing, lambda: _edit(top, "U-001", "drafted"))
    _refused(code, out, err, WHY_RACED)
    _eq(_get(top), theirs, "not undone over the other writer")


def case_edit_undo_blocked(tmp):
    """The diff calls for an undo, but another writer changed the backlog after the edit's read-back: the undo's last
    look sees bytes the edit did not write, so nothing is written back, exit 2 with the blocked undo's own text -- leave
    the backlog, compare it -- and that writer's bytes stand. Where the undo lands and another writer then replaces it,
    the undo's read-back says so, exit 2 with the read-back's text, and those bytes stand too."""
    dirty = MINI.replace("schema_version: 1\n", "schema_version: 1  # touched\n")
    theirs = MINI.replace("threshold: 2\n", "threshold: 3\n").encode("utf-8")
    top = _repo(tmp, MINI, "blocked")
    _put(top, dirty)
    real_git = _git

    def racing_git(path, *args):
        got = real_git(path, *args)
        if args[:1] == ("diff",):
            _put(top, theirs)
        return got
    code, out, err = _with("_git", racing_git, lambda: _edit(top, "U-001", "drafted"))
    _refused(code, out, err, WHY_UNDO_BLOCKED)
    _eq(_get(top), theirs, "the other writer's bytes, as that writer left them")
    top = _repo(tmp, MINI, "landed")
    _put(top, dirty)
    real_read, calls = _read_backlog, []

    def racing_read(path):
        if len(calls) == 2:  # the undo's read-back: its rename has landed, and another writer replaces it now
            _put(top, theirs)
        calls.append(path)
        return real_read(path)
    code, out, err = _with("_read_backlog", racing_read, lambda: _edit(top, "U-001", "drafted"))
    _refused(code, out, err, WHY_RACED)
    _eq(_get(top), theirs, "the other writer's bytes, as that writer left them")


def _undo_write_fails(before=None):
    """A stand-in for _write_backlog whose second call -- the undo's -- runs the real function with no entropy for its
    new file's name, so it raises OSError before its last look at the backlog; `before` runs first, as another actor."""
    real, calls = _write_backlog, []

    def failing(*args):
        calls.append(args)
        if len(calls) != 2:
            return real(*args)
        if before is not None:
            before()

        def no_entropy(k):
            raise OSError("no space left on device")
        saved = os.urandom
        os.urandom = no_entropy
        try:
            return real(*args)
        finally:
            os.urandom = saved
    return failing


def case_edit_undo_failed(tmp):
    """The diff calls for an undo and the undo's own write fails before its last look, over a backlog that, read
    again, holds the edit: exit 2 with WHY_UNDO, the one text that has the caller restore from its copy. The
    docstring's caller rule quotes that line whole, finish-and-handoff's section 6.4 quotes it byte for byte (a caller
    matches the line whole against that copy), no other text after a write says to restore, and the one function
    that names WHY_UNDO is the one that reads the backlog first."""
    dirty = MINI.replace("schema_version: 1\n", "schema_version: 1  # touched\n")
    top = _repo(tmp, MINI)
    _put(top, dirty)
    code, out, err = _with("_write_backlog", _undo_write_fails(), lambda: _edit(top, "U-001", "drafted"))
    _refused(code, out, err, WHY_UNDO)
    _eq(_get(top), dirty.replace("status: missing", "status: drafted").encode("utf-8"), "the edit, still in place")
    doc = " ".join(__doc__.split())
    _true(" ".join(("backlog-lines: not run (%s)" % WHY_UNDO).split()) in doc, "the caller rule quotes WHY_UNDO whole")
    with open(FH_PATH, encoding="utf-8") as fh:
        _true(("`backlog-lines: not run (%s)`" % WHY_UNDO) in fh.read(),
              "finish-and-handoff section 6.4 quotes WHY_UNDO's line byte for byte")
    _true("restore" in WHY_UNDO and "restore" not in WHY_RACED and "restore" not in WHY_UNDO_BLOCKED,
          "only WHY_UNDO says to restore")
    import ast
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        src = fh.read()
    code = src[:src.index("# ==== selftest ====")]
    tree = ast.parse(code)
    users = sorted({f.name for f in ast.walk(tree) if isinstance(f, ast.FunctionDef)
                    for node in ast.walk(f) if isinstance(node, ast.Name) and node.id == "WHY_UNDO"})
    _eq(users, ["_undo_failed"], "the functions that name WHY_UNDO")
    # The whole module, not only its functions: a module-level alias of WHY_UNDO is a use outside _undo_failed.
    inside = {id(n) for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) and f.name == "_undo_failed"
              for n in ast.walk(f)}
    outside = [type(n.ctx).__name__ for n in ast.walk(tree)
               if isinstance(n, ast.Name) and n.id == "WHY_UNDO" and id(n) not in inside]
    _eq(outside, ["Store"], "outside _undo_failed, WHY_UNDO is only assigned, once")
    _true("'WHY_UNDO'" not in code and '"WHY_UNDO"' not in code, "no code names WHY_UNDO by string")


def case_marker_phrase_pinned(tmp):
    """The backlog runs read the page-level marker out of evidence-contract section 3 by one phrase, in
    backlog-run.md's two programs -- section 10.1's read and section 10.2's test, which /docs-write runs at its Phase 0
    and at its Phase 9, and /docs-verify at its Phase 0 and its Phases 1 and 4 -- and in docs-verify.md's one program
    of its own, the marker program that removes it at its Phase 6 and tests for it at its Phase 10. The phrase stands
    in that section directly before the marker, once, and in each of the three programs, so a reword of either side
    turns the build red, not a run after its review; docs-write.md and docs-capture.md, which writes no page, hold no
    program of their own that searches by it."""
    with open(os.path.join(HERE, os.pardir, "references", "docs-audit", "evidence-contract.md"), encoding="utf-8") as fh:
        ec = fh.read()
    sec = ec[ec.index("\n## 3. "):ec.index("\n## 4. ")]
    _eq(sec.count(EC_MARKER_PHRASE + "`[NEEDS CLARIFICATION: "), 1,
        "evidence-contract section 3 gives the marker directly after the phrase, once")
    _eq(ec.count(EC_MARKER_PHRASE), 1, "the phrase stands nowhere else in evidence-contract")
    with open(BR_PATH, encoding="utf-8") as fh:
        br = fh.read()
    _eq(br.count('r"' + EC_MARKER_PHRASE + '`(\\[NEEDS CLARIFICATION: [^`]*\\])`"'), 2,
        "backlog-run's section 10.1 and 10.2 programs search by the phrase, byte for byte")
    _eq(br.count("character for character: `("), 2, "no program of backlog-run searches by another phrase")
    with open(DW_PATH, encoding="utf-8") as fh:
        dw = fh.read()
    _eq(dw.count("character for character: `("), 0, "docs-write holds no program of its own that searches by it")
    with open(DV_PATH, encoding="utf-8") as fh:
        dv = fh.read()
    _eq(dv.count('r"' + EC_MARKER_PHRASE + '`(\\[NEEDS CLARIFICATION: [^`]*\\])`"'), 1,
        "docs-verify's marker program searches by the phrase, byte for byte")
    _eq(dv.count("character for character: `("), 1, "docs-verify holds that one program searching by it, and no other")
    with open(DC_PATH, encoding="utf-8") as fh:
        dc = fh.read()
    _eq(dc.count(EC_MARKER_PHRASE), 0, "docs-capture holds no program of its own that searches by it")
    _eq(dc.count("character for character: `("), 0, "nor one searching by another phrase")


def case_edit_undo_failed_over_another_writer(tmp):
    """The review's reproduction: another writer replaces the backlog after the edit's read-back, and the undo's own
    write fails before its last look. The read that follows finds that writer's bytes, so the exit 2 is the blocked
    undo's -- leave the backlog -- never WHY_UNDO's restore, and those bytes stand."""
    dirty = MINI.replace("schema_version: 1\n", "schema_version: 1  # touched\n")
    theirs = MINI.replace("threshold: 2\n", "threshold: 3\n").encode("utf-8")
    top = _repo(tmp, MINI)
    _put(top, dirty)
    real_git = _git

    def racing_git(path, *args):
        got = real_git(path, *args)
        if args[:1] == ("diff",):
            _put(top, theirs)
        return got
    code, out, err = _with("_git", racing_git, lambda: _with(
        "_write_backlog", _undo_write_fails(), lambda: _edit(top, "U-001", "drafted")))
    _refused(code, out, err, WHY_UNDO_BLOCKED)
    _eq(_get(top), theirs, "the other writer's bytes, as that writer left them")


def case_edit_undo_failed_unreadable(tmp):
    """The undo's own write fails and the backlog cannot then be read -- another actor has put a symbolic link in its
    place -- so the exit 2 is the failed read's, WHY_RACED: leave the backlog and compare, never restore."""
    dirty = MINI.replace("schema_version: 1\n", "schema_version: 1  # touched\n")
    top = _repo(tmp, MINI)
    _put(top, dirty)
    elsewhere = os.path.join(tmp, "elsewhere.yml")
    path = os.path.join(top, BACKLOG_DIR, BACKLOG_NAME)

    def swap_in_a_link():
        with open(elsewhere, "wb") as fh:
            fh.write(MINI.encode("utf-8"))
        os.remove(path)
        os.symlink(elsewhere, path)
    code, out, err = _with("_write_backlog", _undo_write_fails(swap_in_a_link), lambda: _edit(top, "U-001", "drafted"))
    _refused(code, out, err, WHY_RACED)
    _true(os.path.islink(path), "the link is left where it is")
    with open(elsewhere, "rb") as fh:
        _eq(fh.read(), MINI.encode("utf-8"), "the link's target, untouched")


def case_edit_noop(tmp):
    """The unit already holds the values asked for: exit 0, changed empty, nothing written -- the same bytes, inode
    and mtime."""
    data = DRAFTED.replace("page_path: null", "page_path: docs/a.md")
    top = _repo(tmp, data)
    path = os.path.join(top, BACKLOG_DIR, BACKLOG_NAME)
    before = os.stat(path)
    for page_path in (None, "docs/a.md"):
        code, out, err = _edit(top, "U-001", "drafted", page_path)
        _eq((code, err), (0, ""), "no-op %r" % page_path)
        _eq(_obj(out), {"first": 3, "last": 8, "changed": []}, "no-op %r" % page_path)
        _eq(_IO["writes"], 0, "nothing written")
    after = os.stat(path)
    _eq((after.st_ino, after.st_mtime_ns), (before.st_ino, before.st_mtime_ns), "inode and mtime")
    _eq(_get(top), data.encode("utf-8"), "bytes")


def case_edit_not_a_repository(tmp):
    top = os.path.join(tmp, "top")
    _put(top, MINI)
    code, out, err = _edit(top, "U-001", "drafted")
    _refused(code, out, err, WHY_NOT_TOP)
    _eq(_get(top), MINI.encode("utf-8"), "untouched")


def case_edit_undo(tmp):
    """A backlog already dirty on another line: the diff holds a hunk the edit did not make, so the edit is undone."""
    top = _repo(tmp, MINI)
    dirty = MINI.replace("schema_version: 1\n", "schema_version: 1  # touched\n").encode("utf-8")
    _put(top, dirty)
    code, out, err = _edit(top, "U-001", "drafted")
    _eq((code, err), (4, ""))
    _eq(_obj(out), {"undone": "hunk-outside", "first": 3, "last": 8, "changed": [6]})
    _eq(_get(top), dirty, "byte-equal to what it read")


def case_bad_args(tmp):
    """Every argument outside its class: exit 2, the flag named, nothing read, run or written."""
    top = _repo(tmp, MINI)
    stamp = os.stat(os.path.join(top, BACKLOG_DIR, BACKLOG_NAME)).st_mtime_ns
    for argv, why in (
            (["moved", "--repo", top, "--base", "a;b", "--id", "U-001"], WHY_BASE),
            (["moved", "--repo", top, "--base", "-x", "--id", "U-001"], WHY_USAGE),
            (["moved", "--repo", top, "--base", "main", "--id", "../x"], WHY_ID),
            (["edit", "--repo", top, "--id", "../x", "--status", "drafted"], WHY_ID),
            (["edit", "--repo", top, "--id", "U-001\n", "--status", "drafted"], WHY_ID),
            (["edit", "--repo", top, "--id", "U-001", "--status", "Drafted!"], WHY_STATUS),
            (["edit", "--repo", top, "--id", "U-001", "--status", "null"], WHY_STATUS),
            (["edit", "--repo", top, "--id", "U-001", "--status", "drafted", "--page-path", "a/../b.md"],
             WHY_PAGE_PATH),
            (["edit", "--repo", top, "--id", "U-001", "--status", "drafted", "--page-path", "/abs.md"],
             WHY_PAGE_PATH),
            (["edit", "--repo", top, "--id", "U-001", "--status", "drafted", "--page-path", "a//b.md"],
             WHY_PAGE_PATH),
            (["edit", "--repo", top, "--id", "U-001", "--id", "U-002", "--status", "drafted"], WHY_USAGE),
            (["check", "--repo=" + top], WHY_USAGE),
            (["check", "--repo", top, "--repo", top], WHY_USAGE),
            (["check"], WHY_USAGE)):
        code, out, err = _call(argv)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (argv[1:],))
    _eq(_get(top), MINI.encode("utf-8"), "untouched")
    _eq(os.stat(os.path.join(top, BACKLOG_DIR, BACKLOG_NAME)).st_mtime_ns, stamp, "not rewritten")


# ---- moved --own-moves ----

def _units(*pairs):
    """A backlog in shape holding one entry per (id, status), in order."""
    return ("schema_version: 1\nunits:\n"
            + "".join("  - id: %s\n    status: %s\n    page_path: null\n    blocked_by: []\n" % p for p in pairs)
            + "threshold: 2\n")


def _open_draft_repo(tmp, name="top"):
    """C1's repository. main holds U-001 drafted, U-002 missing, U-003 drafted. docs/w-u-002 was cut while U-001 was
    still missing on main and moved U-002 to drafted; docs/v-u-003 was cut after and moved U-003 to verified."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing"), ("U-003", "drafted")), name)
    _branch_with(top, "docs/w-u-002", _units(("U-001", "missing"), ("U-002", "drafted"), ("U-003", "drafted")))
    _put(top, _units(("U-001", "drafted"), ("U-002", "missing"), ("U-003", "drafted")))
    _fx(top, "commit", "-qam", "U-001 drafted on main")
    _branch_with(top, "docs/v-u-003", _units(("U-001", "drafted"), ("U-002", "missing"), ("U-003", "verified")))
    return top


def _moved_json(moved, unreadable=(), read=0, outside=0):
    return {"moved": moved, "unreadable": list(unreadable), "read": read, "more": 0, "names_outside_class": outside}


def case_own_moves_open_draft_branch(tmp):
    """C1: an open draft branch cut before U-001 was drafted on main still holds it as missing. Without --own-moves
    that branch moves U-001; with the flag a ref moves a unit only where it changed the unit's status itself."""
    top = _open_draft_repo(tmp)
    _eq(_moved_ok(top, "U-001", "U-003"),
        _moved_json({"U-001": ["docs/w-u-002"], "U-003": ["docs/v-u-003"]}, read=2), "without the flag")
    _eq(_moved_ok(top, "U-001", "U-003", own_moves=True), _moved_json({"U-003": ["docs/v-u-003"]}, read=2),
        "with it")
    _eq(_moved_ok(top, "U-002", own_moves=True), _moved_json({"U-002": ["docs/w-u-002"]}, read=2),
        "the open branch's own move still counts")


def case_own_moves_real_move(tmp):
    """A branch that moved U-001 itself is moved, flag or not -- where its merge base held the unit at the base's
    status, where the merge base had no backlog, and where its backlog had no entry for the unit."""
    for name, at_base in (("real", DRAFTED), ("no-backlog", None), ("no-entry", DRAFTED.replace("U-001", "U-009"))):
        top = os.path.join(tmp, name)
        os.makedirs(top)
        _fx(top, "init", "-q", "-b", "main")
        if at_base is None:
            with open(os.path.join(top, "README"), "w", encoding="utf-8") as fh:
                fh.write("no backlog yet\n")
        else:
            _put(top, at_base)
        _fx(top, "add", "-A")
        _fx(top, "commit", "-qm", "the merge base")
        _branch_with(top, "docs/v-u-001", DRAFTED.replace("status: drafted", "status: verified"))
        _put(top, DRAFTED)
        with open(os.path.join(top, "NEXT"), "w", encoding="utf-8") as fh:
            fh.write("main moves on\n")
        _fx(top, "add", "-A")
        _fx(top, "commit", "-qm", "main moves on")
        want = _moved_json({"U-001": ["docs/v-u-001"]}, read=1)
        _eq(_moved_ok(top, "U-001"), want, name + " without the flag")
        _eq(_moved_ok(top, "U-001", own_moves=True), want, name + " with it")


def case_own_moves_no_merge_base(tmp):
    """An orphan branch shares no merge base with the base: it is compared as without the flag, and moved."""
    top = _repo(tmp, MINI)
    _fx(top, "switch", "-q", "--orphan", "orphan")
    _put(top, DRAFTED)
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "an unrelated history")
    _fx(top, "switch", "-q", "main")
    want = _moved_json({"U-001": ["orphan"]}, read=1)
    _eq(_moved_ok(top, "U-001"), want, "without the flag")
    _eq(_moved_ok(top, "U-001", own_moves=True), want, "with it")


def case_own_moves_merge_base_unreadable(tmp):
    """With --own-moves the merge base's backlog is read by object id within the ref's own limits. Out of shape (the
    flow tokenizer's `?` rule), over 1 MiB, a symbolic link, holding the id twice, or giving it a status outside the
    class, it makes the ref unreadable, and read counts it. Without the flag that merge base is never read, and the
    same ref is moved."""
    big = MINI + ("# " + "x" * 1021 + "\n") * 1127
    _true(REF_CAP < len(big.encode("utf-8")) < 2 * REF_CAP, "the fixture is about 1.1 MiB")
    for name, at_base in (("shape", MINI.replace("    roles: [customer]\n", "    roles: [a?', [' ]\n")),
                          ("big", big),
                          ("linked", None),
                          ("twice",
                           MINI.replace("threshold: 2\n", "  - id: U-001\n    status: missing\nthreshold: 2\n")),
                          ("odd-status", MINI.replace("status: missing", "status: Missing!"))):
        top = os.path.join(tmp, name)
        path = os.path.join(top, BACKLOG_PATH)
        os.makedirs(os.path.join(top, BACKLOG_DIR))
        _fx(top, "init", "-q", "-b", "main")
        if at_base is None:  # a committed link, whose blob is its target's text, never a file
            os.symlink(MINI, path)
        else:
            _put(top, at_base)
        _fx(top, "add", "-A")
        _fx(top, "commit", "-qm", "the merge base")
        _fx(top, "switch", "-q", "-c", "docs/w-u-001")
        os.remove(path)
        _put(top, DRAFTED)
        _fx(top, "add", "-A")
        _fx(top, "commit", "-qm", "U-001 drafted on a branch")
        _fx(top, "switch", "-q", "main")
        os.remove(path)
        _put(top, MINI)
        _fx(top, "add", "-A")
        _fx(top, "commit", "-qm", "main moves on")
        _eq(_moved_ok(top, "U-001", own_moves=True), _moved_json({}, unreadable=["docs/w-u-001"], read=1),
            name + " with the flag")
        _eq(_moved_ok(top, "U-001"), _moved_json({"U-001": ["docs/w-u-001"]}, read=1), name + " without it")


def case_own_moves_unchanged_without_flag(tmp):
    """Without --own-moves, moved prints what it printed before the flag existed, byte for byte, with the `base` member
    B48 added: every key, a moved unit, an unreadable ref and a name outside the class, pinned to a literal."""
    top = _open_draft_repo(tmp)
    _branch_with(top, "bad-shape", DRAFTED.replace("    roles: [customer]\n", "    roles: |\n"))
    _branch_with(top, "x$(id)", DRAFTED)
    code, out, err = _moved(top, "U-001", "U-003")
    _eq((code, err), (0, ""), "exit and stderr")
    _eq(out, '{\n'
             '  "moved": {\n'
             '    "U-001": [\n'
             '      "docs/w-u-002"\n'
             '    ],\n'
             '    "U-003": [\n'
             '      "docs/v-u-003"\n'
             '    ]\n'
             '  },\n'
             '  "unreadable": [\n'
             '    "bad-shape"\n'
             '  ],\n'
             '  "base": {\n'
             '    "moved": {},\n'
             '    "unreadable": []\n'
             '  },\n'
             '  "read": 3,\n'
             '  "more": 0,\n'
             '  "names_outside_class": 1\n'
             '}\n', "stdout, byte for byte")


def _note(top, text, date=None):
    """A commit on the branch HEAD is on that changes a file other than the backlog."""
    with open(os.path.join(top, "NOTES"), "a", encoding="utf-8") as fh:
        fh.write(text + "\n")
    _fx(top, "add", "-A", date=date)
    _fx(top, "commit", "-qm", text, date=date)


def case_base_merge_commit(tmp):
    """M1: `stale` is cut, then docs/w-u-001 drafts U-001 and main merges it by a merge commit, so that branch is merged
    and examined no more. Standing on stale, the base moved U-001 after stale left it: the base names it."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")))
    _fx(top, "branch", "stale")
    _branch_with(top, "docs/w-u-001", _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(top, "merge", "-q", "--no-ff", "-m", "merge docs/w-u-001", "docs/w-u-001")
    _fx(top, "switch", "-q", "stale")
    _eq(_moved_ok(top, "U-001", "U-002"), _moved_json({"U-001": ["main"]}), "flag or not")
    _eq(_moved_ok(top, "U-001", "U-002", own_moves=True), _moved_json({"U-001": ["main"]}), "with --own-moves")


def case_base_squash_branch_deleted(tmp):
    """M3: as M1, merged by a squash and the drafting branch deleted, so no other ref holds the move: the base names
    U-001, the one ref that does."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")))
    _fx(top, "branch", "stale")
    _branch_with(top, "docs/w-u-001", _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(top, "merge", "-q", "--squash", "docs/w-u-001")
    _fx(top, "commit", "-qm", "squash docs/w-u-001")
    _fx(top, "branch", "-q", "-D", "docs/w-u-001")
    _fx(top, "switch", "-q", "stale")
    _eq(_moved_ok(top, "U-001", "U-002"), _moved_json({"U-001": ["main"]}))


def case_base_own_draft_not_moved(tmp):
    """M7: the branch HEAD is on drafted U-001 itself, unmerged; the base's status differs from the working one but is
    its status at the merge base, so the base moved nothing: a command verifying that branch's own draft takes it."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")))
    _fx(top, "switch", "-q", "-c", "docs/docs-write-u-001")
    _put(top, _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(top, "commit", "-qam", "docs: draft U-001")
    _eq(_moved_ok(top, "U-001", own_moves=True), _moved_json({}), "with --own-moves")
    _eq(_moved_ok(top, "U-001"), _moved_json({}), "without it")


def case_base_reset_on_branch_not_moved(tmp):
    """M8: main holds U-001 drafted; a branch cut from it moves U-001 back to missing by hand, to redraft it. The base
    has not moved U-001 since the branch left it, so it names nothing."""
    top = _repo(tmp, _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(top, "switch", "-q", "-c", "redo-u-001")
    _put(top, _units(("U-001", "missing"), ("U-002", "missing")))
    _fx(top, "commit", "-qam", "U-001 back to missing, to redraft")
    _eq(_moved_ok(top, "U-001", "U-002"), _moved_json({}))


def case_base_criss_cross_every_merge_base(tmp):
    """R5b: main and w merge each other crosswise, so they share two merge bases -- M1, where main drafted U-001, and
    W1, a commit of w's dated after it, which `git merge-base` alone picks. w then resets U-001 to missing. The base
    holds U-001 at M1's status, so it has not moved it since w took M1: read at every merge base, it names nothing."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")))
    _put(top, _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(top, "add", "-A", date=1700000100)
    _fx(top, "commit", "-qm", "M1: U-001 drafted on main", date=1700000100)
    m1 = _fx(top, "rev-parse", "HEAD").strip()
    _fx(top, "switch", "-q", "-c", "w", "HEAD~1")
    _note(top, "W1, dated after M1", date=1700000200)
    w1 = _fx(top, "rev-parse", "HEAD").strip()
    _fx(top, "switch", "-q", "main")
    _fx(top, "merge", "-q", "--no-ff", "-m", "M2: merge W1", w1, date=1700000300)
    _fx(top, "switch", "-q", "w")
    _fx(top, "merge", "-q", "--no-ff", "-m", "W2: merge M1", m1, date=1700000400)
    _put(top, _units(("U-001", "missing"), ("U-002", "missing")))
    _fx(top, "add", "-A", date=1700000500)
    _fx(top, "commit", "-qm", "W3: U-001 reset to missing, to redraft", date=1700000500)
    _eq(sorted(_fx(top, "merge-base", "--all", "HEAD", "main").split()), sorted([m1, w1]), "two merge bases")
    _eq(_fx(top, "merge-base", "HEAD", "main").strip(), w1, "the one `git merge-base` alone picks")
    _eq(_moved_ok(top, "U-001"), _moved_json({}))


def case_base_shallow_unknown(tmp):
    """R6: a depth-1 clone holds no merge base of its branches with origin/main. Where the base's status differs from
    the working one, whether the base moved the unit cannot be told: the base is unreadable and names nothing -- for
    the branch's own draft (U-002), and for a unit origin/main did draft (U-001) alike."""
    seed = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")), "seed")
    _fx(seed, "branch", "redo")
    _put(seed, _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(seed, "commit", "-qam", "U-001 drafted on main")
    _fx(seed, "switch", "-q", "redo")
    _put(seed, _units(("U-001", "missing"), ("U-002", "drafted")))
    _fx(seed, "commit", "-qam", "redo drafts U-002")
    _fx(seed, "switch", "-q", "main")
    _note(seed, "main moves on")
    top = os.path.join(tmp, "top")
    _fx(tmp, "-c", "protocol.file.allow=always", "clone", "-q", "--depth", "1", "--no-single-branch",
        "file://" + seed, top)
    _fx(top, "switch", "-q", "redo")
    for ids, own in ((("U-002",), True), (("U-001",), False)):
        res = _moved_ok(top, *ids, own_moves=own)
        _eq((res["moved"], res["unreadable"]), ({}, ["origin/main"]), "%s" % (ids,))


def case_base_orphan_unknown(tmp):
    """R7: an orphan branch shares no history with the base, so no merge base tells whether the base moved a unit
    whose statuses differ: the base is unreadable and names nothing."""
    top = _repo(tmp, _units(("U-001", "missing"), ("U-002", "missing")))
    _fx(top, "switch", "-q", "--orphan", "w")
    _put(top, _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "w's own backlog")
    _eq(_moved_ok(top, "U-001", own_moves=True), _moved_json({}, unreadable=["main"]))


def case_base_fork_backlog_unreadable(tmp):
    """R10: the merge base's backlog holds U-001 twice, so its status there cannot be read: the base is unreadable and
    names nothing, never falling back to comparing the base with the working backlog alone."""
    top = _repo(tmp, _units(("U-001", "drafted"), ("U-002", "missing")))
    _put(top, _units(("U-001", "drafted"), ("U-002", "missing")).replace(
        "threshold: 2\n", "  - id: U-001\n    status: drafted\nthreshold: 2\n"))
    _fx(top, "commit", "-qam", "U-001 twice at the fork")
    _fx(top, "switch", "-q", "-c", "w")
    _put(top, _units(("U-001", "missing"), ("U-002", "missing")))
    _fx(top, "commit", "-qam", "w repairs the backlog, U-001 missing")
    _fx(top, "switch", "-q", "main")
    _put(top, _units(("U-001", "drafted"), ("U-002", "missing")))
    _fx(top, "commit", "-qam", "main repairs it, U-001 drafted")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_ok(top, "U-001"), _moved_json({}, unreadable=["main"]))


THREE = (("U-001", "missing"), ("U-002", "missing"), ("U-003", "missing"))


def _cloned(tmp, data):
    """A clone at <tmp>/top of a bare origin whose one commit holds the backlog `data`, and a second clone at
    <tmp>/other, which moves origin/main without touching top's local main."""
    seed = _repo(tmp, data, "seed")
    up = os.path.join(tmp, "up.git")
    _fx(tmp, "clone", "-q", "--bare", seed, up)
    top, other = os.path.join(tmp, "top"), os.path.join(tmp, "other")
    _fx(tmp, "clone", "-q", up, top)
    _fx(tmp, "clone", "-q", up, other)
    return top, other


def _commit_units(top, message, *pairs):
    """A commit on the branch HEAD is on that sets the backlog to one entry per (id, status)."""
    _put(top, _units(*pairs))
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", message)


def case_local_base_unpushed_move(tmp):
    """L1: w is cut, then the local main drafts U-001 and is not pushed, so origin/main lacks the move. origin/main
    moved nothing since w left it; the local main moved U-001: it is named, after the base, by its local name."""
    top, _ = _cloned(tmp, _units(*THREE))
    _fx(top, "branch", "w")
    _commit_units(top, "U-001 drafted on the local main, unpushed", ("U-001", "drafted"), *THREE[1:])
    _fx(top, "switch", "-q", "w")
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({"U-001": ["main"]}))
    _eq(_moved_ok(top, "U-001", own_moves=True), _moved_json({"U-001": ["main"]}), "--own-moves reads it alike")


def case_local_base_diverged(tmp):
    """L3: the local main drafts U-002, unpushed; origin/main drafts U-001 after w was cut. Each names the move it
    holds, origin/main first."""
    top, other = _cloned(tmp, _units(*THREE))
    _fx(top, "branch", "w")
    _commit_units(top, "U-002 drafted on the local main", THREE[0], ("U-002", "drafted"), THREE[2])
    _commit_units(other, "U-001 drafted on origin", ("U-001", "drafted"), *THREE[1:])
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({"U-001": ["origin/main"], "U-002": ["main"]}))


def case_local_base_behind_not_read(tmp):
    """L2c: w is cut; the local main takes origin/main's draft of U-001, and origin/main then resets U-001 to missing
    by hand. A local main that is an ancestor of origin/main holds no move origin/main lacks, so it is not read --
    read, it would name U-001, which origin/main holds as missing."""
    top, other = _cloned(tmp, _units(*THREE))
    _fx(top, "branch", "w")
    _commit_units(other, "U-001 drafted on origin", ("U-001", "drafted"), *THREE[1:])
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "pull", "-q", "--ff-only", "origin", "main")
    _commit_units(other, "U-001 reset to missing by hand", *THREE)
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({}))


def case_local_base_holds_working_branch(tmp):
    """L5: w drafts U-003 and the local main merges w, unpushed. The move is w's own, at its merge base with the local
    main, so nothing is named. Then the local main drafts U-001 too: that move, made after it took w, is named."""
    top, _ = _cloned(tmp, _units(*THREE))
    _fx(top, "switch", "-q", "-c", "w")
    _commit_units(top, "w drafts U-003", THREE[0], THREE[1], ("U-003", "drafted"))
    _fx(top, "switch", "-q", "main")
    _fx(top, "merge", "-q", "--no-ff", "-m", "merge w on the local main", "w")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({}), "w's own draft")
    _fx(top, "switch", "-q", "main")
    _commit_units(top, "U-001 drafted on the local main", ("U-001", "drafted"), THREE[1], ("U-003", "drafted"))
    _fx(top, "switch", "-q", "w")
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({"U-001": ["main"]}), "a move made after it took w")


def case_local_base_same_draft_on_origin(tmp):
    """L9: the local main and origin/main each merge the branch that drafts U-001, and origin/main then resets U-001 to
    missing by hand; w is cut from origin/main after. w's merge base with the local main holds the draft, so the local
    main has not moved U-001 since w left it."""
    top, other = _cloned(tmp, _units(*THREE))
    _fx(top, "switch", "-q", "-c", "docs/w-u-001")
    _commit_units(top, "draft U-001", ("U-001", "drafted"), *THREE[1:])
    _fx(top, "push", "-q", "origin", "docs/w-u-001")
    _fx(top, "switch", "-q", "main")
    _fx(top, "merge", "-q", "--no-ff", "-m", "merge docs/w-u-001 on the local main", "docs/w-u-001")
    _fx(other, "fetch", "-q", "origin")
    _fx(other, "merge", "-q", "--no-ff", "-m", "merge docs/w-u-001 on origin", "origin/docs/w-u-001")
    _commit_units(other, "U-001 reset to missing by hand", *THREE)
    _fx(other, "push", "-q", "origin", "main")
    _fx(other, "push", "-q", "origin", "--delete", "docs/w-u-001")
    _fx(top, "fetch", "-q", "--prune", "origin")
    _fx(top, "branch", "-q", "-D", "docs/w-u-001")
    _fx(top, "switch", "-q", "-c", "w", "origin/main")
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({}))


def case_local_base_head_on_it(tmp):
    """L6: HEAD on the local main, ahead of origin/main by a draft of U-001. The working backlog is the local main's,
    so it names nothing, and origin/main has moved nothing."""
    top, _ = _cloned(tmp, _units(*THREE))
    _commit_units(top, "U-001 drafted on the local main", ("U-001", "drafted"), *THREE[1:])
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({}))


def case_local_base_shallow_unknown(tmp):
    """L10: a depth-1 clone whose local main is ahead of origin/main by a draft of U-001. No merge base tells whether
    the local main moved it since w left it: the local main is unreadable and names nothing."""
    seed = _repo(tmp, _units(*THREE), "seed")
    _fx(seed, "branch", "w")
    _note(seed, "main moves on")
    top = os.path.join(tmp, "top")
    _fx(tmp, "-c", "protocol.file.allow=always", "clone", "-q", "--depth", "1", "--no-single-branch",
        "file://" + seed, top)
    _commit_units(top, "U-001 drafted on the local main", ("U-001", "drafted"), *THREE[1:])
    _fx(top, "switch", "-q", "w")
    _eq(_moved_ok(top, "U-001", "U-002", "U-003"), _moved_json({}, unreadable=["main"], read=1))


def case_ref_named_as_a_base(tmp):
    """F1: with no origin the base is the local main, and a local branch named origin/main -- which git prints as
    origin/main, no remote-tracking ref shadowing it -- drafts U-001. It is a ref, not a base: moved names it, and its
    base member names no base, so a caller never takes it for the base by its printed name."""
    top = _repo(tmp, _units(*THREE))
    _fx(top, "switch", "-q", "-c", "origin/main")
    _commit_units(top, "a branch named origin/main drafts U-001", ("U-001", "drafted"), *THREE[1:])
    _fx(top, "switch", "-q", "-c", "w", "main")
    _eq(_moved_ok(top, "U-001", bases={"moved": {}, "unreadable": []}),
        _moved_json({"U-001": ["origin/main"]}, read=1))


def case_own_moves_bad_args(tmp):
    """--own-moves is a bare flag of moved: given twice, with a value, or to another verb, exit 2, nothing read."""
    top = _repo(tmp, MINI)
    moved = ["moved", "--repo", top, "--base", "main", "--id", "U-001"]
    for argv in (moved + ["--own-moves", "--own-moves"], moved + ["--own-moves=yes"], moved + ["--own-moves", "yes"],
                 ["edit", "--repo", top, "--id", "U-001", "--status", "drafted", "--own-moves"],
                 ["check", "--repo", top, "--own-moves"]):
        code, out, err = _call(argv)
        _refused(code, out, err, WHY_USAGE)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (argv[3:],))


# ---- edit --from, --walkthrough, --block ----

def _stat(top):
    st = os.stat(os.path.join(top, BACKLOG_PATH))
    return st.st_ino, st.st_mtime_ns


def _edit_refused(top, data, want, *args, **flags):
    """edit exits 3 with `want`, writing nothing: the bytes, the inode and the mtime as they were."""
    before = _stat(top)
    code, out, err = _edit(top, *args, **flags)
    _eq((code, err), (3, ""), "exit and stderr")
    _eq(_obj(out), want)
    _eq(_IO["writes"], 0, "nothing written")
    _eq(_get(top), data.encode("utf-8"), "untouched")
    _eq(_stat(top), before, "inode and mtime")


def case_edit_from_refused(tmp):
    """--from names a status the entry does not hold: exit 3, status-differs, its status line -- tested after the id
    and before anything else, a missing page_path line included."""
    top = _repo(tmp, MINI)
    _edit_refused(top, MINI, {"refused": "status-differs", "line": 6, "reason": None}, "U-001", "verified",
                  frm="drafted")
    _edit_refused(top, MINI, {"refused": "id-absent", "line": None, "reason": None}, "U-404", "verified",
                  frm="drafted")
    data = MINI.replace("    page_path: null\n", "")
    top = _repo(tmp, data, "no-page-path")
    _edit_refused(top, data, {"refused": "status-differs", "line": 6, "reason": None}, "U-001", "verified",
                  "docs/a.md", frm="drafted")


def case_edit_from_ok(tmp):
    """--from names the entry's status: the edit goes on, as without it -- and with --walkthrough, the verify move."""
    top = _repo(tmp, DRAFTED)
    code, out, err = _edit(top, "U-001", "verified", frm="drafted")
    _eq((code, err), (0, ""))
    _eq(_obj(out), {"first": 3, "last": 8, "changed": [6]})
    _eq(_get(top), DRAFTED.replace("status: drafted", "status: verified").encode("utf-8"))
    data = MINI_W.replace("status: missing", "status: drafted")
    top = _repo(tmp, data, "verify")
    code, out, err = _edit(top, "U-001", "verified", frm="drafted", walkthrough="U-001")
    _eq((code, err), (0, ""), "the verify move")
    _eq(_obj(out), {"first": 3, "last": 9, "changed": [6, 8]}, "the verify move")
    _eq(_get(top), data.replace("status: drafted", "status: verified").replace(WALK8, "    walkthrough: U-001\n")
        .encode("utf-8"), "the verify move")


def case_edit_walkthrough_unset(tmp):
    """An unset walkthrough line -- null, ~, or an empty value, with a comment or without -- takes the id; every other
    byte is kept, a CRLF ending and the comment included."""
    for name, line, want in (("null", WALK8, "    walkthrough: U-001\n"),
                             ("tilde", "    walkthrough: ~\n", "    walkthrough: U-001\n"),
                             ("empty", "    walkthrough:\n", "    walkthrough: U-001\n"),
                             ("commented", "    walkthrough:   # none yet\n", "    walkthrough: U-001   # none yet\n")):
        for eol in ("\n", "\r\n"):
            label = name + ("-crlf" if eol == "\r\n" else "")
            data = MINI_W.replace(WALK8, line).replace("\n", eol)
            top = _repo(tmp, data, label)
            code, out, err = _edit(top, "U-001", "missing", walkthrough="U-001")
            _eq((code, err), (0, ""), label)
            _eq(_obj(out), {"first": 3, "last": 9, "changed": [8]}, label)
            _eq(_get(top), MINI_W.replace(WALK8, want).replace("\n", eol).encode("utf-8"), label)


def case_edit_walkthrough_other(tmp):
    """A walkthrough line naming another id, or holding a block, is set: exit 3, walkthrough-set, its line."""
    for name, lines in (("other", "    walkthrough: W-9\n"), ("quoted", "    walkthrough: 'W-9'\n"),
                        ("child", "    walkthrough:\n      id: U-001\n")):
        data = MINI_W.replace(WALK8, lines)
        top = _repo(tmp, data, name)
        _edit_refused(top, data, {"refused": "walkthrough-set", "line": 8, "reason": None}, "U-001", "drafted",
                      walkthrough="U-001")


def case_edit_walkthrough_same(tmp):
    """A walkthrough line already reading as the id is left as it is, quoted or plain."""
    data = MINI_W.replace(WALK8, "    walkthrough: \"U-001\"\n")
    top = _repo(tmp, data)
    code, out, err = _edit(top, "U-001", "drafted", walkthrough="U-001")
    _eq((code, err), (0, ""))
    _eq(_obj(out), {"first": 3, "last": 9, "changed": [6]})
    _eq(_get(top), data.replace("status: missing", "status: drafted").encode("utf-8"), "the line unchanged")
    data = MINI_W.replace(WALK8, "    walkthrough: U-001\n")
    top = _repo(tmp, data, "plain")
    before = _stat(top)
    code, out, err = _edit(top, "U-001", "missing", walkthrough="U-001")
    _eq((code, out and _obj(out), err), (0, {"first": 3, "last": 9, "changed": []}, ""), "plain, nothing to change")
    _eq((_get(top), _stat(top)), (data.encode("utf-8"), before), "plain, nothing written")


def case_edit_no_walkthrough_key(tmp):
    top = _repo(tmp, MINI)
    _edit_refused(top, MINI, {"refused": "no-walkthrough", "line": 3, "reason": None}, "U-001", "drafted",
                  walkthrough="U-001")


def case_edit_block_sets(tmp):
    """An empty blocked_by -- [] or an empty value, with a comment or without -- takes [<token>]. The record move's
    three flags together change two lines; over a backlog dirty on another line the same edit is undone, exit 4."""
    for name, line, want in (("flow", "    blocked_by: []\n", "    blocked_by: [claims-unresolved]\n"),
                             ("empty", "    blocked_by:\n", "    blocked_by: [claims-unresolved]\n"),
                             ("commented", "    blocked_by:   # none\n",
                              "    blocked_by: [claims-unresolved]   # none\n")):
        data = MINI.replace("    blocked_by: []\n", line)
        top = _repo(tmp, data, name)
        code, out, err = _edit(top, "U-001", "missing", block="claims-unresolved")
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), {"first": 3, "last": 8, "changed": [8]}, name)
        _eq(_get(top), data.replace(line, want).encode("utf-8"), name)
    data = MINI_W.replace("status: missing", "status: drafted")
    want = data.replace(WALK8, "    walkthrough: U-001\n").replace("blocked_by: []", "blocked_by: [claims-unresolved]")
    top = _repo(tmp, data, "record")
    code, out, err = _edit(top, "U-001", "drafted", frm="drafted", walkthrough="U-001", block="claims-unresolved")
    _eq((code, err), (0, ""), "the record move")
    _eq(_obj(out), {"first": 3, "last": 9, "changed": [8, 9]}, "the record move")
    _eq(_get(top), want.encode("utf-8"), "the record move")
    top = _repo(tmp, data, "undone")
    dirty = data.replace("schema_version: 1\n", "schema_version: 1  # touched\n")
    _put(top, dirty)
    code, out, err = _edit(top, "U-001", "drafted", frm="drafted", walkthrough="U-001", block="claims-unresolved")
    _eq((code, err), (4, ""), "undone")
    _eq(_obj(out), {"undone": "hunk-outside", "first": 3, "last": 9, "changed": [8, 9]}, "undone")
    _eq(_get(top), dirty.encode("utf-8"), "byte-equal to what it read")


def case_edit_block_refused(tmp):
    """A blocked_by holding anything but [] or an empty value -- a token, the same token, a block sequence, null, ~, or
    an empty flow sequence spelled other than [] -- is blocked: exit 3, its line."""
    for name, lines in (("token", "    blocked_by: [env-down]\n"),
                        ("same-token", "    blocked_by: [claims-unresolved]\n"),
                        ("sequence", "    blocked_by:\n      - env-down\n"),
                        ("null", "    blocked_by: null\n"),
                        ("tilde", "    blocked_by: ~\n"),
                        ("spaced", "    blocked_by: [ ]\n")):
        data = MINI.replace("    blocked_by: []\n", lines)
        top = _repo(tmp, data, name)
        _edit_refused(top, data, {"refused": "blocked", "line": 8, "reason": None}, "U-001", "missing",
                      block="claims-unresolved")


def case_edit_no_blocked_by_key(tmp):
    data = MINI.replace("    blocked_by: []\n", "")
    top = _repo(tmp, data)
    _edit_refused(top, data, {"refused": "no-blocked-by", "line": 3, "reason": None}, "U-001", "missing",
                  block="claims-unresolved")


def case_edit_record_noop(tmp):
    """The record move over a unit that already holds what it asks: exit 0, changed empty, nothing written."""
    for name, data, flags in (("status", DRAFTED, {}),
                              ("walkthrough", MINI_W.replace("status: missing", "status: drafted")
                               .replace(WALK8, "    walkthrough: U-001\n"), {"walkthrough": "U-001"})):
        top = _repo(tmp, data, name)
        before = _stat(top)
        code, out, err = _edit(top, "U-001", "drafted", frm="drafted", **flags)
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), {"first": 3, "last": 8 if name == "status" else 9, "changed": []}, name)
        _eq(_IO["writes"], 0, name + ": nothing written")
        _eq((_get(top), _stat(top)), (data.encode("utf-8"), before), name + ": bytes, inode and mtime")


# --walkthrough values in the unit-id class that YAML reads, written plain, as no string, one row per form: null (the
# one that would read back as no walkthrough), YAML 1.1's and 1.2's booleans, integers (decimal, 1.1's octal, hex,
# binary, underscores; 1.2's octal), floats (1.1's dotted forms, the spec's wider one, 1.2's exponent forms) and a date
# (two digits each, as YAML 1.1 has it, and one, as some loaders take it). `~` is outside the class already, and its row
# holds that too.
NON_STRING_IDS = ("null", "Null", "NULL", "~", "true", "True", "FALSE", "yes", "No", "ON", "off", "y", "N", "123", "0",
                  "017", "08", "0x1F", "0o17", "0b101", "1_000", "1__", "1.5", "1.", "1.2.3", "1e3", "1E-3", "1.5e3",
                  "2026-11-18", "2026-1-5")
# Ids near those forms that YAML reads as strings, which --walkthrough takes.
STRING_IDS = ("U-001", "W-9", "1-2", "inf", "nan", "x1e3", "0x", "0b2", "1_000e3", "1.2-3", "2026-11", "Y2K",
              "nullable", "onboarding", "yes-no")


def case_edit_new_flags_bad_args(tmp):
    """Each new flag outside its class, given twice or as --flag=value: exit 2, nothing read, run or written. A
    --walkthrough YAML reads as no string is outside its class; one near such a form passes."""
    top = _repo(tmp, MINI)
    before = _stat(top)
    edit = ["edit", "--repo", top, "--id", "U-001", "--status", "drafted"]
    for extra, why in ((["--from", "Drafted!"], WHY_FROM), (["--from", "null"], WHY_FROM),
                       (["--walkthrough", "../x"], WHY_WALKTHROUGH), (["--walkthrough", "U-001\n"], WHY_WALKTHROUGH),
                       (["--block", "a b"], WHY_BLOCK), (["--block", "true"], WHY_BLOCK),
                       (["--from", "drafted", "--from", "drafted"], WHY_USAGE),
                       (["--walkthrough", "U-001", "--walkthrough", "U-001"], WHY_USAGE),
                       (["--block", "x", "--block", "x"], WHY_USAGE), (["--block=x"], WHY_USAGE),
                       (["--from"], WHY_USAGE)) + tuple((["--walkthrough", v], WHY_WALKTHROUGH)
                                                        for v in NON_STRING_IDS):
        code, out, err = _call(edit + extra)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (extra,))
    for v in STRING_IDS:
        _eq(_args(edit + ["--walkthrough", v])[1][5], v, "%r passes" % v)
    for flag in ("--from", "--walkthrough", "--block"):  # edit's flags, unknown to moved
        code, out, err = _call(["moved", "--repo", top, "--base", "main", "--id", "U-001", flag, "x"])
        _refused(code, out, err, WHY_USAGE)
    _eq((_get(top), _stat(top)), (MINI.encode("utf-8"), before), "untouched")


# ---- export ----

def _bytes_of(path):
    with open(path, "rb") as fh:
        return fh.read()


def _put_files(top, files, execs=()):
    """Each of `files`, {path: bytes}, under `top` -- a str value is the target of a symbolic link made there -- and
    each path in `execs` made executable."""
    for rel, data in files.items():
        p = os.path.join(top, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if isinstance(data, str):
            os.symlink(data, p)
        else:
            with open(p, "wb") as fh:
                fh.write(data)
        if rel in execs:
            os.chmod(p, 0o755)


def _src(tmp, files, name="src", execs=()):
    """A source repository at <tmp>/<name> whose one commit holds `files`, as _put_files writes them; (its path, the
    commit's object id)."""
    top = os.path.join(tmp, name)
    os.makedirs(top)
    _fx(top, "init", "-q", "-b", "main")
    _put_files(top, files, execs)
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "source")
    return top, _fx(top, "rev-parse", "HEAD").strip()


def _fx_in(cwd, data, *args):
    """_fx with `data` on git's stdin."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update({"GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"})
    r = subprocess.run(["git", "-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid", *args],
                       cwd=cwd, env=env, check=True, input=data, capture_output=True)
    return r.stdout.decode("utf-8", "replace")


def _commit_entry(top, mode, oid, path):
    """A commit on top of HEAD adding the index entry `path`, with `mode` and object `oid`, which no working tree
    file need hold; the new commit's object id."""
    _fx(top, "update-index", "--add", "--cacheinfo", "%s,%s,%s" % (mode, oid, path))
    _fx(top, "commit", "-qm", "an entry")
    return _fx(top, "rev-parse", "HEAD").strip()


def _xdir(tmp):
    """A new directory to hold an export's --out and --manifest: (it, --out, --manifest)."""
    d = os.path.join(tmp, "x")
    os.mkdir(d)
    return d, os.path.join(d, "out"), os.path.join(d, "out.files")


def _export(repo, commit, out, manifest, *flags):
    return _call(["export", "--repo", repo, "--commit", commit, "--out", out, "--manifest", manifest, *flags])


def _export_ok(repo, commit, out, manifest, *flags):
    """export's JSON object and its stdout, where it exits 0 with an empty stderr."""
    code, stdout, err = _export(repo, commit, out, manifest, *flags)
    _eq((code, err), (0, ""), "export's exit and stderr")
    return _obj(stdout), stdout


def _manifest(path):
    """The manifest's pairs, (written path, repository path) as bytes, its NUL-separated layout checked."""
    data = _bytes_of(path)
    if not data:
        return []
    _true(data.endswith(b"\0"), "the manifest ends with a NUL")
    parts = data[:-1].split(b"\0")
    _eq(len(parts) % 2, 0, "the manifest holds pairs")
    return list(zip(parts[0::2], parts[1::2]))


def _files(out):
    """{path relative to `out`, as bytes: bytes} of every file under `out`; anything but a directory or a regular
    file -- a symbolic link among them -- fails the case."""
    got, root = {}, os.fsencode(out)
    for dirpath, dirnames, filenames in os.walk(root):
        for n in dirnames + filenames:
            p = os.path.join(dirpath, n)
            st = os.lstat(p)
            _true(stat.S_ISDIR(st.st_mode) or stat.S_ISREG(st.st_mode), "%r is a directory or a regular file" % p)
            if stat.S_ISREG(st.st_mode):
                got[os.path.relpath(p, root)] = _bytes_of(p)
    return got


def _skipped(**counts):
    return dict({"link": 0, "submodule": 0, "other": 0, "name": 0, "large": 0}, **counts)


def case_export_whole_tree(tmp):
    """--whole over nested directories, an executable and a non-ASCII UTF-8 name: each file byte-equal under --out,
    mode 0600 in a tree of mode 0700, the manifest pairing each written path with its repository path in tree order,
    files and bytes right, nothing else written, and the clone's index and working tree untouched -- with a GIT_DIR,
    GIT_WORK_TREE, GIT_INDEX_FILE and GIT_OBJECT_DIRECTORY in the environment naming another repository, which no git
    call export makes may read."""
    files = {"README.md": b"# top\n", "src/app.ts": b"export const x = 1;\r\n", "src/deep/er/mod.py": b"X = 2\n",
             "bin/run.sh": b"#!/bin/sh\necho hi\n", "docs/café.md": "café — ok\n".encode("utf-8")}
    top, oid = _src(tmp, files, execs=("bin/run.sh",))
    _eq(_fx(top, "ls-tree", "HEAD", "bin/run.sh").split(" ")[0], "100755", "the fixture's executable")
    status = _fx(top, "status", "--porcelain")
    index = os.path.join(top, ".git", "index")
    before = (_bytes_of(index), os.stat(index).st_mtime_ns)
    other, _ = _src(tmp, {"other.txt": b"another repository\n"}, name="other")
    hostile = {"GIT_DIR": os.path.join(other, ".git"), "GIT_WORK_TREE": other, "GIT_INDEX_FILE": index + ".other",
               "GIT_OBJECT_DIRECTORY": os.path.join(other, ".git", "objects")}
    saved = {k: os.environ.get(k) for k in hostile}
    d, out, man = _xdir(tmp)
    os.environ.update(hostile)
    try:
        obj, _ = _export_ok(top, oid, out, man, "--whole")
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    _eq(_files(out), {k.encode("utf-8"): v for k, v in files.items()}, "the files written")
    tree = [p.encode("utf-8") for p in _fx(top, "ls-tree", "-r", "-z", "--name-only", oid).split("\0") if p]
    _eq(_manifest(man), [(p, p) for p in tree], "the manifest, in tree order")
    _eq(obj, {"files": 5, "bytes": sum(len(v) for v in files.values()), "skipped": _skipped(), "paths": {}})
    _eq(sorted(os.listdir(d)), ["out", "out.files"], "nothing else written")
    for dirpath, dirnames, filenames in os.walk(out):
        _eq(stat.S_IMODE(os.stat(dirpath).st_mode), 0o700, "%s's mode" % dirpath)
        for n in filenames:
            _eq(stat.S_IMODE(os.stat(os.path.join(dirpath, n)).st_mode), 0o600, "%s's mode" % n)
    _eq((_bytes_of(index), os.stat(index).st_mtime_ns), before, "the clone's index untouched")
    _eq(_fx(top, "status", "--porcelain"), status, "the clone's working tree untouched")


def case_export_links_not_followed(tmp):
    """A committed link to a file outside the repository, and one to a directory holding files: no path made for
    either, skipped.link 2, and the file outside -- the sentinel -- and its directory unchanged. A directory export
    has just made, --out or one under it, swapped for a link to that directory before export opens it: exit 2, and
    nothing written through the link."""
    outside = os.path.join(tmp, "outside")
    os.mkdir(outside)
    sentinel = os.path.join(outside, "secret.txt")
    _put_files(outside, {"secret.txt": b"secret\n", "more.txt": b"more\n"})
    mtime = os.stat(sentinel).st_mtime_ns
    top, oid = _src(tmp, {"a.txt": b"a\n", "lnfile": sentinel, "lndir": outside})
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, oid, out, man, "--whole")
    _eq(sorted(os.listdir(out)), ["a.txt"], "no path made for either link")
    _eq(_files(out), {b"a.txt": b"a\n"}, "the regular file alone")
    _eq(_manifest(man), [(b"a.txt", b"a.txt")])
    _eq(obj, {"files": 1, "bytes": 2, "skipped": _skipped(link=2), "paths": {}})
    _eq((_bytes_of(sentinel), os.stat(sentinel).st_mtime_ns), (b"secret\n", mtime), "the sentinel unchanged")
    _eq(sorted(os.listdir(outside)), ["more.txt", "secret.txt"], "nothing written outside")
    top2, oid2 = _src(tmp, {"a.txt": b"a\n", "c/d.txt": b"d\n"}, name="src2")
    real = _make_dir
    for victim, base in ((b"c", "o1"), (b"o2", "o2")):  # a directory under --out, and --out itself
        def swapping(name, dfd):  # another process swaps the new directory for a link before it is opened
            real(name, dfd)
            if name == victim:
                os.rmdir(name, dir_fd=dfd)
                os.symlink(outside, name, dir_fd=dfd)
        out2, man2 = os.path.join(d, base), os.path.join(d, base + ".files")
        code, stdout, err = _with("_make_dir", swapping, lambda: _export(top2, oid2, out2, man2, "--whole"))
        _refused(code, stdout, err, WHY_EXPORT_WRITE)
        _eq(sorted(os.listdir(outside)), ["more.txt", "secret.txt"], "%r swapped: nothing written through it" % victim)


def case_export_submodule_skipped(tmp):
    """A gitlink entry: skipped.submodule 1, nothing made for it."""
    top, first = _src(tmp, {"a.txt": b"a\n"})
    oid = _commit_entry(top, "160000", first, "vendor/lib")
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, oid, out, man, "--whole")
    _eq(obj, {"files": 1, "bytes": 2, "skipped": _skipped(submodule=1), "paths": {}})
    _eq(sorted(os.listdir(out)), ["a.txt"], "nothing made for the submodule")


def case_export_name_out_of_class(tmp):
    """Names holding a newline, a tab and a U+202E: skipped.name 3, none in stdout or the manifest. And a tree a
    committer built by hand, holding a directory .GIT, which git itself refuses to add: skipped name. A name above
    4,096 bytes is outside the class; one under it whose path under --out reaches the file system's PATH_MAX, which no
    reader could open by its absolute path: skipped name."""
    names = ("new\nline.txt", "tab\there.txt", "bidi‮txt.md")
    top, oid = _src(tmp, dict({"ok.txt": b"ok\n"}, **{n: b"x\n" for n in names}))
    d, out, man = _xdir(tmp)
    obj, stdout = _export_ok(top, oid, out, man, "--whole")
    _eq(obj, {"files": 1, "bytes": 3, "skipped": _skipped(name=3), "paths": {}})
    _eq(_files(out), {b"ok.txt": b"ok\n"})
    raw = _bytes_of(man)
    for n in names:
        _true(n.encode("utf-8") not in raw, "%r is not in the manifest" % n)
        _true(n not in stdout and json.dumps(n)[1:-1] not in stdout, "%r is not in stdout" % n)
    blob = _fx(top, "rev-parse", oid + ":ok.txt").strip()
    sub = _fx_in(top, b"100644 blob %s\tconfig\n" % blob.encode(), "mktree").strip()
    tree = _fx_in(top, b"040000 tree %s\t.GIT\n100644 blob %s\tok.txt\n" % (sub.encode(), blob.encode()),
                  "mktree").strip()
    crafted = _fx(top, "commit-tree", "-m", "crafted", tree).strip()
    out2, man2 = os.path.join(d, "out2"), os.path.join(d, "out2.files")
    obj, _ = _export_ok(top, crafted, out2, man2, "--whole")
    _eq((obj["skipped"], sorted(os.listdir(out2))), (_skipped(name=1), ["ok.txt"]), "a .GIT segment, in any case")
    _eq((_name_in_class(b"a/" * 2047 + b"bc"), _name_in_class(b"a/" * 2048 + b"b")), (True, False),
        "the name class: 4,096 bytes and no more")
    child = _fx_in(top, b"100644 blob %s\t%s\n" % (blob.encode(), b"f" * 60), "mktree").strip()
    for _ in range(19):  # with the one below, 20 directories of 200 bytes over a 60-byte file: 4,080 bytes
        child = _fx_in(top, b"040000 tree %s\t%s\n" % (child.encode(), b"s" * 200), "mktree").strip()
    tree = _fx_in(top, b"040000 tree %s\t%s\n100644 blob %s\tok.txt\n" % (child.encode(), b"s" * 200,
                                                                         blob.encode()), "mktree").strip()
    deep = _fx(top, "commit-tree", "-m", "deep", tree).strip()
    out3, man3 = os.path.join(d, "out3"), os.path.join(d, "out3.files")
    obj, _ = _export_ok(top, deep, out3, man3, "--whole")
    _eq((obj["skipped"], sorted(os.listdir(out3))), (_skipped(name=1), ["ok.txt"]), "a path past PATH_MAX under --out")


def case_export_ignore_files_renamed(tmp):
    """.gitignore, sub/.ignore and .rgignore are written as that name plus .exported, byte-equal, the manifest
    pairing each with its repository path, nothing skipped; a committed .gitignore.exported beside a .gitignore makes
    the second create fail EEXIST, skipped name."""
    files = {".gitignore": b"ignored-*\n", "sub/.ignore": b"*.log\n", ".rgignore": b"*\n", "sub/a.log": b"log\n"}
    top, oid = _src(tmp, files)
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, oid, out, man, "--whole")
    _eq(_files(out), {b".gitignore.exported": b"ignored-*\n", b"sub/.ignore.exported": b"*.log\n",
                      b".rgignore.exported": b"*\n", b"sub/a.log": b"log\n"}, "the files written")
    _eq(_manifest(man), [(b".gitignore.exported", b".gitignore"), (b".rgignore.exported", b".rgignore"),
                         (b"sub/.ignore.exported", b"sub/.ignore"), (b"sub/a.log", b"sub/a.log")])
    _eq(obj, {"files": 4, "bytes": 22, "skipped": _skipped(), "paths": {}})
    top2, oid2 = _src(tmp, {".gitignore": b"ignored-*\n", ".gitignore.exported": b"committed\n"}, name="src2")
    out2, man2 = os.path.join(d, "out2"), os.path.join(d, "out2.files")
    obj, _ = _export_ok(top2, oid2, out2, man2, "--whole", "--path", ".gitignore.exported")
    _eq(_files(out2), {b".gitignore.exported": b"ignored-*\n"}, "the renamed file, the committed one skipped")
    _eq(_manifest(man2), [(b".gitignore.exported", b".gitignore")])
    _eq(obj, {"files": 1, "bytes": 10, "skipped": _skipped(name=1), "paths": {".gitignore.exported": "skipped"}})


def case_export_large_file_skipped(tmp):
    """Files of 1,048,576 and 1,048,577 bytes: the first exported, the second counted large; a --path naming the
    second is skipped."""
    top, oid = _src(tmp, {"cap.bin": b"a" * 1048576, "over.bin": b"b" * 1048577})
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, oid, out, man, "--whole", "--path", "over.bin")
    _eq(obj, {"files": 1, "bytes": 1048576, "skipped": _skipped(large=1), "paths": {"over.bin": "skipped"}})
    _eq(_files(out), {b"cap.bin": b"a" * 1048576})


def case_export_over_cap(tmp):
    """EXPORT_FILES_CAP set to 3 over four files: exit 3, over-cap, files 4, --out not created; EXPORT_BYTES_CAP set
    one under the bytes the same; each cap met exactly exports."""
    top, oid = _src(tmp, {"a": b"1", "b": b"22", "c": b"333", "d": b"4444"})
    d, out, man = _xdir(tmp)
    for cap, value in (("EXPORT_FILES_CAP", 3), ("EXPORT_BYTES_CAP", 9)):
        code, stdout, err = _with(cap, value, lambda: _export(top, oid, out, man, "--whole"))
        _eq((code, err), (3, ""), cap)
        _eq(_obj(stdout), {"refused": "over-cap", "files": 4, "bytes": 10}, cap)
        _eq(os.listdir(d), [], cap + ": nothing created")
    for cap, value in (("EXPORT_FILES_CAP", 4), ("EXPORT_BYTES_CAP", 10)):
        out, man = os.path.join(d, cap), os.path.join(d, cap + ".files")
        obj, _ = _with(cap, value, lambda: _export_ok(top, oid, out, man, "--whole"))
        _eq((obj["files"], obj["bytes"]), (4, 10), cap + " met exactly")


def case_export_commit_absent(tmp):
    """An object id the clone does not hold, and one naming a blob: exit 3, commit-absent, nothing created."""
    top, oid = _src(tmp, {"a.txt": b"a\n"})
    d, out, man = _xdir(tmp)
    for commit in ("de" * 20, _fx(top, "rev-parse", oid + ":a.txt").strip()):
        code, stdout, err = _export(top, commit, out, man, "--whole")
        _eq((code, err), (3, ""), commit)
        _eq(_obj(stdout), {"refused": "commit-absent", "files": None, "bytes": None}, commit)
        _eq(os.listdir(d), [], "nothing created")


def case_export_paths_at_ref(tmp):
    """An older commit, --path a file and a directory, without --whole: only those exported, at that commit, both
    exported. A --path holding a glob character, or opening as pathspec magic does, is a literal path."""
    top, old = _src(tmp, {"src/a.ts": b"old a\n", "src/sub/b.ts": b"old b\n", "lib/c.ts": b"c\n", "README.md": b"r\n",
                          "lit/a*b.txt": b"star\n", "lit/aXb.txt": b"x\n"})
    _put_files(top, {"src/a.ts": b"new a\n", "lib/d.ts": b"d\n"})
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "newer")
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, old, out, man, "--path", "README.md", "--path", "src", "--path", "lit/a*b.txt",
                        "--path", ":/lib")
    _eq(_files(out), {b"README.md": b"r\n", b"src/a.ts": b"old a\n", b"src/sub/b.ts": b"old b\n",
                      b"lit/a*b.txt": b"star\n"})
    _eq(obj, {"files": 4, "bytes": 19, "skipped": _skipped(),
              "paths": {"README.md": "exported", "src": "exported", "lit/a*b.txt": "exported", ":/lib": "absent"}})


def case_export_path_states(tmp):
    """--whole with --path a file, a directory (also as ./dir/ and dir/.), an absent path, a prefix of a name that is
    no path, a link, and a file spelled as a directory (f.txt/.): exported, exported, exported, exported, absent,
    absent, skipped, absent -- f.txt/. as git lists it without --whole."""
    top, oid = _src(tmp, {"f.txt": b"f\n", "dir/g.txt": b"g\n", "dir/h.txt": b"h\n", "ln": "f.txt"})
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, oid, out, man, "--whole", "--path", "f.txt", "--path", "dir", "--path", "./dir/",
                        "--path", "dir/.", "--path", "gone.txt", "--path", "di", "--path", "ln", "--path", "f.txt/.")
    _eq(obj["paths"], {"f.txt": "exported", "dir": "exported", "./dir/": "exported", "dir/.": "exported",
                       "gone.txt": "absent", "di": "absent", "ln": "skipped", "f.txt/.": "absent"})
    _eq(obj["skipped"], _skipped(link=1))
    out2, man2 = os.path.join(d, "out2"), os.path.join(d, "out2.files")
    obj, _ = _export_ok(top, oid, out2, man2, "--path", "f.txt/.")
    _eq((obj["files"], obj["paths"]), (0, {"f.txt/.": "absent"}), "f.txt/. without --whole")


def case_export_out_refused(tmp):
    """--out existing, a link, a dangling link or under a linked parent; --manifest existing, under a linked parent or
    --out itself, however spelled: exit 2 each, nothing run or written. --manifest planted as a link while the export
    runs: exit 2, the link's target untouched. --out's parent swapped for a link after the test: the export and its
    manifest land in the directory tested, now moved, and nothing under the link's target."""
    top, oid = _src(tmp, {"a.txt": b"a\n"})
    d = os.path.join(tmp, "x")
    real = os.path.join(tmp, "real")
    for p in (d, real, os.path.join(d, "taken")):
        os.mkdir(p)
    os.symlink(real, os.path.join(d, "linkout"))
    os.symlink(os.path.join(tmp, "nowhere"), os.path.join(d, "dangling"))
    os.symlink(real, os.path.join(d, "linkparent"))
    _put_files(d, {"taken.files": b""})
    listing = sorted(os.listdir(d))
    j = lambda *p: os.path.join(d, *p)
    for out, man, why in ((j("taken"), j("m"), WHY_OUT), (j("linkout"), j("m"), WHY_OUT),
                          (j("dangling"), j("m"), WHY_OUT), (j("linkparent", "out"), j("m"), WHY_OUT),
                          (j("out"), j("taken.files"), WHY_MANIFEST), (j("out"), j("linkparent", "m"), WHY_MANIFEST),
                          (j("out"), j("out"), WHY_MANIFEST), (j("out"), "/" + j("out"), WHY_MANIFEST),
                          (j("out"), j(".", "out"), WHY_MANIFEST)):
        code, stdout, err = _export(top, oid, out, man, "--whole")
        _refused(code, stdout, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%s, %s: nothing read, run or written" % (out, man))
    _eq((sorted(os.listdir(d)), os.listdir(real), os.path.lexists(os.path.join(tmp, "nowhere"))),
        (listing, [], False), "nothing written")
    victim = os.path.join(real, "victim")
    _put_files(real, {"victim": b"keep\n"})
    real_create = _create_file

    def planting(name, dfd):  # another process plants the manifest path as a link, mid-export
        if not os.path.lexists(j("m2")):
            os.symlink(victim, j("m2"))
        return real_create(name, dfd)
    code, stdout, err = _with("_create_file", planting, lambda: _export(top, oid, j("o2"), j("m2"), "--whole"))
    _refused(code, stdout, err, WHY_EXPORT_WRITE)
    _eq(_bytes_of(victim), b"keep\n", "the planted link's target untouched")
    parent, moved, elsewhere = os.path.join(tmp, "p"), os.path.join(tmp, "p.moved"), os.path.join(tmp, "elsewhere")
    for p in (parent, elsewhere):
        os.mkdir(p)
    real_xgit = _xgit

    def swapping(repo, *args):  # another process swaps --out's parent for a link while git lists the tree
        if args[0] == "ls-tree":
            os.rename(parent, moved)
            os.symlink(elsewhere, parent)
        return real_xgit(repo, *args)
    obj, _ = _with("_xgit", swapping, lambda: _export_ok(top, oid, os.path.join(parent, "out"),
                                                         os.path.join(parent, "out.files"), "--whole"))
    _eq((sorted(os.listdir(moved)), os.listdir(elsewhere), obj["files"]), (["out", "out.files"], [], 1),
        "written in the directory tested, nothing through the link")


def case_export_bare_repo_refused(tmp):
    """--repo laid out as a git directory with no .git, its config naming a core.fsmonitor that would write a
    sentinel: exit 2, no git call made, no sentinel. With an empty .git directory beside it, which git without
    safe.bareRepository=explicit passes over to take --repo itself as the repository, its top level --repo: exit 2.
    A clone's subdirectory holding an empty .git directory, which git passes over to name the clone its top level:
    exit 2."""
    gitdir, sentinel = os.path.join(tmp, "gitdir"), os.path.join(tmp, "sentinel")
    _fx(tmp, "init", "-q", "--bare", gitdir)
    for key, value in (("core.bare", "false"), ("core.worktree", gitdir), ("core.fsmonitor", "touch " + sentinel)):
        _fx(tmp, "config", "-f", os.path.join(gitdir, "config"), key, value)
    d, out, man = _xdir(tmp)
    code, stdout, err = _export(gitdir, "ab" * 20, out, man, "--whole")
    _refused(code, stdout, err, WHY_CLONE)
    _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "no git call made")
    _eq((os.path.lexists(sentinel), os.listdir(d)), (False, []), "no sentinel, nothing created")
    os.mkdir(os.path.join(gitdir, ".git"))
    code, stdout, err = _export(gitdir, "ab" * 20, out, man, "--whole")
    _refused(code, stdout, err, WHY_CLONE)
    _eq((os.path.lexists(sentinel), os.listdir(d)), (False, []), "an empty .git: no sentinel, nothing created")
    top, oid = _src(tmp, {"a.txt": b"a\n", "sub/b.txt": b"b\n"})
    os.mkdir(os.path.join(top, "sub", ".git"))
    code, stdout, err = _export(os.path.join(top, "sub"), oid, out, man, "--whole")
    _refused(code, stdout, err, WHY_CLONE)
    _eq(os.listdir(d), [], "a subdirectory: nothing created")


def case_export_bad_args(tmp):
    """Each export argument outside its class, a flag missing or given twice, or --flag=value: exit 2, nothing read,
    run or written; export's flags are unknown to the other verbs."""
    top, oid = _src(tmp, {"a.txt": b"a\n"})
    d, out, man = _xdir(tmp)
    base = {"--repo": top, "--commit": oid, "--out": out, "--manifest": man}

    def argv(extra, **swap):
        flags = dict(base, **{"--" + k: v for k, v in swap.items()})
        return ["export"] + [t for k, v in flags.items() if v is not None for t in (k, v)] + extra
    for args, why in ((argv(["--whole"], commit="HEAD"), WHY_COMMIT), (argv(["--whole"], commit=oid[:39]), WHY_COMMIT),
                      (argv(["--path", "../x"]), WHY_PATH), (argv(["--path", "/x"]), WHY_PATH),
                      (argv(["--path", "a\tb"]), WHY_PATH), (argv(["--path", "a‮b"]), WHY_PATH),
                      (argv(["--path", "a" * 4097]), WHY_PATH), (argv(["--path", "x\udcff"]), WHY_PATH),
                      (argv(["--whole"], repo="rel"), WHY_REPO_ABS), (argv(["--whole"], out="rel"), WHY_OUT),
                      (argv(["--whole"], repo=top + "\x01"), WHY_REPO_ABS), (argv(["--whole"], out=out + "\t"), WHY_OUT),
                      (argv(["--whole"], manifest=man + "\n"), WHY_MANIFEST),
                      (argv(["--whole"], manifest="rel/m"), WHY_MANIFEST),
                      (argv(["--whole"], repo=os.path.join(tmp, "absent")), WHY_REPO),
                      (argv([]), WHY_USAGE), (argv(["--whole", "--whole"]), WHY_USAGE),
                      (argv(["--whole"], commit=None), WHY_USAGE), (argv(["--whole", "--commit", oid]), WHY_USAGE),
                      (argv(["--path=a.txt"]), WHY_USAGE), (argv(["--path"]), WHY_USAGE),
                      (["check", "--repo", top, "--whole"], WHY_USAGE),
                      (["moved", "--repo", top, "--base", "main", "--id", "U-001", "--path", "a"], WHY_USAGE),
                      (["edit", "--repo", top, "--id", "U-001", "--status", "drafted", "--out", out], WHY_USAGE)):
        code, stdout, err = _call(args)
        _refused(code, stdout, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (args[1:],))
    _eq(os.listdir(d), [], "nothing created")
    _eq(_args(argv(["--path", "a" * 4096]))[1][5], ["a" * 4096], "a --path of 4,096 bytes passes")


def case_export_no_filter_run(tmp):
    """The clone's config naming a filter.x.clean, a filter.x.smudge and a diff.x.textconv, each a command that would
    write a sentinel, and a committed .gitattributes `* filter=x diff=x`: each file's raw blob bytes written, and no
    sentinel. A listing whose size is not its blob's, and a 100644 entry naming a tree, which ls-tree lists as a blob:
    exit 2, no manifest."""
    files = {".gitattributes": b"* filter=x diff=x\n", "a.txt": b"raw a\r\n", "b.md": b"raw b\n"}
    top, oid = _src(tmp, files)
    sentinel = os.path.join(tmp, "sentinel")
    for key in ("filter.x.clean", "filter.x.smudge", "diff.x.textconv"):
        _fx(top, "config", key, "touch '%s'; cat" % sentinel)
    _fx(top, "cat-file", "--filters", oid + ":a.txt")
    _true(os.path.lexists(sentinel), "the fixture's filter runs where git is asked to run it")
    os.unlink(sentinel)
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, oid, out, man, "--whole")
    _eq(_files(out), {k.encode("utf-8"): v for k, v in files.items()}, "each file's raw blob bytes")
    _eq(obj["files"], 3)
    _true(not os.path.lexists(sentinel), "no filter or textconv ran")
    real = _xgit

    def lying(repo, *args):  # the last file's listed size one short, its blob's last byte a line feed
        r = real(repo, *args)
        return (r[0], r[1].replace(b"      6\tb.md", b"      5\tb.md")) if args[0] == "ls-tree" else r
    out2, man2 = os.path.join(d, "out2"), os.path.join(d, "out2.files")
    code, stdout, err = _with("_xgit", lying, lambda: _export(top, oid, out2, man2, "--whole"))
    _refused(code, stdout, err, WHY_BLOB)
    _true(not os.path.lexists(man2), "a blob not as listed: no manifest written")
    tree_oid = _fx(top, "rev-parse", oid + "^{tree}").strip()
    raw = b"100644 a.txt\0" + bytes.fromhex(tree_oid)  # a file entry whose object is a tree
    crafted = _fx(top, "commit-tree", "-m", "a tree as a file",
                  _fx_in(top, raw, "hash-object", "-t", "tree", "-w", "--literally", "--stdin").strip()).strip()
    out3, man3 = os.path.join(d, "out3"), os.path.join(d, "out3.files")
    code, stdout, err = _export(top, crafted, out3, man3, "--whole")
    _refused(code, stdout, err, WHY_BLOB)
    _true(not os.path.lexists(man3), "a tree listed as a file: no manifest written")


def case_export_timeout(tmp):
    """EXPORT_TIMEOUT set to 0.000001: exit 3, timeout, and no manifest written."""
    top, oid = _src(tmp, {"a.txt": b"a\n", "b.txt": b"b\n"})
    d, out, man = _xdir(tmp)
    code, stdout, err = _with("EXPORT_TIMEOUT", 0.000001, lambda: _export(top, oid, out, man, "--whole"))
    _eq((code, err), (3, ""))
    _eq(_obj(stdout), {"refused": "timeout", "files": 2, "bytes": 4})
    _true(not os.path.lexists(man), "no manifest written")


def case_export_name_collision(tmp):
    """A create forced in-process to fail EEXIST for one name, and a committed directory name of 256 bytes (a real
    ENAMETOOLONG): both skipped, skipped.name 2, every other file exported, exit 0."""
    top, _ = _src(tmp, {"a.txt": b"a\n", "b.txt": b"b\n", "c/d.txt": b"d\n"})
    blob = os.path.join(tmp, "blob")
    _put_files(tmp, {"blob": b"long\n"})
    oid = _commit_entry(top, "100644", _fx(top, "hash-object", "-w", blob).strip(), "y" * 256 + "/f.txt")
    real = _create_file

    def colliding(name, dfd):
        if name == b"b.txt":
            raise OSError(errno.EEXIST, "forced")
        return real(name, dfd)
    d, out, man = _xdir(tmp)
    obj, _ = _with("_create_file", colliding, lambda: _export_ok(top, oid, out, man, "--whole"))
    _eq(obj, {"files": 2, "bytes": 4, "skipped": _skipped(name=2), "paths": {}})
    _eq(_files(out), {b"a.txt": b"a\n", b"c/d.txt": b"d\n"})
    _eq(_manifest(man), [(b"a.txt", b"a.txt"), (b"c/d.txt", b"c/d.txt")])


def case_export_renamed_in_any_case(tmp):
    """An ignore file's name in another case -- .IGNORE, sub/.RgIgnore, .GitIgnore -- which a file system that folds
    case answers for .ignore, .rgignore or .gitignore; and the five names the Grep tool passes over wherever they
    stand -- .svn, .hg, .bzr, .jj and .sl, as a directory or a file, in any case: each segment written with .exported
    appended, byte-equal, the manifest pairing each with its repository path, nothing skipped. A committed
    .hg.exported directory beside .hg: one of the two skipped, name, never merged into the other."""
    files = {".IGNORE": b"*\n", "sub/.RgIgnore": b"*\n", ".GitIgnore": b"x-*\n", ".hg/hgrc": b"[ui]\n",
             "tools/.svn/entries": b"12\n", ".jj/x": b"jj\n", ".sl": b"sl\n", ".BZR/y": b"bzr\n", "sub/a.ts": b"a\n"}
    top, oid = _src(tmp, files)
    d, out, man = _xdir(tmp)
    obj, _ = _export_ok(top, oid, out, man, "--whole", "--path", ".hg/hgrc", "--path", "sub/.RgIgnore")
    written = {".IGNORE": ".IGNORE.exported", "sub/.RgIgnore": "sub/.RgIgnore.exported",
               ".GitIgnore": ".GitIgnore.exported", ".hg/hgrc": ".hg.exported/hgrc",
               "tools/.svn/entries": "tools/.svn.exported/entries", ".jj/x": ".jj.exported/x", ".sl": ".sl.exported",
               ".BZR/y": ".BZR.exported/y", "sub/a.ts": "sub/a.ts"}
    _eq(_files(out), {written[k].encode(): v for k, v in files.items()}, "the files written")
    tree = [p.encode() for p in _fx(top, "ls-tree", "-r", "-z", "--name-only", oid).split("\0") if p]
    _eq(_manifest(man), [(written[p.decode()].encode(), p) for p in tree], "the manifest, in tree order")
    _eq(obj, {"files": 9, "bytes": sum(len(v) for v in files.values()), "skipped": _skipped(),
              "paths": {".hg/hgrc": "exported", "sub/.RgIgnore": "exported"}})
    top2, oid2 = _src(tmp, {".hg/a": b"theirs\n", ".hg.exported/b": b"committed\n"}, name="src2")
    out2, man2 = os.path.join(d, "out2"), os.path.join(d, "out2.files")
    obj, _ = _export_ok(top2, oid2, out2, man2, "--whole")
    _eq((obj["files"], obj["skipped"], len(_files(out2))), (1, _skipped(name=1), 1), "one written, one skipped")


def case_export_parent_ignore_files(tmp):
    """Ignore files above --out -- a .rgignore, an .ignore and a .gitignore, each naming every file -- change nothing
    the export writes, and it writes no ignore file of its own: the files that outrank a parent's rules for a search
    tool, an .ignore and a .rgignore each holding !*, are the caller's to write beside its exports, never this
    script's."""
    files = {"a.txt": b"a\n", "node_modules/m.js": b"m\n", ".hidden/h.log": b"h\n", "src/app.ts": b"x\n"}
    top, oid = _src(tmp, files)
    d, out, man = _xdir(tmp)
    _put_files(tmp, {".rgignore": b"*\n", ".ignore": b"*\n", ".gitignore": b"*\n"})
    _put_files(d, {".rgignore": b"*.ts\nnode_modules/\n"})
    obj, _ = _export_ok(top, oid, out, man, "--whole")
    _eq(_files(out), {k.encode(): v for k, v in files.items()}, "every file written")
    _eq((sorted(os.listdir(d)), sorted(os.listdir(out))), ([".rgignore", "out", "out.files"],
                                                           [".hidden", "a.txt", "node_modules", "src"]),
        "no ignore file of the export's own")


def case_export_blob_absent(tmp):
    """A blobless partial clone lacking an older commit's blob, which ls-tree -l lists with the size BAD: exit 3,
    blob-absent, nothing created, whether a --path names it or --whole takes it, and no fetch made for it. A blob the
    listing sized that cat-file --batch then lacks: blob-absent, and no manifest."""
    src, old = _src(tmp, {"a.txt": b"old\n", "b.txt": b"b\n"})
    _put_files(src, {"a.txt": b"new\n"})
    _fx(src, "commit", "-qam", "newer")
    _fx(src, "config", "uploadpack.allowFilter", "true")
    clone = os.path.join(tmp, "clone")
    _fx(tmp, "clone", "-q", "--filter=blob:none", "file://" + src, clone)
    packs = sorted(os.listdir(os.path.join(clone, ".git", "objects", "pack")))
    d, out, man = _xdir(tmp)
    for flags in (["--path", "a.txt"], ["--whole"]):
        code, stdout, err = _export(clone, old, out, man, *flags)
        _eq((code, err), (3, ""), flags)
        _eq(_obj(stdout), {"refused": "blob-absent", "files": None, "bytes": None}, flags)
        _eq(os.listdir(d), [], "%r: nothing created" % (flags,))
    _eq(sorted(os.listdir(os.path.join(clone, ".git", "objects", "pack"))), packs, "no fetch made")
    real = _xgit

    def sized(repo, *args):  # the listing gives the absent blob a size: cat-file --batch then lacks it
        r = real(repo, *args)
        return (r[0], r[1].replace(b"    BAD\ta.txt", b"      4\ta.txt")) if args[0] == "ls-tree" else r
    code, stdout, err = _with("_xgit", sized, lambda: _export(clone, old, out, man, "--path", "a.txt"))
    _eq((code, err), (3, ""))
    _eq(_obj(stdout), {"refused": "blob-absent", "files": None, "bytes": None})
    _true(not os.path.lexists(man), "no manifest written")
    _eq(sorted(os.listdir(os.path.join(clone, ".git", "objects", "pack"))), packs, "still no fetch made")


# ---- the walkthroughs ----

OID_A = "a" * 40
AT_1 = "2026-11-17T14:03:09Z"


def _ec_text():
    with open(EC_PATH, encoding="utf-8") as fh:
        return fh.read()


def _ec_section(k):
    ec = _ec_text()
    return ec[ec.index("\n## %d. " % k):ec.index("\n## %d. " % (k + 1))]


def _yaml_blocks(text):
    """Every ```yaml block of `text`, verbatim, each ending in a line feed."""
    return [b.split("\n```\n", 1)[0] + "\n" for b in text.split("\n```yaml\n")[1:]]


def _ec_example():
    """EC section 4's walkthrough example, verbatim: the section's first ```yaml block."""
    return _yaml_blocks(_ec_section(4))[0]


def _ec_stamp():
    """EC section 4's stamp, verbatim: the section's ```yaml block that opens `stamp:`."""
    return next(b for b in _yaml_blocks(_ec_section(4)) if b.startswith("stamp:\n"))


def _ec_result_line():
    """EC section 5's `result:` line, verbatim, from its ```yaml block."""
    block = _yaml_blocks(_ec_section(5))[0]
    return next(ln for ln in block.split("\n") if ln.lstrip(" ").startswith("result:")) + "\n"


def _step2_last(example, lines):
    """`example` with `lines` added as step 2's last lines, directly before `captures:`."""
    _eq(example.count("\ncaptures:\n"), 1, "the example has one captures: line")
    return example.replace("\ncaptures:\n", "\n" + lines + "captures:\n")


def _line_of(data, text):
    """The 1-based number of `data`'s first line that is `text` whole."""
    return data.split("\n").index(text) + 1


def _wpath(top, wid="W-001"):
    return os.path.join(top, BACKLOG_DIR, WALK_DIR, wid + ".yml")


def _wput(top, data, wid="W-001"):
    os.makedirs(os.path.join(top, BACKLOG_DIR, WALK_DIR), exist_ok=True)
    with open(_wpath(top, wid), "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def _wget(top, wid="W-001"):
    with open(_wpath(top, wid), "rb") as fh:
        return fh.read()


def _wstat(top, wid="W-001"):
    st = os.stat(_wpath(top, wid))
    return st.st_ino, st.st_mtime_ns


def _wcall(verb, top, *args, wid="W-001"):
    return _call([verb, "--repo", top, "--id", wid, *args])


def _wcheck(top, wid="W-001"):
    code, out, err = _wcall("walk-check", top, wid=wid)
    _eq((code, err), (0, ""), "walk-check's exit and stderr")
    return _obj(out)


def _wshape(tmp, data, name="top"):
    top = os.path.join(tmp, name)
    _wput(top, data)
    return _wcheck(top)


def _wout(tmp, data, line, reason, name="top"):
    _eq(_wshape(tmp, data, name), {"shape": "out", "line": line, "reason": reason}, name)


NO_STAMP = {"state": "none", "page": None, "blob": None, "reason": None}
EC_SLOTS = [{"slot": "img-order-form", "after_step": 2}]


def _wok(steps, confirmed=(), differs=(), blocked=(), dno=(), bnn=(), stamp=None, slots=(), outside=0,
         wid="W-001", unit="U-001"):
    answered = set(confirmed) | set(differs) | set(blocked)
    return {"shape": "ok", "id": wid, "unit": unit, "steps": list(steps),
            "outcomes": {"confirmed": list(confirmed), "differs": list(differs), "blocked": list(blocked),
                         "none": [n for n in steps if n not in answered]},
            "differs_no_observed": list(dno), "blocked_no_note": list(bnn), "stamp": stamp or NO_STAMP,
            "slots": list(slots), "slots_outside_class": outside}


def _json_file(tmp, obj, name="in.json", ascii=True):
    path = os.path.join(tmp, name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=ascii))
    return path


def _record(top, n, answer, tmp, wid="W-001"):
    return _wcall("walk-record", top, "--n", str(n), "--answer", _json_file(tmp, answer, "answer.json"), wid=wid)


def case_walk_ec_example_in_shape(tmp):
    """EC section 4's own example, read from the reference itself, is in shape: two steps, neither answered, no stamp,
    one slot after step 2."""
    _eq(_wshape(tmp, _ec_example()), _wok([1, 2], slots=EC_SLOTS))


def case_walk_ec_result_example(tmp):
    """EC section 5's `result:` line, read from the reference, on step 2 of section 4's example: step 2 differs, with
    its observed text."""
    _eq(_wshape(tmp, _step2_last(_ec_example(), _ec_result_line())), _wok([1, 2], differs=[2], slots=EC_SLOTS))


def case_walk_block_result_in(tmp):
    """The same result as a one-level block mapping reads the same."""
    block = "    result:\n      outcome: differs\n      observed: \"Line item details\"\n"
    _eq(_wshape(tmp, _step2_last(_ec_example(), block)), _wok([1, 2], differs=[2], slots=EC_SLOTS))


def case_walk_unknown_outcome_out(tmp):
    data = _step2_last(_ec_example(), "    result: { outcome: passed }\n")
    _wout(tmp, data, _line_of(data, "    result: { outcome: passed }"), "outcome", "flow")
    data = _step2_last(_ec_example(), "    result:\n      outcome: \"confirmed\"\n")
    _wout(tmp, data, _line_of(data, "      outcome: \"confirmed\""), "outcome", "quoted")
    data = _step2_last(_ec_example(), "    result: { note: \"x\" }\n")
    _wout(tmp, data, _line_of(data, "    result: { note: \"x\" }"), "outcome", "absent")


def case_walk_observed_on_confirmed_out(tmp):
    line = "    result: { outcome: confirmed, observed: \"x\" }"
    data = _step2_last(_ec_example(), line + "\n")
    _wout(tmp, data, _line_of(data, line), "result", "flow")
    data = _step2_last(_ec_example(), "    result:\n      note: \"why\"\n      outcome: differs\n")
    _wout(tmp, data, _line_of(data, "      note: \"why\""), "result", "note-on-differs")
    data = _step2_last(_ec_example(), "    result: { outcome: confirmed, seen: yes }\n")
    _wout(tmp, data, _line_of(data, "    result: { outcome: confirmed, seen: yes }"), "result", "other-key")
    data = _step2_last(_ec_example(), "    result: confirmed\n")
    _wout(tmp, data, _line_of(data, "    result: confirmed"), "result", "scalar")


def case_walk_step_opener_out(tmp):
    """A step opening with any key but `n`, or `n` no number from 1: out of shape, step-opener."""
    data = _ec_example().replace("  - n: 2\n    action: click\n", "  - action: click\n    n: 2\n")
    _wout(tmp, data, _line_of(data, "  - action: click"), "step-opener", "action-first")
    for name, opener in (("zero", "  - n: 0"), ("leading-zero", "  - n: 02"), ("quoted", "  - n: \"2\""),
                         ("ten-digits", "  - n: 1000000000")):
        data = _ec_example().replace("  - n: 2\n", opener + "\n")
        _wout(tmp, data, _line_of(data, opener), "step-opener", name)
    data = _ec_example().replace("steps:\n", "steps:\n  n: 1\n", 1)
    _wout(tmp, data, _line_of(data, "  n: 1"), "step-opener", "mapping-under-steps")


def case_walk_step_number_out(tmp):
    """Step numbers strictly increase in file order: 2 then 2, and 3 then 1, are out of shape, step-number."""
    second_line = _line_of(_ec_example(), "  - n: 2")
    for name, first, second in (("equal", "2", "2"), ("down", "3", "1")):
        data = _ec_example().replace("  - n: 2\n", "  - n: %s\n" % second)
        data = data.replace("  - n: 1\n", "  - n: %s\n" % first, 1)
        _wout(tmp, data, second_line, "step-number", name)


def case_walk_action_out(tmp):
    data = _ec_example().replace("    action: click\n", "    action: hover\n")
    _wout(tmp, data, _line_of(data, "    action: hover"), "action", "hover")
    data = _ec_example().replace("    action: click\n", "")
    _wout(tmp, data, _line_of(data, "  - n: 2"), "action", "absent")
    data = _ec_example().replace("    action: click\n", "    action: click\n    hover: x\n")
    _wout(tmp, data, _line_of(data, "    hover: x"), "step-key", "step-key")


def case_walk_top_key_out(tmp):
    data = _ec_example() + "notes: \"x\"\n"
    _wout(tmp, data, _line_of(data, "notes: \"x\""), "top-key", "notes")
    data = _ec_example() + "steps: []\n"
    _wout(tmp, data, _line_of(data, "steps: []"), "duplicate-key", "twice")
    data = _ec_example().replace("  id: W-001\n", "")
    _wout(tmp, data, 1, "walkthrough", "no-id")
    data = _ec_example().replace("  unit: U-001\n", "  unit: \"U-001\"\n")
    _wout(tmp, data, _line_of(data, "  unit: \"U-001\""), "walkthrough", "quoted-unit")
    data = _ec_example().split("preconditions:\n", 1)[1]
    _wout(tmp, "preconditions:\n" + data, 0, "walkthrough", "no-walkthrough")


def case_walk_block_scalar_out(tmp):
    """A hand-recorded observed text as a block scalar: out of shape, block-scalar, at its line."""
    block = "    result:\n      outcome: differs\n      observed: |\n        Line item details\n"
    data = _step2_last(_ec_example(), block)
    _wout(tmp, data, _line_of(data, "      observed: |"), "block-scalar")


def case_walk_too_large_out(tmp):
    """Above 1 MiB, out of shape, too-large, line 0; at 1 MiB exactly, in shape."""
    head = _ec_example().encode("utf-8")
    pad = WALK_CAP - len(head)
    at_cap = head + b"#" * (pad - 1) + b"\n"
    _eq(len(at_cap), WALK_CAP, "the fixture is 1 MiB")
    _eq(_wshape(tmp, at_cap, "at-cap"), _wok([1, 2], slots=EC_SLOTS), "at the cap")
    _wout(tmp, at_cap + b"\n", 0, "too-large", "above")


def case_walk_stamp_states(tmp):
    """The stamp is read, never refused: none where there is none; ok in its form, EC section 4's own stamp among
    them, page and blob printed; and otherwise out, with the reason, the file in shape."""
    example = _ec_example()
    after_wt = example.index("preconditions:\n")

    def with_stamp(stamp):
        return example[:after_wt] + stamp + example[after_wt:]
    _eq(_wshape(tmp, example, "none")["stamp"], NO_STAMP, "none")
    _eq(_wshape(tmp, with_stamp(_ec_stamp()), "ec")["stamp"],
        {"state": "ok", "page": "docs/guides/place-an-order.md", "blob": "3f6c2a7e0d4b5c1f8a9e2b7d6c5a4f3e2d1c0b9a",
         "reason": None}, "EC's stamp")
    good = "stamp:\n  page: docs/a.md\n  blob: %s\n  at: \"%s\"\n" % (OID_A, AT_1)
    _eq(_wshape(tmp, example + good, "last")["stamp"], {"state": "ok", "page": "docs/a.md", "blob": OID_A,
                                                         "reason": None}, "after captures")
    for name, stamp, reason in (
            ("order", "stamp:\n  page: docs/a.md\n  at: \"%s\"\n  blob: %s\n" % (AT_1, OID_A), "keys"),
            ("extra", good + "  by: me\n", "keys"),
            ("missing", "stamp:\n  page: docs/a.md\n  blob: %s\n" % OID_A, "keys"),
            ("head", good.replace(OID_A, "HEAD"), "blob"),
            ("short-blob", good.replace(OID_A, "abc123"), "blob"),
            ("quoted-page", good.replace("docs/a.md", "\"docs/a.md\""), "page"),
            ("dot-page", good.replace("docs/a.md", "docs/../a.md"), "page"),
            ("plain-at", good.replace("\"%s\"" % AT_1, AT_1), "at"),
            ("bad-at", good.replace(AT_1, "now"), "at"),
            ("indent", good.replace("\n  ", "\n    "), "form"),
            ("comment", good.replace("  blob:", "  # x\n  blob:"), "form"),
            ("trailing", good.replace("docs/a.md\n", "docs/a.md  # page\n"), "form"),
            ("flow", "stamp: { page: docs/a.md }\n", "form"),
            ("empty", "stamp:\n", "form")):
        got = _wshape(tmp, with_stamp(stamp), name)
        _eq((got["shape"], got["stamp"]), ("ok", {"state": "out", "page": None, "blob": None, "reason": reason}),
            name)


STAMP_IN = ("walkthrough:\n"
            "  id: W-001\n"
            "  unit: U-001\n"
            "preconditions: []\n"
            "steps:\n"
            "  - n: 1\n"
            "    action: navigate\n"
            "    target: \"/a\"\n"
            "    result: { outcome: confirmed }\n"
            "  - n: 2\n"
            "    action: click\n"
            "    result:\n"
            "      outcome: differs\n"
            "      # seen by hand\n"
            "      observed: \"x\"\n"
            "    expect: { kind: visible }\n"
            "  - n: 3\n"
            "    action: wait\n"
            "    result: { outcome: blocked, note: \"no env\" }  # by hand\n"
            "captures: []\n")
STAMP_OUT = ("walkthrough:\n"
             "  id: W-001\n"
             "  unit: U-001\n"
             "stamp:\n"
             "  page: docs/a.md\n"
             "  blob: " + OID_A + "\n"
             "  at: \"" + AT_1 + "\"\n"
             "preconditions: []\n"
             "steps:\n"
             "  - n: 1\n"
             "    action: navigate\n"
             "    target: \"/a\"\n"
             "  - n: 2\n"
             "    action: click\n"
             "    expect: { kind: visible }\n"
             "  - n: 3\n"
             "    action: wait\n"
             "captures: []\n")
STAMPED_OK = {"state": "ok", "page": "docs/a.md", "blob": OID_A, "reason": None}


def _stamp(top, page="docs/a.md", blob=OID_A, at=AT_1, wid="W-001"):
    return _wcall("walk-stamp", top, "--page", page, "--blob", blob, "--at", at, wid=wid)


def case_walk_stamp_writes_and_clears(tmp):
    """walk-stamp clears three results -- a flow one, a block one with a comment inside it, and one with a trailing
    comment -- writes the stamp directly after the walkthrough: block, and keeps every other byte; a CRLF file stays
    CRLF. Stamping again with the same values writes nothing."""
    for name, eol in (("lf", "\n"), ("crlf", "\r\n")):
        top = os.path.join(tmp, name)
        _wput(top, STAMP_IN.replace("\n", eol))
        _eq(_wshape(tmp, STAMP_IN, name + "-in"), _wok([1, 2, 3], confirmed=[1], differs=[2], blocked=[3]), "before")
        code, out, err = _stamp(top)
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), {"stamp_line": 4, "cleared": [1, 2, 3]}, name)
        _eq(_wget(top), STAMP_OUT.replace("\n", eol).encode("utf-8"), name + ": every other byte")
        _eq(_wcheck(top), _wok([1, 2, 3], stamp=STAMPED_OK), name + ": read back")
        before = _wstat(top)
        code, out, err = _stamp(top)
        _eq((code, _obj(out), _IO["writes"]), (0, {"stamp_line": 4, "cleared": []}, 0), name + ": again")
        _eq(_wstat(top), before, name + ": not rewritten")


def case_walk_stamp_replaces(tmp):
    """A stamp after steps: is removed, and the one stamp written directly after the walkthrough: block."""
    data = ("walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\n  - n: 1\n    action: wait\n"
            "stamp:\n  page: docs/old.md\n  blob: %s\n  at: \"2026-01-01T00:00:00Z\"\n# the end\n" % ("b" * 40))
    top = os.path.join(tmp, "top")
    _wput(top, data)
    code, out, err = _stamp(top)
    _eq((code, err, _obj(out)), (0, "", {"stamp_line": 4, "cleared": []}))
    _eq(_wget(top).decode("utf-8"),
        "walkthrough:\n  id: W-001\n  unit: U-001\nstamp:\n  page: docs/a.md\n  blob: %s\n  at: \"%s\"\n"
        "steps:\n  - n: 1\n    action: wait\n# the end\n" % (OID_A, AT_1))
    _eq(_wcheck(top), _wok([1], stamp=STAMPED_OK))


def case_walk_record_escapes(tmp):
    """An observed text holding quotes, a backslash, U+202E and a tab is written on one line, after the step's last
    line: " and \\ escaped, U+202E and the tab as \\uXXXX, nothing raw; walk-check counts it, and the read-back
    decodes it to the answer."""
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    text = "a \"b\" \\ c \u202e and\tz"
    code, out, err = _record(top, 1, {"outcome": "differs", "observed": text}, tmp)
    _eq((code, err), (0, ""))
    line = "    result: { outcome: differs, observed: \"a \\\"b\\\" \\\\ c \\u202E and\\u0009z\" }"
    want = _ec_example().replace("    expect: { kind: heading, text: \"New order\" }\n",
                                 "    expect: { kind: heading, text: \"New order\" }\n" + line + "\n")
    _eq(_obj(out), {"n": 1, "line": _line_of(want, line)})
    _eq(_wget(top), want.encode("utf-8"), "the one line, every other byte kept")
    _true("\u202e" not in _wget(top).decode("utf-8") and "\t" not in _wget(top).decode("utf-8"), "nothing raw")
    _eq(_wcheck(top), _wok([1, 2], differs=[1], slots=EC_SLOTS))


def case_walk_record_markup_is_text(tmp):
    """Markup in an observed text is written inside the quotes unchanged: words, never structure."""
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    code, out, err = _record(top, 2, {"outcome": "differs", "observed": "<b>[x](y) {{t}}"}, tmp)
    _eq((code, err), (0, ""))
    line = "    result: { outcome: differs, observed: \"<b>[x](y) {{t}}\" }"
    _eq(_wget(top).decode("utf-8"), _step2_last(_ec_example(), line + "\n"))
    _eq(_obj(out), {"n": 2, "line": _line_of(_step2_last(_ec_example(), line + "\n"), line)})


def case_walk_record_replaces_block_result(tmp):
    """A block result, a comment among its lines, is replaced by one line in its place; the step's other lines, and
    a blocked note, are kept. A step whose last line is the file's, with no line ending, gets the file's."""
    data = STAMP_IN
    top = os.path.join(tmp, "top")
    _wput(top, data)
    code, out, err = _record(top, 2, {"outcome": "confirmed"}, tmp)
    _eq((code, err), (0, ""))
    want = data.replace("    result:\n      outcome: differs\n      # seen by hand\n      observed: \"x\"\n",
                        "    result: { outcome: confirmed }\n")
    _eq(_wget(top).decode("utf-8"), want)
    _eq(_obj(out), {"n": 2, "line": 12})
    code, out, err = _record(top, 3, {"outcome": "blocked", "note": "the env would not start"}, tmp)
    _eq((code, err), (0, ""))
    want = want.replace("    result: { outcome: blocked, note: \"no env\" }  # by hand\n",
                        "    result: { outcome: blocked, note: \"the env would not start\" }\n")
    _eq(_wget(top).decode("utf-8"), want)
    _eq(_wcheck(top), _wok([1, 2, 3], confirmed=[1, 2], blocked=[3]))
    last = "walkthrough:\r\n  id: W-001\r\n  unit: U-001\r\nsteps:\r\n  - n: 1\r\n    action: wait"
    top = os.path.join(tmp, "last")
    _wput(top, last)
    code, out, err = _record(top, 1, {"outcome": "confirmed"}, tmp)
    _eq((code, err, _obj(out)), (0, "", {"n": 1, "line": 7}), "last line")
    _eq(_wget(top).decode("utf-8"), last + "\r\n    result: { outcome: confirmed }\r\n", "last line")


def _record_refused(tmp, answer, name):
    top = os.path.join(tmp, name)
    _wput(top, _ec_example())
    before = _wstat(top)
    code, out, err = _record(top, 2, answer, tmp)
    _refused(code, out, err, WHY_ANSWER)
    _eq(_IO["writes"], 0, name + ": nothing written")
    _eq((_wget(top), _wstat(top)), (_ec_example().encode("utf-8"), before), name + ": untouched")


def case_walk_record_multiline_refused(tmp):
    for k, text in enumerate(("a\nb", "a\rb", "a\u0085b", "a\u2028b", "a\u2029b")):
        _record_refused(tmp, {"outcome": "differs", "observed": text}, "nl-%d" % k)
    _record_refused(tmp, {"outcome": "differs", "observed": "x" * 2001}, "long")
    _record_refused(tmp, "{\"outcome\": \"differs\", \"observed\": \"\\ud800\"}", "surrogate")


def case_walk_record_missing_observed_refused(tmp):
    for k, answer in enumerate(({"outcome": "differs"}, {"outcome": "differs", "observed": ""},
                                {"outcome": "blocked"}, {"outcome": "blocked", "note": ""},
                                {"outcome": "passed"}, {"outcome": "confirmed", "extra": "x"}, ["confirmed"],
                                "{\"outcome\": \"confirmed\", \"outcome\": \"differs\", \"observed\": \"x\"}",
                                "not json", {"outcome": "differs", "observed": 7})):
        _record_refused(tmp, answer, "case-%d" % k)


def case_walk_record_note_on_confirmed_refused(tmp):
    for k, answer in enumerate(({"outcome": "confirmed", "note": "x"}, {"outcome": "differs", "observed": "x",
                                                                         "note": "y"},
                                {"outcome": "blocked", "note": "y", "observed": "x"})):
        _record_refused(tmp, answer, "case-%d" % k)


def case_walk_record_step_absent(tmp):
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    before = _wstat(top)
    code, out, err = _record(top, 3, {"outcome": "confirmed"}, tmp)
    _eq((code, err), (3, ""))
    _eq(_obj(out), {"refused": "step-absent", "line": None, "reason": None})
    _eq((_wget(top), _wstat(top), _IO["writes"]), (_ec_example().encode("utf-8"), before, 0), "untouched")
    data = _ec_example() + "notes: x\n"
    _wput(top, data)
    code, out, err = _record(top, 1, {"outcome": "confirmed"}, tmp)
    _eq((code, err, _obj(out)), (3, "", {"refused": "shape", "line": 20, "reason": "top-key"}), "out of shape")
    _eq(_wget(top), data.encode("utf-8"), "untouched")


NEW_SPEC = {"unit": "U-001", "role": "customer \"admin\"", "environment": "staging \u202e",
            "preconditions": ["catalog seeded", "signed in as \"customer\""],
            "steps": [{"action": "navigate", "target": "/orders/new",
                       "expect": {"kind": "heading", "text": "New order"}},
                      {"action": "click", "target": {"label": "Add \"item\""},
                       "expect": {"kind": "visible", "label": "Item details"}},
                      {"action": "wait", "target": "", "expect": {"kind": "visible"}}]}
NEW_TEXT = ("walkthrough:\n"
            "  id: U-001\n"
            "  unit: U-001\n"
            "  role: \"customer \\\"admin\\\"\"\n"
            "  environment: \"staging \\u202E\"\n"
            "preconditions:\n"
            "  - \"catalog seeded\"\n"
            "  - \"signed in as \\\"customer\\\"\"\n"
            "steps:\n"
            "  - n: 1\n"
            "    action: navigate\n"
            "    target: \"/orders/new\"\n"
            "    expect: { kind: \"heading\", text: \"New order\" }\n"
            "  - n: 2\n"
            "    action: click\n"
            "    target: { label: \"Add \\\"item\\\"\" }\n"
            "    expect: { kind: \"visible\", label: \"Item details\" }\n"
            "  - n: 3\n"
            "    action: wait\n"
            "    target: \"\"\n"
            "    expect: { kind: \"visible\" }\n")


def case_walk_new_canonical(tmp):
    """walk-new writes the canonical file -- quotes and a bidirectional control escaped, an object target as a flow
    mapping -- that walk-check reads in shape; the walkthroughs directory is made where absent; a second walk-new is
    refused, exists, the file as the first left it."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    src = _json_file(tmp, NEW_SPEC)
    code, out, err = _wcall("walk-new", top, "--from", src, wid="U-001")
    _eq((code, err), (0, ""))
    _eq(_obj(out), {"created": True, "steps": [1, 2, 3]})
    _eq(_wget(top, "U-001").decode("utf-8"), NEW_TEXT, "the canonical file")
    _eq(_wcheck(top, "U-001"), _wok([1, 2, 3], wid="U-001"))
    _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR, WALK_DIR))), ["U-001.yml"], "no file left beside it")
    before = _wstat(top, "U-001")
    code, out, err = _wcall("walk-new", top, "--from", src, wid="U-001")
    _eq((code, err), (3, ""))
    _eq(_obj(out), {"refused": "exists", "line": None, "reason": None})
    _eq((_wget(top, "U-001").decode("utf-8"), _wstat(top, "U-001")), (NEW_TEXT, before), "the first file stands")
    spec = dict(NEW_SPEC, preconditions=[])
    code, out, err = _wcall("walk-new", top, "--from", _json_file(tmp, spec, "none.json"), wid="U-002")
    _eq((code, err), (0, ""), "no preconditions")
    _true("\npreconditions: []\nsteps:\n" in _wget(top, "U-002").decode("utf-8"), "preconditions: []")


def case_walk_new_from_refused(tmp):
    """A --from file outside its class -- a sixth verb, a line break, a string above 500 characters, an expect with
    no kind, a key outside its class or one YAML reads as no string, an extra key, no step, above 200 steps, a unit
    YAML reads as no string, written plain as it is (null, 123, true) -- is exit 2, and nothing is made, the
    walkthroughs directory included."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    step = NEW_SPEC["steps"][0]

    def steps(*s):
        return dict(NEW_SPEC, steps=list(s))
    for k, spec in enumerate((
            steps(dict(step, action="hover")), steps(dict(step, target="a\nb")), steps(dict(step, target="x" * 501)),
            steps(dict(step, expect={"text": "x"})), steps(dict(step, expect={"kind": "x", "Text": "y"})),
            steps(dict(step, target={"y": "10"})), steps(dict(step, note="x")), steps(dict(step, target=["a"])),
            steps(dict(step, expect={"kind": 1})), steps(), steps(*([step] * 201)), dict(NEW_SPEC, unit="../x"),
            dict(NEW_SPEC, unit="null"), dict(NEW_SPEC, unit="123"), dict(NEW_SPEC, unit="true"),
            dict(NEW_SPEC, role="a\u2028b"), dict(NEW_SPEC, preconditions="x"), dict(NEW_SPEC, extra=1),
            {k2: v for k2, v in NEW_SPEC.items() if k2 != "environment"})):
        code, out, err = _wcall("walk-new", top, "--from", _json_file(tmp, spec, "s%d.json" % k), wid="U-001")
        _refused(code, out, err, WHY_STEPS_FILE)
        _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), "%d: nothing made" % k)
    code, out, err = _wcall("walk-new", top, "--from", _json_file(tmp, steps(*([step] * 200)), "max.json"),
                            wid="U-001")
    _eq((code, err), (0, ""), "200 steps")


def case_walk_append_after_last(tmp):
    """Steps 3 and 4 go after step 2's last line, before captures:, at the existing entries' indents; captures stay
    byte for byte; a CRLF file takes CRLF lines; a steps block ending the file with no line ending gets one."""
    add = {"steps": [{"action": "type", "target": {"label": "Qty"}, "expect": {"kind": "value", "text": "2"}},
                     {"action": "select", "target": "#size", "expect": {"kind": "selected"}}]}
    added = ("  - n: 3\n"
             "    action: type\n"
             "    target: { label: \"Qty\" }\n"
             "    expect: { kind: \"value\", text: \"2\" }\n"
             "  - n: 4\n"
             "    action: select\n"
             "    target: \"#size\"\n"
             "    expect: { kind: \"selected\" }\n")
    src = _json_file(tmp, add)
    for name, eol in (("lf", "\n"), ("crlf", "\r\n")):
        top = os.path.join(tmp, name)
        _wput(top, _ec_example().replace("\n", eol))
        code, out, err = _wcall("walk-append", top, "--from", src)
        _eq((code, err), (0, ""), name)
        _eq(_obj(out), {"appended": [3, 4]}, name)
        want = _step2_last(_ec_example(), added).replace("\n", eol)
        _eq(_wget(top), want.encode("utf-8"), name + ": captures byte-equal")
        _eq(_wcheck(top), _wok([1, 2, 3, 4], slots=EC_SLOTS), name)
    top = os.path.join(tmp, "deep")
    data = "walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\n-   n: 7\n    action: wait"
    _wout(tmp, data, 5, "indent", "column-0")
    data = "walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\n    -   n: 7\n        action: wait"
    _wput(top, data)
    code, out, err = _wcall("walk-append", top, "--from", src)
    _eq((code, err, _obj(out)), (0, "", {"appended": [8, 9]}), "no line ending")
    _eq(_wget(top).decode("utf-8"),
        data + "\n    -   n: 8\n        action: type\n        target: { label: \"Qty\" }\n"
        "        expect: { kind: \"value\", text: \"2\" }\n    -   n: 9\n        action: select\n"
        "        target: \"#size\"\n        expect: { kind: \"selected\" }\n", "the indents of the entries there")


def case_walk_append_no_steps(tmp):
    src = _json_file(tmp, {"steps": [NEW_SPEC["steps"][0]]})
    for name, data in (("absent", "walkthrough:\n  id: W-001\n  unit: U-001\n"),
                       ("flow", "walkthrough:\n  id: W-001\n  unit: U-001\nsteps: []\n"),
                       ("null", "walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\ncaptures: []\n")):
        top = os.path.join(tmp, name)
        _wput(top, data)
        code, out, err = _wcall("walk-append", top, "--from", src)
        _eq((code, err), (3, ""), name)
        _eq(_obj(out), {"refused": "no-steps", "line": None, "reason": None}, name)
        _eq(_wget(top), data.encode("utf-8"), name + ": untouched")
    top = os.path.join(tmp, "full")
    _wput(top, "walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\n"
          + "".join("  - n: %d\n    action: wait\n" % k for k in range(1, 200)))
    code, out, err = _wcall("walk-append", top, "--from", _json_file(tmp, {"steps": [NEW_SPEC["steps"][0]] * 2}))
    _eq((code, err, _obj(out)), (3, "", {"refused": "too-many-steps", "line": None, "reason": None}), "201 steps")


def case_walk_symlink_refused(tmp):
    """A symbolic link at the walkthroughs directory, or at the walkthrough, is refused, never followed: exit 2,
    nothing read or written, the link's target untouched."""
    elsewhere = os.path.join(tmp, "elsewhere")
    _wput(elsewhere, _ec_example())
    answer = _json_file(tmp, {"outcome": "confirmed"}, "answer.json")
    steps = _json_file(tmp, {"steps": [NEW_SPEC["steps"][0]]}, "steps.json")
    new = _json_file(tmp, NEW_SPEC, "new.json")
    for name, why in (("file", WHY_WALK_FILE), ("dir", WHY_WALK_DIR)):
        top = os.path.join(tmp, name)
        os.makedirs(os.path.join(top, BACKLOG_DIR, WALK_DIR))
        if name == "file":
            os.symlink(_wpath(elsewhere), _wpath(top))
        else:
            os.rmdir(os.path.join(top, BACKLOG_DIR, WALK_DIR))
            os.symlink(os.path.join(elsewhere, BACKLOG_DIR, WALK_DIR), os.path.join(top, BACKLOG_DIR, WALK_DIR))
        argvs = [["walk-check"], ["walk-stamp", "--page", "docs/a.md", "--blob", OID_A, "--at", AT_1],
                 ["walk-record", "--n", "1", "--answer", answer], ["walk-append", "--from", steps]]
        if name == "dir":
            argvs.append(["walk-new", "--from", new])
        for argv in argvs:
            code, out, err = _call([argv[0], "--repo", top, "--id", "W-001"] + argv[1:])
            _refused(code, out, err, why)
            _eq((_IO["reads"], _IO["writes"]), (0, 0), "%s %s: nothing read or written" % (name, argv[0]))
    _eq(_wget(elsewhere), _ec_example().encode("utf-8"), "the link's target")
    _eq(os.listdir(os.path.join(elsewhere, BACKLOG_DIR, WALK_DIR)), ["W-001.yml"], "nothing made there")


def case_walk_bad_args(tmp):
    """Every walk verb's argument outside its class, a flag twice or as --flag=value, or a flag missing: exit 2, the
    flag named, nothing read, run or written."""
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    before = _wstat(top)
    answer = _json_file(tmp, {"outcome": "confirmed"}, "answer.json")
    stamp = ["--page", "docs/a.md", "--blob", OID_A, "--at", AT_1]

    def argv(verb, *rest, wid="W-001"):
        return [verb, "--repo", top, "--id", wid] + list(rest)
    for args, why in (
            (argv("walk-check", wid="../x"), WHY_ID), (argv("walk-check", wid="W-001\n"), WHY_ID),
            (argv("walk-record", "--n", "0", "--answer", answer), WHY_N),
            (argv("walk-record", "--n", "x", "--answer", answer), WHY_N),
            (argv("walk-record", "--n", "01", "--answer", answer), WHY_N),
            (argv("walk-stamp", *stamp[:3], "zz", *stamp[4:]), WHY_BLOB_ARG),
            (argv("walk-stamp", *stamp[:5], "now"), WHY_AT),
            (argv("walk-stamp", *stamp[:5], "2026-11-17 14:03:09Z"), WHY_AT),
            (argv("walk-stamp", "--page", "a/../b.md", *stamp[2:]), WHY_PAGE),
            (argv("walk-record", "--n", "1", "--answer", "relative.json"), WHY_ANSWER_PATH),
            (argv("walk-append", "--from", "relative.json"), WHY_STEPS_PATH),
            (argv("walk-new", "--from", answer, wid="null"), WHY_WALK_ID),
            (argv("walk-new", "--from", answer, wid="2026-11-18"), WHY_WALK_ID),
            (argv("walk-stamp", *stamp, "--at", AT_1), WHY_USAGE),
            (argv("walk-stamp", *stamp[:4]), WHY_USAGE),
            (argv("walk-record", "--n=1", "--answer", answer), WHY_USAGE),
            (argv("walk-record", "--answer", answer), WHY_USAGE),
            (argv("walk-check", "--status", "x"), WHY_USAGE),
            (["walk-check", "--repo", top, "--id", "W-001", "--id", "W-002"], WHY_USAGE),
            (["walk-check", "--repo", top], WHY_USAGE),
            (["walk-check", "--id", "W-001"], WHY_USAGE)):
        code, out, err = _call(args)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (args[3:],))
    _eq((_wget(top), _wstat(top)), (_ec_example().encode("utf-8"), before), "untouched")


def case_walk_changed_while_reading(tmp):
    """Another writer changes the walkthrough after a walk verb read it: the last look before the rename sees it,
    exit 3, changed-while-reading, that writer's bytes stand and no new file is left beside them."""
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    theirs = (_ec_example() + "# theirs\n").encode("utf-8")
    calls = []
    real = _walk_read

    def racing(*args):
        got = real(*args)
        if not calls:
            _wput(top, theirs)
        calls.append(args)
        return got
    code, out, err = _with("_walk_read", racing, lambda: _record(top, 1, {"outcome": "confirmed"}, tmp))
    _eq((code, err), (3, ""))
    _eq(_obj(out), {"refused": "changed-while-reading", "line": None, "reason": None})
    _eq(_wget(top), theirs, "the other writer's change stands")
    _eq(os.listdir(os.path.join(top, BACKLOG_DIR, WALK_DIR)), ["W-001.yml"], "no new file left")


def case_walk_changed_after_write(tmp):
    """Another writer replaces the walkthrough after the rename: the read-back finds bytes the verb did not write,
    exit 2 with the walkthrough's read-back text, and those bytes stand."""
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    theirs = (_ec_example() + "# theirs\n").encode("utf-8")
    calls = []
    real = _walk_read

    def racing(*args):
        if len(calls) == 1:  # the read-back after the write
            _wput(top, theirs)
        calls.append(args)
        return real(*args)
    code, out, err = _with("_walk_read", racing, lambda: _stamp(top))
    _refused(code, out, err, WHY_WALK_RACED)
    _eq(_wget(top), theirs, "not overwritten")


def case_walk_counts(tmp):
    """walk-check counts, never prints: a differs with no observed text or an empty one, a blocked with no note, a
    slot outside the unit-id class or none, an after_step that is no step number; ids outside the class print null."""
    data = ("walkthrough:\n  id: W 001\n  unit: U-001\n"
            "steps:\n"
            "  - n: 1\n    action: wait\n    result: { outcome: differs }\n"
            "  - n: 2\n    action: wait\n    result: { outcome: differs, observed: \"\" }\n"
            "  - n: 3\n    action: wait\n    result:\n      outcome: differs\n      observed: ~\n"
            "  - n: 5\n    action: wait\n    result: { outcome: blocked }\n"
            "  - n: 9\n    action: wait\n    result: { outcome: blocked, note: \"no env\" }\n"
            "  - n: 10\n    action: 'click'\n"
            "captures:\n"
            "  - { slot: a b, after_step: 1 }\n"
            "  - slot: img-1\n    after_step: x\n"
            "  - { shows: \"x\" }\n"
            "  - { slot: \"img-2\", after_step: 9 }\n")
    _eq(_wshape(tmp, data), _wok([1, 2, 3, 5, 9, 10], differs=[1, 2, 3], blocked=[5, 9], dno=[1, 2, 3], bnn=[5],
                                 slots=[{"slot": "img-1", "after_step": None}, {"slot": "img-2", "after_step": 9}],
                                 outside=2, wid=None))
    at = _line_of(data, "  - { shows: \"x\" }")
    _wout(tmp, data.replace("  - { shows: \"x\" }\n", "  - { shows: [x] }\n"), at, "capture", "flow-value")
    _wout(tmp, data.replace("  - { shows: \"x\" }\n", "  - x\n"), at, "capture", "scalar")
    _wout(tmp, data.replace("  - { shows: \"x\" }\n", "  - { slot: a, slot: b }\n"), at, "duplicate-key", "dup")


def case_id_class_matches_walkthrough_flag(tmp):
    """id-class answers, reading and running nothing, whether a value is in the unit-id class and in edit's
    --walkthrough class, and its walkthrough answer is the one edit's argument test gives for each value: every form
    YAML reads as no string refused, every string near one taken."""
    top = _repo(tmp, MINI)
    for v in NON_STRING_IDS + STRING_IDS + ("../x", "x y", "", "U-001\n"):
        code, out, err = _call(["id-class", "--id", v])
        _eq((code, err), (0, ""), repr(v))
        _eq(_obj(out), {"unit_id": _unit_id(v), "walkthrough": v in STRING_IDS}, repr(v))
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % v)
        code, out, err = _edit(top, "U-001", "missing", walkthrough=v)
        _eq(code == 2 and err == "backlog-lines: not run (%s)\n" % WHY_WALKTHROUGH, v not in STRING_IDS,
            "%r: edit --walkthrough agrees" % v)


def case_id_class_bad_args(tmp):
    """id-class takes one --id and nothing else."""
    for argv in (["id-class"], ["id-class", "--id", "a", "--id", "b"], ["id-class", "--id=a"],
                 ["id-class", "--repo", tmp, "--id", "a"], ["id-class", "--id"]):
        code, out, err = _call(argv)
        _refused(code, out, err, WHY_USAGE)


def case_walk_stamp_page_bounded(tmp):
    """A stamp's page above 4,096 bytes reads out of its form, reason page, and walk-check prints none of it; one of
    4,096 bytes reads ok. walk-stamp refuses such a --page before anything is read, and takes one of 4,096 bytes."""
    at_cap = "docs/" + "a" * (STAMP_PAGE_CAP - len("docs/.md")) + ".md"
    over = at_cap.replace("docs/", "docs/b", 1)
    _eq((len(at_cap), len(over)), (STAMP_PAGE_CAP, STAMP_PAGE_CAP + 1), "the fixtures' lengths")
    example = _ec_example()
    after = example.index("preconditions:\n")

    def with_page(page):
        stamp = "stamp:\n  page: %s\n  blob: %s\n  at: \"%s\"\n" % (page, OID_A, AT_1)
        return example[:after] + stamp + example[after:]
    _eq(_wshape(tmp, with_page(at_cap), "cap")["stamp"], {"state": "ok", "page": at_cap, "blob": OID_A, "reason": None})
    top = os.path.join(tmp, "over")
    _wput(top, with_page(over))
    code, out, err = _wcall("walk-check", top)
    _eq((code, err, _obj(out)["stamp"]), (0, "", {"state": "out", "page": None, "blob": None, "reason": "page"}))
    _true("b" + "a" * 64 not in out and len(out) < 2000, "nothing of the page printed")
    code, out, err = _stamp(top, page=over)
    _refused(code, out, err, WHY_PAGE)
    _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "--page above the cap: nothing read, run or written")
    code, out, err = _stamp(top, page=at_cap)
    _eq((code, err, _obj(out)), (0, "", {"stamp_line": _line_of(example, "preconditions:"), "cleared": []}),
        "--page at the cap")
    _eq(_wcheck(top)["stamp"], {"state": "ok", "page": at_cap, "blob": OID_A, "reason": None}, "restamped")


def case_walk_flow_duplicate_key_out(tmp):
    """A key twice in a flow mapping -- an expect's, a target's, one nested, one with no value, a preconditions
    item's, a quoted key with no space after its colon -- is out of shape, duplicate-key, at its line, as the same
    pair in a block mapping is. Keys are one by their text, never by the value YAML would resolve them to: a quoted
    key and a plain one of the same text are one, 1 and "1" are one, and every key whose text is null, Null, NULL or
    ~ is one, in a flow mapping or a block one; yes and true are two. A key repeated in two mappings, a value repeated
    in a list, and quoted keys with no space after their colons are in shape; and a stamp holding a key twice is
    read, out of its form, never refused."""
    expect2 = "    expect: { kind: visible, label: \"Item details\" }"
    target2 = "    target: { label: \"Add item\" }"
    for name, old, new in (("expect", expect2, "    expect: { kind: visible, kind: hidden }"),
                           ("quoted", target2, "    target: { label: \"Add item\", \"label\": x }"),
                           ("nested", target2, "    target: { within: { role: dialog, role: x } }"),
                           ("no-value", target2, "    target: { label, label }"),
                           ("precondition", "  - \"catalog seeded\"", "  - { seeded: yes, seeded: no }"),
                           ("compact", expect2, "    expect: {\"kind\":visible,\"kind\":hidden}"),
                           ("by-text", target2, "    target: { 1: a, \"1\": b }"),
                           ("null-flow", target2, "    target: { ~: a, \"null\": b }"),
                           ("null-block", target2, "    target:\n      null: a\n      Null: b")):
        data = _ec_example().replace(old + "\n", new + "\n")
        _wout(tmp, data, _line_of(data, new.split("\n")[-1]), "duplicate-key", name)
    for name, old, new in (("apart", target2, "    target: { label: \"Add item\", within: { label: x } }"),
                           ("in-a-list", target2, "    target: { label: [a, a] }"),
                           ("compact-two", expect2, "    expect: {\"kind\":1,\"count\":1}"),
                           ("compact-same-value", target2, "    target: {\"label\":Add,\"role\":Add}"),
                           ("not-by-value", target2, "    target: { yes: a, true: b }")):
        _eq(_wshape(tmp, _ec_example().replace(old + "\n", new + "\n"), name)["shape"], "ok", name)
    got = _wshape(tmp, _ec_example() + "stamp: { page: docs/a.md, page: docs/b.md }\n", "stamp")
    _eq((got["shape"], got["stamp"]["state"], got["stamp"]["reason"]), ("ok", "out", "form"), "stamp")


def case_walk_too_large_and_overflow(tmp):
    """Each writing verb refuses, exit 3, too-large, writing nothing, where the file it would write is above 1 MiB:
    walk-stamp, walk-record and walk-append on a file 40 bytes under the cap, and walk-new on 200 steps whose escaped
    strings pass it, nothing made. walk-append refuses too-many-steps where a step number would pass 999,999,999."""
    head = _ec_example().encode("utf-8")
    near = head + b"#" * (WALK_CAP - len(head) - 41) + b"\n"
    _eq(len(near), WALK_CAP - 40, "the fixture is 40 bytes under the cap")
    one = _json_file(tmp, {"steps": [NEW_SPEC["steps"][0]]}, "one.json")
    too_large = {"refused": "too-large", "line": None, "reason": None}
    for name, call in (("stamp", lambda top: _stamp(top)),
                       ("record", lambda top: _record(top, 1, {"outcome": "differs", "observed": "x" * 100}, tmp)),
                       ("append", lambda top: _wcall("walk-append", top, "--from", one))):
        top = os.path.join(tmp, name)
        _wput(top, near)
        _eq(_wcheck(top)["shape"], "ok", name + ": in shape before")
        before = _wstat(top)
        code, out, err = call(top)
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", too_large, 0), name)
        _eq((_wget(top), _wstat(top)), (near, before), name + ": untouched")
    bidi = "\u202e" * STEP_TEXT_CAP
    big = _json_file(tmp, dict(NEW_SPEC, steps=[{"action": "click", "target": bidi,
                                                 "expect": {"kind": bidi, "text": bidi}}] * STEPS_CAP),
                     "big.json", ascii=False)
    _true(os.path.getsize(big) <= STEPS_FILE_CAP, "the --from file is in its class")
    top = os.path.join(tmp, "new")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    code, out, err = _wcall("walk-new", top, "--from", big, wid="U-001")
    _eq((code, err, _obj(out), _IO["writes"]), (3, "", too_large, 0), "walk-new")
    _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), "walk-new: nothing made")
    data = "walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\n  - n: 999999999\n    action: wait\n"
    top = os.path.join(tmp, "overflow")
    _wput(top, data)
    code, out, err = _wcall("walk-append", top, "--from", one)
    _eq((code, err, _obj(out)), (3, "", {"refused": "too-many-steps", "line": None, "reason": None}), "overflow")
    _eq(_wget(top), data.encode("utf-8"), "overflow: untouched")


def case_walk_whitespace_is_no_text(tmp):
    """Whitespace alone is no observed text and no note: walk-record refuses such an answer, exit 2, the answer file
    outside its class; and walk-check counts a recorded one -- double- or single-quoted, an escape among it -- in
    differs_no_observed or blocked_no_note, while text with spaces around it counts as text."""
    for k, answer in enumerate(({"outcome": "differs", "observed": "   "}, {"outcome": "differs", "observed": "\t"},
                                {"outcome": "blocked", "note": " \u3000 \u00a0"})):
        _record_refused(tmp, answer, "blank-%d" % k)
    data = ("walkthrough:\n  id: W-001\n  unit: U-001\nsteps:\n"
            "  - n: 1\n    action: wait\n    result: { outcome: differs, observed: \"   \" }\n"
            "  - n: 2\n    action: wait\n    result: { outcome: differs, observed: \"\\t\\u00A0 \" }\n"
            "  - n: 3\n    action: wait\n    result:\n      outcome: blocked\n      note: '  '\n"
            "  - n: 4\n    action: wait\n    result: { outcome: differs, observed: \" x \" }\n"
            "  - n: 5\n    action: wait\n    result: { outcome: blocked, note: \" why \" }\n")
    _eq(_wshape(tmp, data), _wok([1, 2, 3, 4, 5], differs=[1, 2, 4], blocked=[3, 5], dno=[1, 2], bnn=[3]))


def case_constants_assigned_once(tmp):
    """Every module-level constant -- each WHY_ text, each class, each REASONS tuple, any name in capitals -- is
    assigned once in the whole script, its self-test included, so no later assignment replaces an earlier one's
    value unseen, as a second WHY_BLOB once replaced export's line with walk-stamp's."""
    import ast
    import collections
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    counts = collections.Counter()

    def scan(body):  # module level, through if, try and with blocks, never into a function or a class
        for node in body:
            targets = (node.targets if isinstance(node, ast.Assign)
                       else [node.target] if isinstance(node, (ast.AnnAssign, ast.AugAssign)) else [])
            for target in targets:
                for name in ast.walk(target):
                    if isinstance(name, ast.Name) and re.fullmatch(r"[A-Z][A-Z0-9_]*", name.id):
                        counts[name.id] += 1
            for field in ("body", "orelse", "finalbody", "handlers"):
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    scan(getattr(node, field, None) or [])
    scan(tree.body)
    _eq(sorted(name for name, n in counts.items() if n > 1), [], "the constants assigned twice")
    _true(all(name in counts for name in ("WHY_BLOB", "WHY_BLOB_ARG", "WHY_UNDO", "REASONS", "WALK_REASONS",
                                          "STAMP_REASONS", "UNIT_ID_RE", "STAMP_AT_RE", "X_RE")), "the scan sees them")


def case_export_blob_line_pinned(tmp):
    """export's exit-2 line for a blob not as its listing named it -- a commit whose tree lists a tree as a file -- is
    the text it has had since it shipped, byte for byte: a literal here, never the constant, which a second
    assignment once replaced. docs-verify.md's DOCS_VERIFY_EXPORT stop quotes the script's one stderr line by the
    opening every such line has, which main writes."""
    top, oid = _src(tmp, {"a.txt": b"a\n"})
    tree_oid = _fx(top, "rev-parse", oid + "^{tree}").strip()
    raw = b"100644 a.txt\0" + bytes.fromhex(tree_oid)
    crafted = _fx(top, "commit-tree", "-m", "a tree as a file",
                  _fx_in(top, raw, "hash-object", "-t", "tree", "-w", "--literally", "--stdin").strip()).strip()
    d, out, man = _xdir(tmp)
    code, stdout, err = _export(top, crafted, out, man, "--whole")
    _eq((code, stdout, err),
        (2, "", "backlog-lines: not run (git did not give a blob of the commit as its listing named it)\n"))
    with open(DV_PATH, encoding="utf-8") as fh:
        stop = [ln for ln in fh.read().split("\n")
                if "`DOCS_VERIFY_EXPORT: backlog-lines.py export could not run" in ln]
    _eq(len(stop), 1, "docs-verify.md gives the export stop once")
    _true("<its one stderr line, where it is one line opening backlog-lines: not run (" in stop[0],
          "the stop quotes the line by its opening")
    _true(err.startswith("backlog-lines: not run ("), "the line opens so")


def case_capture_export_line_pinned(tmp):
    """docs-capture.md's DOCS_CAPTURE_EXPORT stop in its first form -- /docs-capture's Phase 5, where export could not
    run on a clone -- quotes the script's one stderr line by the opening every such line has, which main writes, as
    docs-verify.md's DOCS_VERIFY_EXPORT does: the file is read as case_export_blob_line_pinned reads that one, on the
    same crafted commit, whose tree lists a tree as a file, so the line and the script's text change together."""
    top, oid = _src(tmp, {"a.txt": b"a\n"})
    tree_oid = _fx(top, "rev-parse", oid + "^{tree}").strip()
    raw = b"100644 a.txt\0" + bytes.fromhex(tree_oid)
    crafted = _fx(top, "commit-tree", "-m", "a tree as a file",
                  _fx_in(top, raw, "hash-object", "-t", "tree", "-w", "--literally", "--stdin").strip()).strip()
    d, out, man = _xdir(tmp)
    code, stdout, err = _export(top, crafted, out, man, "--whole")
    _eq((code, stdout), (2, ""), "export could not run on the crafted commit")
    with open(DC_PATH, encoding="utf-8") as fh:
        stop = [ln for ln in fh.read().split("\n")
                if "`DOCS_CAPTURE_EXPORT: backlog-lines.py export could not run" in ln]
    _eq(len(stop), 1, "docs-capture.md gives the export stop's first form once")
    _true("<its one stderr line, where it is one line opening backlog-lines: not run (" in stop[0],
          "the stop quotes the line by its opening")
    _true(err.startswith("backlog-lines: not run (") and err.count("\n") == 1 and err.endswith(")\n"),
          "the line opens so, on one line")


def case_walk_many_keys_read_in_time(tmp):
    """The reader's cost grows with the file, never with the square of a mapping's keys: 20,000 distinct keys in a
    block mapping, 20,000 in one flow mapping, and 5,000 steps whose results hold whitespace alone, each read within
    10 seconds -- a bound loose enough for a loaded machine, where a quadratic key test takes minutes -- and the null
    words still one key at the end of such a mapping."""
    head = "walkthrough:\n  id: W-001\n  unit: U-001\n"
    block = "".join("  k%d: v\n" % k for k in range(20000))
    flow = "  environment: { " + ", ".join("k%d: v" % k for k in range(20000)) + " }\n"
    steps = "steps:\n" + "".join("  - n: %d\n    action: wait\n    result: { outcome: differs, observed: \"  \" }\n" % k
                                 for k in range(1, 5001))
    for name, data, want in (("block", head + block, None), ("flow", head + flow, None),
                             ("steps", head + steps, list(range(1, 5001))),
                             ("null-words", head + block + "  null: a\n  Null: b\n", 20005)):
        started = time.monotonic()
        got = _wshape(tmp, data, name)
        took = time.monotonic() - started
        _true(took < 10, "%s: read in %.1f seconds, within 10" % (name, took))
        if isinstance(want, int):
            _eq(got, {"shape": "out", "line": want, "reason": "duplicate-key"}, name)
        else:
            _eq(got["shape"], "ok", name)
            if want:
                _eq((got["steps"], got["differs_no_observed"]), (want, want), name)


def case_walk_shape_paragraph_pinned(tmp):
    """EC section 4's shape paragraph names, in its out-of-shape list, exactly the reasons the walkthrough reader
    gives; they are the backlog's line reasons less its four of structure, with the walkthrough's own."""
    sec = _ec_section(4)
    at = sec.index(WALK_LEAD)
    bullet = next(ln for ln in sec[at:].split("\n") if ln.startswith("- **Out of shape**"))
    words = [w for group in re.findall(r"\((`[a-z][a-z-]*`(?:, `[a-z][a-z-]*`)*)\)", bullet)
             for w in re.findall(r"`([a-z][a-z-]*)`", group)]
    _eq(sorted(words), sorted(WALK_REASONS), "the paragraph's reasons")
    _eq(len(set(WALK_REASONS)), len(WALK_REASONS), "no reason twice")
    _eq(sorted(set(REASONS) - set(WALK_REASONS)), ["entry-opener", "status", "units-not-block", "units-twice"],
        "the backlog's structure reasons alone are not the walkthrough's")


def case_slot_comment_pinned(tmp):
    """The image-slot comment is page text a program matches: unit-brief section 3.3's step 5 gives it, once, as
    the line doc-writer writes, and docs-verify.md's slot program, which /docs-verify runs at its walk to find the
    slots a page carries, holds its opening as a Python literal, once -- the program building the whole line from it
    and the slot -- so a reword of either side turns the build red rather than leaving every slot unasked. Run from
    that file's own bytes on a fixture page, the program counts the lines that are the comment once the spaces, tabs
    and CR around it are set aside, so a slot inside an indented list item is found; it prints the count and exits 0
    only where the count is one -- printing `filled` in place of 1 where the line after the comment, set aside so
    too, opens with `![` and ends with `)`, an image already placed, and 1 where it holds more after the `)`, opens
    otherwise, is blank, or no line follows. No other command or reference
    holds a program that matches it: docs-write.md and backlog-run.md hold the literal nowhere."""
    with open(UB_PATH, encoding="utf-8") as fh:
        ub = fh.read()
    sec = ub[ub.index("\n### 3.3 "):ub.index("\n### 3.4 ")]
    step5 = next(p for p in sec.split("\n\n") if p.startswith("**Step 5 "))
    _eq(step5.count("`" + SLOT_COMMENT + "<slot> -->`"), 1, "section 3.3 step 5 gives the slot comment once")
    _eq(step5.count(SLOT_COMMENT), 1, "and the opening nowhere else in that step")
    literal = '"' + SLOT_COMMENT + '"'
    with open(DV_PATH, encoding="utf-8") as fh:
        dv = fh.read()
    _eq(dv.count(literal), 1, "docs-verify's slot program holds the opening's literal, once")
    at = dv.index(literal)
    start, end = dv.rfind("python3 -I -c '", 0, at), dv.find("'", at)
    _true(start != -1 and "'" not in dv[start + len("python3 -I -c '"):at] and end != -1,
          "the literal stands inside a python3 -I -c program")
    _true(dv[at:end].startswith(literal + " + sys.argv[2] + \" -->\""), "the program builds the whole line from it")
    # The program, run from docs-verify.md's own bytes: a line matches where it is the comment once the spaces, tabs
    # and CR around it are set aside -- a slot inside a list item is indented -- and exactly one line must match; the
    # count it prints tells no comment (0) from a comment on more than one line. A comment found once whose next line,
    # set aside so too, is an image's reference -- opening with ![ and ending with ) -- prints filled, still exit 0; a
    # next line holding text after the ), and a comment on the file's last line, print 1. So do a prose line ending in
    # ), a line opening ! and not ![, text before an image, and an image a blank line below the comment: the image
    # must open the next line.
    program = dv[start + len("python3 -I -c '"):end]
    page = os.path.join(tmp, "slots.md")
    with open(page, "w", encoding="utf-8", newline="") as fh:
        fh.write("---\nunit: U-1\n---\n1. Open it.\n\n   " + SLOT_COMMENT + "a -->\n\t" + SLOT_COMMENT + "b -->  \r\n"
                 + SLOT_COMMENT + "c -->\n" + SLOT_COMMENT + "d --> and text\n  " + SLOT_COMMENT + "e -->\n"
                 + SLOT_COMMENT + "e -->\n"
                 + SLOT_COMMENT + "g -->\n![alt](../assets/x.png)\n"
                 + "  " + SLOT_COMMENT + "h -->\n  ![a](b)  \r\n"
                 + SLOT_COMMENT + "i -->\n![a](b) trailing\n"
                 + SLOT_COMMENT + "k -->\nClick **Save** (top right)\n"
                 + SLOT_COMMENT + "l -->\n!note (see below)\n"
                 + SLOT_COMMENT + "m -->\n\n![a](b)\n"
                 + SLOT_COMMENT + "n -->\nSee ![a](b)\n"
                 + SLOT_COMMENT + "j -->")
    got = {}
    for slot in ("a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "n"):
        ran = subprocess.run([sys.executable, "-I", "-c", program, page, slot], capture_output=True)
        got[slot] = (ran.returncode, ran.stdout.decode("utf-8", "replace").strip())
    _eq(got, {"a": (0, "1"), "b": (0, "1"), "c": (0, "1"), "d": (1, "0"), "e": (1, "2"), "f": (1, "0"),
              "g": (0, "filled"), "h": (0, "filled"), "i": (0, "1"), "j": (0, "1"),
              "k": (0, "1"), "l": (0, "1"), "m": (0, "1"), "n": (0, "1")},
        "indented, tab-led, CRLF and column-0 comments match; text beside one, or none, prints 0; two of one prints 2;"
        " an image's line after one prints filled, indented and CRLF too; text after the image, or no next line, 1;"
        " a prose line ending in ), a ! line not opening ![, an image a blank line below, and text before an image,"
        " each 1")
    for path in (DW_PATH, BR_PATH):
        with open(path, encoding="utf-8") as fh:
            _eq(fh.read().count(literal), 0, "%s holds the literal nowhere" % os.path.basename(path))


def case_states_definition_pinned(tmp):
    """The rule for when a walkthrough step states a claim, with what an instruction's own effect is, has two copies,
    since walkthrough-composer reads no unit-brief.md: section 2.1's coverage field, which doc-writer and doc-reviewer
    read -- the reviewer blocks a coverage entry none of whose steps states its claim -- and the composer's Method step
    3, by which it builds that map. Each file holds the lead once, in that place; the text runs from STATES_LEAD to the
    first STATES_END after it, on one line, and holds EFFECT_LEAD, which stands nowhere else in the file; and the two
    texts are equal, byte for byte, so neither the rule nor the effects it rests on can be edited in one copy alone."""
    spans = []
    for path, start, stop in ((UB_PATH, "\n### 2.1 ", "\n## 3. "), (WC_PATH, "\n## Method\n", "\n## Output\n")):
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        name = os.path.basename(path)
        _eq(text.count(STATES_LEAD), 1, "%s holds the lead once" % name)
        at = text.index(STATES_LEAD)
        _true(text.index(start) < at < text.index(stop), "%s holds it in its place" % name)
        span = text[at:text.index(STATES_END, at) + len(STATES_END)]
        _true("\n" not in span, "%s keeps the sentence on one line" % name)
        _eq((text.count(EFFECT_LEAD), span.count(EFFECT_LEAD)), (1, 1), "%s defines the own effect once, there" % name)
        spans.append(span)
    _eq(spans[0], spans[1], "unit-brief section 2.1 and walkthrough-composer state the rule alike")


def case_visibility_marker_pinned(tmp):
    """The visibility marker is page text three programs match: backlog-run.md's section 10.2 program, which
    /docs-write runs at its Phase 9 and /docs-verify at its Phases 1 and 4, and docs-verify.md's marker program and
    frontmatter program, which /docs-verify runs from its Phase 6 to its Phase 10. visibility.md section 5 states it
    on a line of its own, once; backlog-run.md holds it as its program's Python literal, once, and docs-verify.md as
    its two programs', twice; and docs-write.md, which holds no copy of a program, holds the literal nowhere."""
    with open(VIS_PATH, encoding="utf-8") as fh:
        vis = fh.read()
    sec = vis[vis.index("\n## 5. "):vis.index("\n## 6. ")]
    _eq(sec.split("\n").count(VISIBILITY_MARKER), 1, "visibility.md section 5 states the marker on a line, once")
    with open(BR_PATH, encoding="utf-8") as fh:
        br = fh.read()
    _eq(br.count('"' + VISIBILITY_MARKER + '"'), 1, "backlog-run's section 10.2 program holds its literal, once")
    with open(DW_PATH, encoding="utf-8") as fh:
        dw = fh.read()
    _eq(dw.count('"' + VISIBILITY_MARKER + '"'), 0, "docs-write holds the marker's literal nowhere")
    with open(DV_PATH, encoding="utf-8") as fh:
        dv = fh.read()
    _eq(dv.count('"' + VISIBILITY_MARKER + '"'), 2, "docs-verify's marker and frontmatter programs hold its literal")


def case_shape_paragraph_pinned(tmp):
    """BF section 1's shape paragraph names, in its out-of-shape list, exactly the reasons this script gives."""
    with open(BF_PATH, encoding="utf-8") as fh:
        text = fh.read()
    at = text.index(BF_LEAD)
    bullet = next(ln for ln in text[at:].split("\n") if ln.startswith("- **Out of shape**"))
    words = [w for group in re.findall(r"\((`[a-z][a-z-]*`(?:, `[a-z][a-z-]*`)*)\)", bullet)
             for w in re.findall(r"`([a-z][a-z-]*)`", group)]
    _eq(sorted(words), sorted(REASONS), "the paragraph's reasons")


# ---- the record ----

RECORD_LEAD = "**The record.**"
WRITTEN = {"state": "written", "line": None, "reason": None}
REC_SPEC = {"unit": "U-001", "role": "customer", "environment": "staging", "preconditions": ["catalog seeded"],
            "steps": [{"action": "navigate", "target": "/orders/new",
                       "expect": {"kind": "heading", "text": "New order"}}]}
REC_HEAD = ("walkthrough:\n"
            "  id: U-001\n"
            "  unit: U-001\n"
            "  role: \"customer\"\n"
            "  environment: \"staging\"\n"
            "preconditions:\n"
            "  - \"catalog seeded\"\n"
            "steps:\n")
REC_STEP2 = {"action": "click", "target": {"label": "Add item"}, "expect": {"kind": "visible", "label": "Item details"}}


def _ec_record():
    """EC section 4's record example, verbatim: the section's first ```yaml block after *The record*'s lead."""
    sec = _ec_section(4)
    return _yaml_blocks(sec[sec.index(RECORD_LEAD):])[0]


def _rdir(top):
    return os.path.join(top, BACKLOG_DIR, RECORD_DIR)


def _rpath(top, wid="U-001"):
    return os.path.join(_rdir(top), wid + ".yml")


def _rput(top, data, wid="U-001"):
    os.makedirs(_rdir(top), exist_ok=True)
    with open(_rpath(top, wid), "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def _rget(top, wid="U-001"):
    with open(_rpath(top, wid), "rb") as fh:
        return fh.read()


def _rstat(top, wid="U-001"):
    st = os.stat(_rpath(top, wid))
    return st.st_ino, st.st_mtime_ns


def _rcall(verb, top, *args, wid="U-001"):
    return _call([verb, "--repo", top, "--id", wid, "--record", *args])


def _rcheck(top, *args, wid="U-001"):
    code, out, err = _rcall("walk-check", top, *args, wid=wid)
    _eq((code, err), (0, ""), "walk-check --record's exit and stderr")
    return _obj(out)


def _rok(steps, confirmed=(), differs=(), blocked=(), form=None):
    """walk-check --record's object for U-001's record in its shape: today's, and form."""
    return dict(_wok(steps, confirmed, differs, blocked, wid="U-001"), form=form or WRITTEN)


def _rnew(top, tmp, spec, answer, name="new"):
    return _rcall("walk-new", top, "--from", _json_file(tmp, spec, name + "-from.json"),
                  "--answer", _json_file(tmp, answer, name + "-answer.json"))


def _rappend(top, tmp, step, answer, *more, name="append"):
    return _rcall("walk-append", top, "--from", _json_file(tmp, {"steps": [step]}, name + "-from.json"),
                  "--answer", _json_file(tmp, answer, name + "-answer.json"), *more)


def case_record_new_written(tmp):
    """walk-new --record writes the record, records made where absent, from --from's one step and --answer's result in
    one write: the walkthrough: block, the preconditions, step 1 and its result line, nothing else made; walk-check
    --record reads it in shape and in form, step 1 confirmed."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    code, out, err = _rnew(top, tmp, REC_SPEC, {"outcome": "confirmed"})
    _eq((code, err, _obj(out)), (0, "", {"created": True, "steps": [1]}))
    _eq(_rget(top).decode("utf-8"),
        "walkthrough:\n"
        "  id: U-001\n"
        "  unit: U-001\n"
        "  role: \"customer\"\n"
        "  environment: \"staging\"\n"
        "preconditions:\n"
        "  - \"catalog seeded\"\n"
        "steps:\n"
        "  - n: 1\n"
        "    action: navigate\n"
        "    target: \"/orders/new\"\n"
        "    expect: { kind: \"heading\", text: \"New order\" }\n"
        "    result: { outcome: confirmed }\n", "the record")
    _eq(sorted(os.listdir(_rdir(top))), ["U-001.yml"], "no file left beside it")
    _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), "no walkthroughs made")
    _eq(_rcheck(top), _rok([1], confirmed=[1]))


def case_record_append_differs_escaped(tmp):
    """walk-append --record writes step 2 and its differs result in one write, the observed text on one line with
    \\", \\\\ and \\u202E escaped and nothing raw; the record stays in form."""
    top = os.path.join(tmp, "top")
    _rput(top, REC_HEAD + "  - n: 1\n    action: navigate\n    target: \"/orders/new\"\n"
          "    expect: { kind: \"heading\", text: \"New order\" }\n    result: { outcome: confirmed }\n")
    before = _rget(top).decode("utf-8")
    code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "differs", "observed": "a \"b\" \\ c \u202e"})
    _eq((code, err, _obj(out)), (0, "", {"appended": [2]}))
    line = "    result: { outcome: differs, observed: \"a \\\"b\\\" \\\\ c \\u202E\" }\n"
    _eq(_rget(top).decode("utf-8"), before + "  - n: 2\n    action: click\n    target: { label: \"Add item\" }\n"
        "    expect: { kind: \"visible\", label: \"Item details\" }\n" + line, "step 2 and its result")
    _true("\u202e" not in _rget(top).decode("utf-8"), "nothing raw")
    _eq(_rcheck(top), _rok([1, 2], confirmed=[1], differs=[2]))


def case_record_not_done_digest(tmp):
    """A step answered not done is written in the digest form, by walk-new --record and by walk-append --record alike:
    its action, the digest of its normalised action and target as its target, no expect, and its result; none of
    its skeleton text -- the target's label and value, the expect -- is in the file."""
    step = {"action": "click", "target": {"label": "  Add\u00a0  ITEM ", "value": "x"},
            "expect": {"kind": "visible", "label": "Item"}}
    blocked = {"outcome": "blocked", "note": "not mine"}
    lines = ("    action: click\n"
             "    target: \"sha256:ab5008a6aff32ec7f0bc5d5ad148fe6be30d12e133e2d2901f111e4e091a0966\"\n"
             "    result: { outcome: blocked, note: \"not mine\" }\n")
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    code, out, err = _rnew(top, tmp, dict(REC_SPEC, steps=[step]), blocked)
    _eq((code, err, _obj(out)), (0, "", {"created": True, "steps": [1]}), "walk-new")
    _eq(_rget(top).decode("utf-8"), REC_HEAD + "  - n: 1\n" + lines, "walk-new: the digest form")
    code, out, err = _rappend(top, tmp, step, blocked)
    _eq((code, err, _obj(out)), (0, "", {"appended": [2]}), "walk-append")
    _eq(_rget(top).decode("utf-8"), REC_HEAD + "  - n: 1\n" + lines + "  - n: 2\n" + lines, "walk-append")
    data = _rget(top)
    _true(b"ITEM" not in data and b"Item" not in data and b"expect" not in data, "no skeleton text")
    _eq(_rcheck(top), _rok([1, 2], blocked=[1, 2]))


DIGEST_VECTORS = (  # the plan's seven, each checked with sha256sum at plan time
    ("click", {"value": "x", "label": "  Add\u00a0  ITEM "}, "[\"click\",{\"label\":\"add item\"}]",
     "ab5008a6aff32ec7f0bc5d5ad148fe6be30d12e133e2d2901f111e4e091a0966"),
    ("navigate", "/Orders/New", "[\"navigate\",\"/orders/new\"]",
     "9c58b25488d2d62f6e1f00e17c567922971fdcd17f595a18ff280ac00dc85164"),
    ("type", {"label": "Stra\u00dfe", "value": "Main St"}, "[\"type\",{\"label\":\"strasse\"}]",
     "865bbf925944f61dfdec8cb73da035d5ccba5f6384c7699bbfd2fb1c90552e33"),
    ("click", {"label": "\ufb01le"}, "[\"click\",{\"label\":\"file\"}]",
     "dc24458f99e8ea24ab7ed2bb8b526e2281bec702693c1887ba0cfc71388d79f3"),
    ("navigate", "/admin/orders", "[\"navigate\",\"/admin/orders\"]",
     "84e4ae5afe9566c4b1d430d1602099807d9d88a746b36f435103de28e64bfb10"),
    ("select", {"role": "Combo Box", "label": "Gr\u00f6\u00dfe\u00a0 \u00c4ndern", "value": "L"},
     "[\"select\",{\"label\":\"gr\u00f6sse \u00e4ndern\",\"role\":\"combo box\"}]",
     "2e4fff3a3841e8fddd644cb24bfa9b850765ebc24f98f27f0b6ffa9fdbff9d03"),
    ("click", {"label": "\u01f0"}, "[\"click\",{\"label\":\"\u01f0\"}]",
     "43c37b45de0056a8f84bb8a8fe1694c1272b1f7ddd649ae1f7e9a9948ae58efb"))


def case_record_digest_vectors(tmp):
    """The normalisation's seven vectors: the bytes hashed, and the digest. Vector 6 pins ensure_ascii=False, UTF-8,
    the key sort, two keys and a no-break space; vector 7 the second NFKC pass."""
    for k, (action, target, hashed, hexd) in enumerate(DIGEST_VECTORS, 1):
        _eq(_norm_key(action, target), hashed.encode("utf-8"), "vector %d: the bytes" % k)
        _eq(_digest(action, target), "sha256:" + hexd, "vector %d: the digest" % k)
        _true(DIGEST_RE.fullmatch(_digest(action, target)) is not None, "vector %d: the digest class" % k)


def case_record_answer_rules(tmp):
    """Under --record, walk-new and walk-append each refuse, exit 2, nothing written: no --answer; --from holding two
    steps; an answer outside walk-record's class (differs with no observed); a step whose string target is in the
    digest class, which is the digest form's alone (m14). walk-new --record also refuses a --from whose unit is not
    --id, WHY_RECORD_UNIT, nothing made -- after the answer's class: with both wrong, WHY_ANSWER."""
    digest_step = dict(REC_SPEC["steps"][0], target="sha256:" + "0" * 64)
    one = REC_SPEC["steps"][0]
    rec = REC_HEAD + ("  - n: 1\n    action: navigate\n    target: \"/orders/new\"\n"
                      "    expect: { kind: \"heading\", text: \"New order\" }\n    result: { outcome: confirmed }\n")
    for name, steps, answer, why in (("no-answer", [one], None, WHY_USAGE),
                                     ("two-steps", [one, REC_STEP2], {"outcome": "confirmed"}, WHY_STEPS_FILE),
                                     ("no-observed", [one], {"outcome": "differs"}, WHY_ANSWER),
                                     ("digest-target", [digest_step], {"outcome": "confirmed"}, WHY_STEPS_FILE)):
        more = [] if answer is None else ["--answer", _json_file(tmp, answer, name + "-a.json")]
        top = os.path.join(tmp, name + "-new")
        os.makedirs(os.path.join(top, BACKLOG_DIR))
        code, out, err = _rcall("walk-new", top, "--from", _json_file(tmp, dict(REC_SPEC, steps=steps),
                                                                      name + "-new.json"), *more)
        _refused(code, out, err, why)
        _eq(_IO["writes"], 0, name + ": walk-new wrote nothing")
        _true(not os.path.lexists(_rdir(top)), name + ": walk-new made nothing")
        top = os.path.join(tmp, name + "-append")
        _rput(top, rec)
        before = _rstat(top)
        code, out, err = _rcall("walk-append", top, "--from", _json_file(tmp, {"steps": steps}, name + "-app.json"),
                                *more)
        _refused(code, out, err, why)
        _eq((_rget(top), _rstat(top), _IO["writes"]), (rec.encode("utf-8"), before, 0), name + ": walk-append")
    for wid, unit in (("U-001", "U-002"), ("U-002", "U-001")):  # a record's unit is the id that names it
        top = os.path.join(tmp, "unit-" + wid)
        os.makedirs(os.path.join(top, BACKLOG_DIR))
        code, out, err = _rcall("walk-new", top, "--from", _json_file(tmp, dict(REC_SPEC, unit=unit), wid + ".json"),
                                "--answer", _json_file(tmp, {"outcome": "confirmed"}, wid + "-a.json"), wid=wid)
        _refused(code, out, err, WHY_RECORD_UNIT)
        _eq(_IO["writes"], 0, wid + ": nothing written")
        _true(not os.path.lexists(_rdir(top)), wid + ": nothing made")
    code, out, err = _rcall("walk-new", top, "--from", _json_file(tmp, dict(REC_SPEC, unit="U-001"), "both.json"),
                            "--answer", _json_file(tmp, {"outcome": "differs"}, "both-a.json"), wid="U-002")
    _refused(code, out, err, WHY_ANSWER)  # the answer's class is tested before the unit


def case_record_shape_refuses_captures_stamp(tmp):
    """A record's shape is a walkthrough's less two keys: a captures: or a stamp: is out of it, top-key, at its line
    -- though the same file is a walkthrough in shape -- and walk-append --record refuses it, shape, untouched."""
    stamp = "stamp:\n  page: docs/a.md\n  blob: %s\n  at: \"%s\"\n" % (OID_A, AT_1)
    for name, extra in (("captures", "captures: []\n"), ("stamp", stamp)):
        data = _ec_record() + extra
        top = os.path.join(tmp, name)
        _rput(top, data)
        out_of = {"shape": "out", "line": _line_of(data, extra.split("\n")[0]), "reason": "top-key"}
        _eq(_rcheck(top), out_of, name)
        code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "confirmed"})
        _eq((code, err, _obj(out)), (3, "", {"refused": "shape", "line": out_of["line"], "reason": "top-key"}),
            name + ": walk-append")
        _eq(_rget(top), data.encode("utf-8"), name + ": untouched")
        _wput(top, data, "U-001")
        _eq(_wcheck(top, "U-001")["shape"], "ok", name + ": a walkthrough in shape")


def case_record_form_reasons(tmp):
    """Hand-edited records, each in a record's shape, at least one for every kind of line the form holds -- the
    walkthrough: line, id, role, the preconditions, a precondition, steps:, a step's opener, action, target, expect
    and result, a line after the last step, the last line's ending -- and for each half of each reason: walk-check
    --record prints the form out, at the first line out of it, with its reason; walk-append --record refuses it, exit
    3, record-form, the line and the reason, the file untouched. A line given as a number is that line."""
    rec = _ec_record()
    head, tail = rec.split("steps:\n", 1)
    target1 = "    target: \"/orders/new\""
    long_target = "    target: \"/" + "x" * 500 + "\""
    digest_target = "    target: \"sha256:" + "0" * 64 + "\""
    expect1 = "    expect: { kind: \"heading\", text: \"New order\" }"
    digest3 = "\"sha256:84e4ae5afe9566c4b1d430d1602099807d9d88a746b36f435103de28e64bfb10\""
    observed2 = "observed: \"the panel is titled Line item details\""
    target2 = "    target: { label: \"Add item\" }"
    many = REC_HEAD + "".join("  - n: %d\n    action: wait\n    target: \"s\"\n    expect: { kind: \"visible\" }\n"
                              "    result: { outcome: confirmed }\n" % k for k in range(1, STEPS_CAP + 2))
    for name, data, at, reason in (
            ("walkthrough-comment", rec.replace("walkthrough:\n", "walkthrough: # c\n", 1), 1, "rewrite"),
            ("id-null", rec.replace("  id: U-001\n", "  id: null\n"), 2, "class"),
            ("role-plain", rec.replace("  role: \"customer\"", "  role: customer"), 4, "rewrite"),
            ("role-block", rec.replace("  role: \"customer\"\n", "  role:\n    name: customer\n"), 4, "class"),
            ("preconditions-flow", rec.replace("preconditions:\n  - \"catalog seeded\"\n", "preconditions: [\"a\"]\n"),
             6, "rewrite"),
            ("precondition-plain", rec.replace("  - \"catalog seeded\"", "  - catalog seeded"), 7, "rewrite"),
            ("steps-comment", rec.replace("steps:\n", "steps: # x\n"), 8, "rewrite"),
            ("action-quoted", rec.replace("    action: navigate\n" + target1, "    action: \"navigate\"\n" + target1),
             10, "rewrite"),
            ("target-null", rec.replace(target1, "    target: null"), 11, "class"),
            ("expect-spacing", rec.replace(expect1, "    expect: {kind: \"heading\", text: \"New order\"}"), 12,
             "rewrite"),
            ("expect-no-kind", rec.replace(expect1, "    expect: { text: \"New order\" }"), 12, "class"),
            ("expect-key-class", rec.replace(expect1, "    expect: { kind: \"heading\", Text: \"New order\" }"), 12,
             "class"),
            ("no-expect", rec.replace(expect1 + "\n", ""), 12, "digest"),
            ("result-spacing", rec.replace("    result: { outcome: confirmed }", "    result: {outcome: confirmed}"),
             13, "rewrite"),
            ("quoted-key", rec.replace(target2, "    target: { \"label\": \"Add item\" }"), 16, "rewrite"),
            ("target-block", rec.replace(target2 + "\n", "    target:\n      label: \"Add item\"\n"), 16, "rewrite"),
            ("observed-blank", rec.replace(observed2, "observed: \"  \""), 18, "class"),
            ("blocked-text-target", rec.replace(digest3, "\"/admin/orders\""), 21, "digest"),
            ("undefined-escape", rec.replace(digest3, digest3[:-1] + "\\q\""), 21, "rewrite"),
            ("no-final-ending", rec[:-1], 22, "rewrite"),
            ("comment-after", rec + "# x\n", 23, "line"),
            ("blank-after", rec + "\n", 23, "line"),
            ("201-steps", many, _line_of(many, "  - n: %d" % (STEPS_CAP + 1)), "number"),
            ("six-spaces", head + "steps:\n" + "".join("  " + ln + "\n" for ln in tail.split("\n")[:-1]),
             "    - n: 1", "rewrite"),
            ("comment", rec.replace(target1 + "\n", "    # by hand\n" + target1 + "\n"), "    # by hand", "line"),
            ("raw-bidi", rec.replace("/orders/new", "/orders/\u202enew"), "    target: \"/orders/\u202enew\"",
             "rewrite"),
            ("block-result", rec.replace("    result: { outcome: confirmed }\n",
                                         "    result:\n      outcome: confirmed\n"), "    result:", "result"),
            ("no-result", rec.replace("    result: { outcome: confirmed }\n", ""), "  - n: 1", "result"),
            ("blocked-expect", rec.replace("    result: { outcome: blocked", "    expect: { kind: \"visible\" }\n"
                                           "    result: { outcome: blocked"), "    expect: { kind: \"visible\" }",
             "digest"),
            ("numbers", rec[:rec.index("  - n: 2\n")] + rec[rec.index("  - n: 3\n"):], "  - n: 3", "number"),
            ("long-target", rec.replace(target1, long_target), long_target, "class"),
            ("digest-confirmed", rec.replace(target1, digest_target), digest_target, "class")):
        top = os.path.join(tmp, name)
        _rput(top, data)
        got = _rcheck(top)
        line = at if isinstance(at, int) else _line_of(data, at)
        _eq((got["shape"], got["form"]), ("ok", {"state": "out", "line": line, "reason": reason}), name)
        before = _rstat(top)
        code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "confirmed"}, name=name)
        _eq((code, err, _obj(out)), (3, "", {"refused": "record-form", "line": line, "reason": reason}), name)
        _eq((_rget(top), _rstat(top), _IO["writes"]), (data.encode("utf-8"), before, 0), name + ": untouched")


def case_record_roles(tmp):
    """walk-check --record --roles prints whether the record's role is one of the roles, whole, as text, and never
    the role; a roles file outside its class -- no list, none, 65, one above 500 characters or on two lines, no
    string -- is exit 2; a record out of form prints no role_in_roles."""
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    roles = _json_file(tmp, ["customer", "admin"], "roles.json")
    _eq(_rcheck(top, "--roles", roles)["role_in_roles"], True, "customer")
    _rput(top, _ec_record().replace("  role: \"customer\"", "  role: \"Customer\""))
    code, out, err = _rcall("walk-check", top, "--roles", roles)
    _eq((code, err, _obj(out)["role_in_roles"]), (0, "", False), "Customer")
    _true("ustomer" not in out, "the role is never printed")
    for k, bad in enumerate(("customer", [], ["a"] * 65, ["x" * 501], ["a\nb"], [1], {"roles": ["a"]})):
        code, out, err = _rcall("walk-check", top, "--roles", _json_file(tmp, bad, "bad-%d.json" % k))
        _refused(code, out, err, WHY_ROLES)
    _eq(_rcheck(top, "--roles", _json_file(tmp, ["a"] * 64, "max.json"))["role_in_roles"], False, "64 roles")
    _rput(top, _ec_record().replace("  unit: U-001\n", "  unit: U-001  # by hand\n"))
    got = _rcheck(top, "--roles", roles)
    _eq((got["form"]["state"], "role_in_roles" in got), ("out", False), "out of form")


def case_record_covers(tmp):
    """walk-check --record --covers holds each coverage entry to the one differs step whose result: line it names:
    every value of each step it names, kind aside, standing in that step's own target and expect values or its
    observed text; and names each differs step no entry names. It prints none of the record's text."""
    rec = _ec_record()
    top = os.path.join(tmp, "top")
    _rput(top, rec)
    line2 = _line_of(rec, "    result: { outcome: differs, observed: \"the panel is titled Line item details\" }")
    line1 = _line_of(rec, "    result: { outcome: confirmed }")
    ok_step = {"action": "click", "target": {"label": "Line item details"}, "expect": {"kind": "visible"}}
    new_step = {"action": "click", "target": {"label": "Line item details"},
                "expect": {"kind": "heading", "text": "New order"}}
    ok = {"state": "ok", "entries": [], "differs_without_entry": []}
    for name, cover, want in (
            ("ok", {"steps": [ok_step], "coverage": [{"line": line2, "steps": [1]}]}, ok),
            ("another-steps-value", {"steps": [new_step], "coverage": [{"line": line2, "steps": [1]}]},
             {"state": "fail", "entries": [1], "differs_without_entry": []}),
            ("confirmed-line", {"steps": [ok_step], "coverage": [{"line": line1, "steps": [1]}]},
             {"state": "fail", "entries": [1], "differs_without_entry": [2]}),
            ("no-entry", {"steps": [ok_step], "coverage": []},
             {"state": "fail", "entries": [], "differs_without_entry": [2]}),
            ("no-such-step", {"steps": [ok_step], "coverage": [{"line": line2, "steps": [2]}]},
             {"state": "fail", "entries": [1], "differs_without_entry": []}),
            ("uncoverable", {"steps": [], "coverage": [{"line": line2, "uncoverable": "no verb says it"}]}, ok),
            ("uncoverable-confirmed-line", {"steps": [ok_step], "coverage": [{"line": line1, "uncoverable": "x"},
                                                                           {"line": line2, "steps": [1]}]},
             {"state": "fail", "entries": [1], "differs_without_entry": []})):
        code, out, err = _rcall("walk-check", top, "--covers", _json_file(tmp, cover, name + ".json"))
        _eq((code, err), (0, ""), name)
        _eq(_obj(out)["covers"], want, name)
        _true("Line item" not in out and "New order" not in out, name + ": no text printed")
    # The work cap: one differs step whose target holds 140 values of 500 characters, about 70,000 characters
    # joined; a composed step of 900 values is under 64 MiB and compared, one of 1,000 is over and refused, exit 2,
    # before any comparing, so quickly. The cap holds the pairs' running total, not each pair's: one composed step of
    # 600 values is under it, two of 600 against the same recorded step are over it together.
    big = REC_HEAD + ("  - n: 1\n    action: click\n    target: { " + ", ".join("k%d: \"%s\"" % (i, "x" * 500)
                                                                         for i in range(140))
                      + " }\n    expect: { kind: \"v\" }\n    result: { outcome: differs, observed: \"y\" }\n")
    top = os.path.join(tmp, "cost")
    _rput(top, big)
    for values, count, want in ((900, 1, 0), (1000, 1, 2), (600, 1, 0), (600, 2, 2)):
        name = "%d steps of %d values" % (count, values)
        step = {"action": "click", "target": {"k%d" % i: "x" for i in range(values)}, "expect": {"kind": "v"}}
        cover = {"steps": [step] * count,
                 "coverage": [{"line": _line_of(big, "    result: { outcome: differs, observed: \"y\" }"),
                               "steps": list(range(1, count + 1))}]}
        started = time.monotonic()
        code, out, err = _rcall("walk-check", top, "--covers",
                                _json_file(tmp, cover, "cost-%d-%d.json" % (count, values)))
        _true(time.monotonic() - started < 10, name + ": answered within 10 seconds")
        if want:
            _refused(code, out, err, WHY_COVERS_COST)
        else:
            _eq((code, err, _obj(out)["covers"]), (0, "", ok), name + ": under the cap")
    for k, bad in enumerate(({"steps": [], "coverage": [{"line": 0, "steps": [1]}]},
                             {"steps": [], "coverage": [{"line": line2, "steps": []}]},
                             {"steps": [], "coverage": [{"line": True, "steps": [1]}]},
                             {"steps": [], "coverage": [{"line": line2}]},
                             {"steps": [dict(ok_step, action="hover")], "coverage": []}, {"steps": []})):
        code, out, err = _rcall("walk-check", top, "--covers", _json_file(tmp, bad, "bad-%d.json" % k))
        _refused(code, out, err, WHY_COVERS)


def case_record_after_drops(tmp):
    """walk-append --record --after <n> writes the new step after recorded step <n>, numbered <n> + 1, dropping every
    step after <n>, and prints them; --after the last drops none; --after a step the record lacks is refused, exit 3,
    step-absent, untouched."""
    def step(k):
        return ("  - n: %d\n    action: wait\n    target: \"s%d\"\n    expect: { kind: \"visible\" }\n"
                "    result: { outcome: confirmed }\n" % (k, k))
    save = {"action": "click", "target": {"label": "Save"}, "expect": {"kind": "visible"}}
    new3 = ("  - n: 3\n    action: click\n    target: { label: \"Save\" }\n    expect: { kind: \"visible\" }\n"
            "    result: { outcome: confirmed }\n")
    top = os.path.join(tmp, "top")
    data = REC_HEAD + step(1) + step(2) + step(3) + step(4)
    _rput(top, data)
    _eq(_rcheck(top)["form"], WRITTEN, "four steps in form")
    code, out, err = _rappend(top, tmp, save, {"outcome": "confirmed"}, "--after", "9")
    _eq((code, err, _obj(out)), (3, "", {"refused": "step-absent", "line": None, "reason": None}), "--after 9")
    _eq(_rget(top), data.encode("utf-8"), "--after 9: untouched")
    code, out, err = _rappend(top, tmp, save, {"outcome": "confirmed"}, "--after", "2")
    _eq((code, err, _obj(out)), (0, "", {"appended": [3], "dropped": [3, 4]}), "--after 2")
    _eq(_rget(top).decode("utf-8"), REC_HEAD + step(1) + step(2) + new3, "steps 1 to 3")
    _eq(_rcheck(top), _rok([1, 2, 3], confirmed=[1, 2, 3]))
    code, out, err = _rappend(top, tmp, save, {"outcome": "confirmed"}, "--after", "3")
    _eq((code, err, _obj(out)), (0, "", {"appended": [4], "dropped": []}), "--after the last")


def case_record_crlf_in_form(tmp):
    """A record checked out with CRLF line endings under core.autocrlf is in shape and in form, the form taking the
    file's line ending; walk-append --record writes CRLF lines into it; one line ending LF in a CRLF file is out of
    form, rewrite."""
    rec = _ec_record()
    top = _repo(tmp, MINI)
    _rput(top, rec)
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "record")
    os.remove(_rpath(top))
    _fx(top, "-c", "core.autocrlf=true", "checkout", "--", ".dev-workflows/records/U-001.yml")
    _eq(_rget(top), rec.replace("\n", "\r\n").encode("utf-8"), "checked out with CRLF")
    _eq(_rcheck(top), _rok([1, 2, 3], confirmed=[1], differs=[2], blocked=[3]))
    code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "confirmed"})
    _eq((code, err, _obj(out)), (0, "", {"appended": [4]}))
    added = ("  - n: 4\n    action: click\n    target: { label: \"Add item\" }\n"
             "    expect: { kind: \"visible\", label: \"Item details\" }\n    result: { outcome: confirmed }\n")
    _eq(_rget(top), (rec + added).replace("\n", "\r\n").encode("utf-8"), "CRLF lines written")
    mixed = rec.replace("\n", "\r\n").replace("  unit: U-001\r\n", "  unit: U-001\n")
    _rput(top, mixed)
    _eq(_rcheck(top)["form"], {"state": "out", "line": 3, "reason": "rewrite"}, "one LF line")


def case_record_symlink_refused(tmp):
    """A symbolic link at records, or at the record, is refused, never followed: exit 2, nothing read or written,
    the link's target untouched."""
    elsewhere = os.path.join(tmp, "elsewhere")
    _rput(elsewhere, _ec_record())
    answer = _json_file(tmp, {"outcome": "confirmed"}, "answer.json")
    steps = _json_file(tmp, {"steps": [REC_STEP2]}, "steps.json")
    new = _json_file(tmp, REC_SPEC, "new.json")
    for name, why in (("file", WHY_RECORD_FILE), ("dir", WHY_RECORD_DIR)):
        top = os.path.join(tmp, name)
        os.makedirs(_rdir(top))
        if name == "file":
            os.symlink(_rpath(elsewhere), _rpath(top))
        else:
            os.rmdir(_rdir(top))
            os.symlink(_rdir(elsewhere), _rdir(top))
        argvs = [["walk-check"], ["walk-check", "--roles", answer],
                 ["walk-append", "--from", steps, "--answer", answer]]
        if name == "dir":
            argvs.append(["walk-new", "--from", new, "--answer", answer])
        for argv in argvs:
            code, out, err = _rcall(argv[0], top, *argv[1:])
            _refused(code, out, err, why)
            _eq((_IO["reads"], _IO["writes"]), (0, 0), "%s %s: nothing read or written" % (name, argv[0]))
    _eq(_rget(elsewhere), _ec_record().encode("utf-8"), "the link's target")
    _eq(os.listdir(_rdir(elsewhere)), ["U-001.yml"], "nothing made there")


def case_record_new_exists(tmp):
    """walk-new --record where a record stands is refused, exit 3, exists, the record's bytes and inode unchanged."""
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    before = _rstat(top)
    code, out, err = _rnew(top, tmp, REC_SPEC, {"outcome": "confirmed"})
    _eq((code, err, _obj(out)), (3, "", {"refused": "exists", "line": None, "reason": None}))
    _eq((_rget(top), _rstat(top)), (_ec_record().encode("utf-8"), before), "the record stands")
    _eq(os.listdir(_rdir(top)), ["U-001.yml"], "no file left beside it")


def case_record_append_absent(tmp):
    """walk-append --record where no record stands is exit 2, its line naming the record -- or records, where that
    is absent -- and nothing is made. A record whose steps: holds no step is in its form, steps [], and walk-append
    --record refuses it, exit 3, no-steps, or step-absent under --after, untouched; steps: [] is out of form,
    rewrite. A record in its form whose unit is not --id is refused, exit 3, record-form, line null and reason unit,
    before step-absent and no-steps, untouched; one both out of form and another unit's, by the form's line and
    reason."""
    for name, why in (("no-file", WHY_RECORD_FILE), ("no-dir", WHY_RECORD_DIR)):
        top = os.path.join(tmp, name)
        os.makedirs(_rdir(top) if name == "no-file" else os.path.join(top, BACKLOG_DIR))
        code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "confirmed"}, name=name)
        _refused(code, out, err, why)
        _eq(_IO["writes"], 0, name + ": nothing written")
        _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR))), ["records"] if name == "no-file" else [], name)
        if name == "no-file":
            _eq(os.listdir(_rdir(top)), [], name + ": nothing made")
    top = os.path.join(tmp, "no-step")
    _rput(top, REC_HEAD)
    _eq(_rcheck(top), _rok([]), "no step: in form")
    for more, why in (((), "no-steps"), (("--after", "1"), "step-absent")):
        code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "confirmed"}, *more, name=why)
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", {"refused": why, "line": None, "reason": None}, 0), why)
        _eq(_rget(top), REC_HEAD.encode("utf-8"), why + ": untouched")
    _rput(top, REC_HEAD.replace("steps:\n", "steps: []\n"))
    _eq(_rcheck(top)["form"], {"state": "out", "line": 8, "reason": "rewrite"}, "steps: []")
    unit = {"refused": "record-form", "line": None, "reason": "unit"}
    one = REC_HEAD + ("  - n: 1\n    action: navigate\n    target: \"/orders/new\"\n"
                      "    expect: { kind: \"heading\", text: \"New order\" }\n    result: { outcome: confirmed }\n")
    both = one.replace("    target: \"/orders/new\"\n", "    # by hand\n    target: \"/orders/new\"\n")
    top = os.path.join(tmp, "unit-form")
    _rput(top, both.replace("  unit: U-001\n", "  unit: U-002\n"))
    code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "confirmed"}, name="unit-form")
    _eq((code, err, _obj(out), _IO["writes"]),
        (3, "", {"refused": "record-form", "line": _line_of(both, "    # by hand"), "reason": "line"}, 0),
        "out of form and another unit's: the form first")
    for name, data, more in (("unit", one, ()), ("unit-after", one, ("--after", "9")), ("unit-no-step", REC_HEAD, ())):
        top = os.path.join(tmp, name)
        other = data.replace("  unit: U-001\n", "  unit: U-002\n")
        _rput(top, other)
        _eq(_rcheck(top)["form"], WRITTEN, name + ": in form")
        before = _rstat(top)
        code, out, err = _rappend(top, tmp, REC_STEP2, {"outcome": "confirmed"}, *more, name=name)
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", unit, 0), name + ": record-form, unit")
        _eq((_rget(top), _rstat(top)), (other.encode("utf-8"), before), name + ": untouched")


def case_record_bad_args(tmp):
    """--answer, --roles, --covers or --after without --record, --after outside the step-number class, --record twice
    or with a value, --record on walk-record or walk-stamp, a record flag on a verb that does not take it, and a file
    flag outside the absolute-path class: exit 2, the flag named, nothing read, run or written."""
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    before = _rstat(top)
    a = _json_file(tmp, {"outcome": "confirmed"}, "answer.json")
    f = _json_file(tmp, {"steps": [REC_STEP2]}, "from.json")

    def argv(verb, *rest):
        return [verb, "--repo", top, "--id", "U-001"] + list(rest)
    for args, why in (
            (argv("walk-new", "--from", f, "--answer", a), WHY_USAGE),
            (argv("walk-append", "--from", f, "--answer", a), WHY_USAGE),
            (argv("walk-append", "--from", f, "--after", "1"), WHY_USAGE),
            (argv("walk-check", "--roles", a), WHY_USAGE),
            (argv("walk-check", "--covers", a), WHY_USAGE),
            (argv("walk-append", "--record", "--from", f, "--answer", a, "--after", "0"), WHY_AFTER),
            (argv("walk-append", "--record", "--from", f, "--answer", a, "--after", "01"), WHY_AFTER),
            (argv("walk-append", "--record", "--from", f, "--answer", a, "--after", "x"), WHY_AFTER),
            (argv("walk-check", "--record", "--record"), WHY_USAGE),
            (argv("walk-check", "--record=1"), WHY_USAGE),
            (argv("walk-check", "--record", "--roles", a, "--roles", a), WHY_USAGE),
            (argv("walk-record", "--record", "--n", "1", "--answer", a), WHY_USAGE),
            (argv("walk-stamp", "--record", "--page", "docs/a.md", "--blob", OID_A, "--at", AT_1), WHY_USAGE),
            (argv("walk-new", "--record", "--from", f, "--answer", a, "--after", "1"), WHY_USAGE),
            (argv("walk-new", "--record", "--from", f, "--answer", a, "--roles", a), WHY_USAGE),
            (argv("walk-append", "--record", "--from", f, "--answer", a, "--covers", a), WHY_USAGE),
            (argv("walk-new", "--record", "--from", f, "--answer", "relative.json"), WHY_ANSWER_PATH),
            (argv("walk-check", "--record", "--roles", "relative.json"), WHY_ROLES_PATH),
            (argv("walk-check", "--record", "--covers", "relative.json"), WHY_COVERS_PATH)):
        code, out, err = _call(args)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (args[5:],))
    _eq((_rget(top), _rstat(top)), (_ec_record().encode("utf-8"), before), "untouched")


def case_record_ec_example_in_shape(tmp):
    """EC section 4's record example, read from the reference itself, is in a record's shape and in form: three
    steps, confirmed, differs and blocked."""
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    _eq(_rcheck(top), _rok([1, 2, 3], confirmed=[1], differs=[2], blocked=[3]))


def case_record_form_paragraph_pinned(tmp):
    """EC section 4's *The record* paragraph names, in its parenthesised reasons, exactly the form reasons the record
    reader gives, each once."""
    sec = _ec_section(4)
    _eq(sec.count(RECORD_LEAD), 1, "the paragraph's lead, once")
    para = sec[sec.index(RECORD_LEAD):].split("\n\n", 1)[0]
    words = [w for group in re.findall(r"\((`[a-z][a-z-]*`(?:, `[a-z][a-z-]*`)*)\)", para)
             for w in re.findall(r"`([a-z][a-z-]*)`", group)]
    _eq(sorted(words), sorted(FORM_REASONS), "the paragraph's form reasons")
    _eq(len(set(words)), len(words), "no reason twice")


def case_walk_unchanged_without_record(tmp):
    """Without --record, walk-new, walk-append and walk-check print and write what they did before the record: each
    stdout and the file's bytes equal literals taken from the script before it."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    code, out, err = _wcall("walk-new", top, "--from", _json_file(tmp, NEW_SPEC, "new.json"), wid="U-001")
    _eq((code, out, err), (0, '{\n  "created": true,\n  "steps": [\n    1,\n    2,\n    3\n  ]\n}\n', ""), "walk-new")
    add = {"steps": [{"action": "type", "target": {"label": "Qty"}, "expect": {"kind": "value", "text": "2"}}]}
    code, out, err = _wcall("walk-append", top, "--from", _json_file(tmp, add, "add.json"), wid="U-001")
    _eq((code, out, err), (0, '{\n  "appended": [\n    4\n  ]\n}\n', ""), "walk-append")
    code, out, err = _wcall("walk-check", top, wid="U-001")
    _eq((code, out, err), (0, '{\n  "shape": "ok",\n  "id": "U-001",\n  "unit": "U-001",\n  "steps": [\n    1,\n'
                              '    2,\n    3,\n    4\n  ],\n  "outcomes": {\n    "confirmed": [],\n    "differs": [],\n'
                              '    "blocked": [],\n    "none": [\n      1,\n      2,\n      3,\n      4\n    ]\n  },\n'
                              '  "differs_no_observed": [],\n  "blocked_no_note": [],\n  "stamp": {\n    "state": '
                              '"none",\n    "page": null,\n    "blob": null,\n    "reason": null\n  },\n  "slots": '
                              '[],\n  "slots_outside_class": 0\n}\n', ""), "walk-check")
    _eq(_wget(top, "U-001"),
        b'walkthrough:\n  id: U-001\n  unit: U-001\n  role: "customer \\"admin\\""\n  environment: "staging \\u202E"\n'
        b'preconditions:\n  - "catalog seeded"\n  - "signed in as \\"customer\\""\nsteps:\n  - n: 1\n'
        b'    action: navigate\n    target: "/orders/new"\n    expect: { kind: "heading", text: "New order" }\n'
        b'  - n: 2\n    action: click\n    target: { label: "Add \\"item\\"" }\n'
        b'    expect: { kind: "visible", label: "Item details" }\n  - n: 3\n    action: wait\n    target: ""\n'
        b'    expect: { kind: "visible" }\n  - n: 4\n    action: type\n    target: { label: "Qty" }\n'
        b'    expect: { kind: "value", text: "2" }\n', "the walkthrough's bytes")
    _true(not os.path.lexists(_rdir(top)), "no records made")


# ---- a capture's image, and a recorded walk's steps ----

IMAGE_LEAD = "**A capture's image.**"
CAPTURE_KEYS_PHRASE = "its entries' keys among "
NUMBER_WORDS = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight")
# walk-check's stdout on EC section 4's first example as the script printed it before a capture could hold an image
# (base 9bf68569d): where no capture holds image, the output is this, byte for byte.
EC_CHECK_OUT = ('{\n  "shape": "ok",\n  "id": "W-001",\n  "unit": "U-001",\n  "steps": [\n    1,\n    2\n  ],\n'
                '  "outcomes": {\n    "confirmed": [],\n    "differs": [],\n    "blocked": [],\n    "none": [\n'
                '      1,\n      2\n    ]\n  },\n  "differs_no_observed": [],\n  "blocked_no_note": [],\n'
                '  "stamp": {\n    "state": "none",\n    "page": null,\n    "blob": null,\n    "reason": null\n'
                '  },\n  "slots": [\n    {\n      "slot": "img-order-form",\n      "after_step": 2\n    }\n  ],\n'
                '  "slots_outside_class": 0\n}\n')
CAP = {"slot": "step-2", "after_step": 2, "shows": "the item panel, \"open\"", "image": "docs/assets/U-1/step-2.png"}
CAP_SPEC = dict(REC_SPEC, unit="U-1", steps=[REC_SPEC["steps"][0], REC_STEP2],
                captures=[CAP, {"slot": "step-2-2", "after_step": 2, "shows": "the panel's footer",
                                "image": "https://cdn.example/a.png"}])
CAP_TEXT = ("walkthrough:\n"
            "  id: U-1\n"
            "  unit: U-1\n"
            "  role: \"customer\"\n"
            "  environment: \"staging\"\n"
            "preconditions:\n"
            "  - \"catalog seeded\"\n"
            "steps:\n"
            "  - n: 1\n"
            "    action: navigate\n"
            "    target: \"/orders/new\"\n"
            "    expect: { kind: \"heading\", text: \"New order\" }\n"
            "  - n: 2\n"
            "    action: click\n"
            "    target: { label: \"Add item\" }\n"
            "    expect: { kind: \"visible\", label: \"Item details\" }\n"
            "captures:\n"
            "  - { slot: \"step-2\", after_step: 2, shows: \"the item panel, \\\"open\\\"\", "
            "image: \"docs/assets/U-1/step-2.png\" }\n"
            "  - { slot: \"step-2-2\", after_step: 2, shows: \"the panel's footer\", "
            "image: \"https://cdn.example/a.png\" }\n")
CAP_SLOTS = [{"slot": "step-2", "after_step": 2, "image": "docs/assets/U-1/step-2.png", "image_kind": "path"},
             {"slot": "step-2-2", "after_step": 2, "image_kind": "url"}]
FROM_STEP2 = {"action": "click", "target": {"label": "Line item details"},
              "expect": {"kind": "visible", "label": "Line item details"}}
FROM_SPEC = {"unit": "U-001", "from_record": True, "steps": [{"record_step": 1}, FROM_STEP2]}
# The walkthrough walk-new writes from FROM_SPEC and EC section 4's record example, and from the equivalent full JSON.
FROM_TEXT = REC_HEAD + ("  - n: 1\n"
                        "    action: navigate\n"
                        "    target: \"/orders/new\"\n"
                        "    expect: { kind: \"heading\", text: \"New order\" }\n"
                        "  - n: 2\n"
                        "    action: click\n"
                        "    target: { label: \"Line item details\" }\n"
                        "    expect: { kind: \"visible\", label: \"Line item details\" }\n")


def _ec_captured():
    """EC section 4's captured example, verbatim: the section's first ```yaml block after *A capture's image*'s
    lead."""
    sec = _ec_section(4)
    return _yaml_blocks(sec[sec.index(IMAGE_LEAD):])[0]


def _wnew(top, tmp, spec, name, wid="U-001"):
    return _wcall("walk-new", top, "--from", _json_file(tmp, spec, name + ".json"), wid=wid)


def case_walk_new_captures(tmp):
    """walk-new writes --from's captures after steps:'s last step, under one captures:, in --from's order, each in its
    one form, its texts as walk-record writes one; walk-check names each image's kind -- path, printed, and url,
    never printed -- after the slot's own keys, and images_outside_class 0 after slots_outside_class. A URL holding a
    quote and a bidirectional control is written escaped and reads back a URL; a URL of 2,048 characters and a path of
    4,096 bytes are in their classes, and so is a path ending in each of the six extensions, its body holding each of
    the characters the body takes besides letters and digits."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    code, out, err = _wnew(top, tmp, CAP_SPEC, "cap", wid="U-1")
    _eq((code, err, _obj(out)), (0, "", {"created": True, "steps": [1, 2]}), "walk-new")
    _eq(_wget(top, "U-1").decode("utf-8"), CAP_TEXT, "the walkthrough and its captures")
    code, out, err = _wcall("walk-check", top, wid="U-1")
    _eq((code, err), (0, ""), "walk-check")
    got = _obj(out)
    _eq(got, dict(_wok([1, 2], slots=CAP_SLOTS, wid="U-1", unit="U-1"), images_outside_class=0), "walk-check")
    _eq([list(e) for e in got["slots"]], [["slot", "after_step", "image", "image_kind"],
                                           ["slot", "after_step", "image_kind"]], "a slot's keys, in order")
    _eq(list(got)[-2:], ["slots_outside_class", "images_outside_class"], "images_outside_class last")
    _true("cdn.example" not in out, "a URL is never printed")
    prefix = "https://cdn.example/"
    url, long_url, long_path = prefix + "a\"b\u200e.png", prefix + "a" * (URL_CAP - len(prefix)), "a/" * 2045 + "bc.png"
    _eq((len(long_url), len(long_path)), (2048, 4096), "the bounds' fixtures")
    exts = ("png", "jpg", "jpeg", "gif", "webp", "svg")
    paths = [long_path] + ["_d/a-1_b.c." + e for e in exts]
    spec = dict(CAP_SPEC, captures=[dict(CAP, slot="q", image=url), dict(CAP, slot="l", image=long_url)]
                + [dict(CAP, slot="p%d" % k, image=path) for k, path in enumerate(paths)])
    code, out, err = _wnew(top, tmp, spec, "bounds", wid="U-2")
    _eq((code, err), (0, ""), "the bounds: walk-new")
    _true("image: \"https://cdn.example/a\\\"b\\u200E.png\" }\n" in _wget(top, "U-2").decode("utf-8"),
          "a quote and a bidirectional control escaped")
    code, out, err = _wcall("walk-check", top, wid="U-2")
    got = _obj(out)
    _eq(([e["image_kind"] for e in got["slots"]], [e.get("image") for e in got["slots"][2:]],
         got["images_outside_class"]), (["url", "url"] + ["path"] * 7, paths, 0), "the bounds: walk-check")
    _true("cdn.example" not in out, "the bounds: no URL printed")


def case_walk_new_captures_refused(tmp):
    """--from's captures outside their class are exit 2, the --from file's line, and nothing is made: a slot outside the
    unit-id class, or given twice; an after_step past the steps written, 0, a boolean, a string or a float; an image
    outside both classes -- a .. segment, leading or not, a . or empty segment, a first character . or -, a space or a
    bidirectional control in a path, anything after its extension, an uppercase or another extension, http, https://
    anywhere but at the start, a space, a no-break space, a line separator, a bidirectional control or a lone surrogate
    in a URL, 2,049 characters, 4,097 bytes, a number; shows blank, empty, on two lines or above 500 characters; a key
    missing or extra; an entry or the list no list or object. walk-new --record, walk-append and walk-append --record
    refuse a captures key alike, the file as it was."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))

    def caps(*c):
        return dict(CAP_SPEC, captures=list(c))
    for name, spec in (
            ("slot", caps(dict(CAP, slot="../x"))), ("after-9", caps(dict(CAP, after_step=9))),
            ("slot-twice", caps(CAP, dict(CAP, image="docs/b.png"))),
            ("image-dotdot", caps(dict(CAP, image="../x.png"))), ("image-upper", caps(dict(CAP, image="docs/a.PNG"))),
            ("image-http", caps(dict(CAP, image="http://x/a.png"))),
            ("url-space", caps(dict(CAP, image="https://x/a b.png"))),
            ("url-2049", caps(dict(CAP, image="https://x/" + "a" * (URL_CAP + 1 - len("https://x/"))))),
            ("shows-blank", caps(dict(CAP, shows=" \u00a0 "))),
            ("shows-empty", caps(dict(CAP, shows=""))), ("shows-501", caps(dict(CAP, shows="x" * 501))),
            ("shows-two-lines", caps(dict(CAP, shows="a\nb"))), ("after-0", caps(dict(CAP, after_step=0))),
            ("after-3", caps(dict(CAP, after_step=3))), ("after-bool", caps(dict(CAP, after_step=True))),
            ("after-string", caps(dict(CAP, after_step="2"))), ("after-float", caps(dict(CAP, after_step=2.0))),
            ("slot-65", caps(dict(CAP, slot="a" * 65))), ("slot-number", caps(dict(CAP, slot=1))),
            ("image-dot", caps(dict(CAP, image="docs/./a.png"))), ("image-empty", caps(dict(CAP, image="docs//a.png"))),
            ("image-absolute", caps(dict(CAP, image="/etc/x.png"))),
            ("image-4097", caps(dict(CAP, image="a/" * 2045 + "bcd.png"))),
            ("image-bmp", caps(dict(CAP, image="docs/a.bmp"))), ("image-number", caps(dict(CAP, image=1))),
            ("url-bidi", caps(dict(CAP, image="https://x/\u202ea.png"))),
            ("url-nbsp", caps(dict(CAP, image="https://x/\u00a0a.png"))),
            ("url-line", caps(dict(CAP, image="https://x/a\u2028.png"))),
            ("url-surrogate", caps(dict(CAP, image="https://x/\ud800.png"))),
            ("url-upper", caps(dict(CAP, image="HTTPS://x/a.png"))),
            ("image-inner-dotdot", caps(dict(CAP, image="docs/../x.png"))),
            ("image-space", caps(dict(CAP, image="docs/a b.png"))),
            ("image-bidi", caps(dict(CAP, image="docs/a\u202e.png"))),
            ("image-dot-first", caps(dict(CAP, image=".hidden.png"))),
            ("image-dash-first", caps(dict(CAP, image="-x.png"))),
            ("image-after-extension", caps(dict(CAP, image="docs/a.pngx"))),
            ("image-path-after-extension", caps(dict(CAP, image="docs/a.png/x"))),
            ("image-upper-svg", caps(dict(CAP, image="docs/a.Svg"))),
            ("url-not-first", caps(dict(CAP, image="x-https://y"))),
            ("no-image", caps({k: v for k, v in CAP.items() if k != "image"})), ("extra", caps(dict(CAP, note="x"))),
            ("entry-list", caps(["step-2"])), ("not-list", dict(CAP_SPEC, captures={"slot": "x"})),
            ("null", dict(CAP_SPEC, captures=None))):
        code, out, err = _wnew(top, tmp, spec, name, wid="U-1")
        _refused(code, out, err, WHY_STEPS_FILE)
        _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), name + ": nothing made")
    answer = _json_file(tmp, {"outcome": "confirmed"}, "answer.json")
    code, out, err = _rcall("walk-new", top, "--from", _json_file(tmp, dict(REC_SPEC, captures=[CAP]), "rn.json"),
                            "--answer", answer)
    _refused(code, out, err, WHY_STEPS_FILE)
    _true(not os.path.lexists(_rdir(top)), "walk-new --record: nothing made")
    _wput(top, _ec_example())
    _rput(top, _ec_record())
    before = (_wstat(top), _rstat(top))
    for name, verb, more in (("walk-append", _wcall, []), ("walk-append --record", _rcall, ["--answer", answer])):
        for k, add in enumerate(({"steps": [REC_STEP2], "captures": [CAP]}, {"steps": [REC_STEP2], "captures": []})):
            code, out, err = verb("walk-append", top, "--from", _json_file(tmp, add, "wa-%d.json" % k), *more,
                                  wid="W-001" if verb is _wcall else "U-001")
            _refused(code, out, err, WHY_STEPS_FILE)
            _eq(_IO["writes"], 0, name + ": nothing written")
    _eq((_wget(top), _rget(top), (_wstat(top), _rstat(top))),
        (_ec_example().encode("utf-8"), _ec_record().encode("utf-8"), before), "the walkthrough and the record")


def case_walk_check_image_outside_class(tmp):
    """A hand-written capture's image outside both classes, /etc/x.png, is in shape, named none, counted in
    images_outside_class and never printed. On read image is optional, a capture without one gaining no key; it is
    read as YAML reads its scalar -- plain, single-quoted, or with an escape YAML defines -- and one empty, null, or
    holding an escape YAML does not define is none; a capture whose slot is outside its class has no entry, its slot
    counted as before, and its image, where none, counted in images_outside_class all the same. A CRLF file reads
    alike."""
    line = "  - { slot: img-order-form, after_step: 2, shows: \"the empty order form with the item panel open\" }\n"
    _eq(_ec_example().count(line), 1, "EC section 4's capture line")
    data = _ec_example().replace(line, line[:-3] + ", image: \"/etc/x.png\" }\n")
    top = os.path.join(tmp, "one")
    _wput(top, data)
    code, out, err = _wcall("walk-check", top)
    _eq((code, err, _obj(out)), (0, "", dict(_wok([1, 2], slots=[dict(EC_SLOTS[0], image_kind="none")]),
                                            images_outside_class=1)), "/etc/x.png")
    _true("/etc" not in out, "an image outside its class is never printed")
    caps = ("  - { slot: s-1, after_step: 1, shows: \"x\", image: \"/etc/x.png\" }\n"
            "  - slot: s-2\n    after_step: 2\n    image: docs/a.png\n"
            "  - { slot: s-3, image: 'https://cdn.example/x.png' }\n"
            "  - { slot: s-4, image: \"docs/a\\x2epng\" }\n"
            "  - { slot: s-5, image: \"docs/a\\q.png\" }\n"
            "  - { slot: s-6, image: null }\n"
            "  - slot: s-7\n    image:\n"
            "  - { slot: ../x, image: \"/etc/y.png\" }\n"
            "  - { slot: ../y, image: docs/b.png }\n")
    want = dict(_wok([1, 2], outside=2, slots=EC_SLOTS + [
        {"slot": "s-1", "after_step": 1, "image_kind": "none"},
        {"slot": "s-2", "after_step": 2, "image": "docs/a.png", "image_kind": "path"},
        {"slot": "s-3", "after_step": None, "image_kind": "url"},
        {"slot": "s-4", "after_step": None, "image": "docs/a.png", "image_kind": "path"},
        {"slot": "s-5", "after_step": None, "image_kind": "none"},
        {"slot": "s-6", "after_step": None, "image_kind": "none"},
        {"slot": "s-7", "after_step": None, "image_kind": "none"}]), images_outside_class=5)
    for name, text in (("lf", _ec_example() + caps), ("crlf", (_ec_example() + caps).replace("\n", "\r\n"))):
        top = os.path.join(tmp, name)
        _wput(top, text)
        code, out, err = _wcall("walk-check", top)
        _eq((code, err, _obj(out)), (0, "", want), name)
        _true("/etc" not in out and "cdn.example" not in out and "\\q" not in out, name + ": nothing out printed")


def case_walk_check_no_image_unchanged(tmp):
    """Where no capture holds image, walk-check prints what it printed before the key: on EC section 4's first
    example, a literal taken from the script before it, byte for byte; on captures: [], a block capture, and one
    whose slot is outside its class, no image key at all."""
    top = os.path.join(tmp, "top")
    _wput(top, _ec_example())
    _eq(_wcall("walk-check", top), (0, EC_CHECK_OUT, ""), "EC section 4's example")
    head = "walkthrough:\n  id: W-001\n  unit: U-001\n"
    for name, data in (("empty", head + "captures: []\n"), ("block", head + "captures:\n  - slot: a\n    shows: x\n"),
                       ("outside", head + "captures:\n  - { slot: ../x, after_step: 1 }\n")):
        _wput(top, data)
        code, out, err = _wcall("walk-check", top)
        _eq((code, err, _obj(out)["shape"]), (0, "", "ok"), name)
        _true("image" not in out, name + ": no image key")


def case_walk_new_from_record(tmp):
    """walk-new --from holding from_record and a record_step takes, from EC section 4's record example, the record's
    role, environment and preconditions and its confirmed step 1 -- action, target and expect, decoded from its lines,
    its result dropped -- and writes the bytes walk-new writes from the equivalent full --from, no result: among them;
    the record keeps its bytes and inode. A CRLF record reads as the same record and gives the same bytes. Escaped
    texts come back as their texts, and three preconditions in the record's order; record_step without from_record,
    twice, and from_record with no record_step and with captures, each take what they name and no more."""
    full = dict(REC_SPEC, steps=[REC_SPEC["steps"][0], FROM_STEP2])
    for name, data in (("lf", _ec_record()), ("crlf", _ec_record().replace("\n", "\r\n")), ("full", None)):
        top = os.path.join(tmp, name)
        os.makedirs(os.path.join(top, BACKLOG_DIR))
        if data is not None:
            _rput(top, data)
        before = _rstat(top) if data is not None else None
        code, out, err = _wnew(top, tmp, FROM_SPEC if data is not None else full, name)
        _eq((code, err, _obj(out)), (0, "", {"created": True, "steps": [1, 2]}), name)
        _eq(_wget(top, "U-001").decode("utf-8"), FROM_TEXT, name)
        _true(b"result:" not in _wget(top, "U-001"), name + ": no result")
        if data is not None:
            _eq((_rget(top), _rstat(top)), (data.encode("utf-8"), before), name + ": the record untouched")
            _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR, WALK_DIR))), ["U-001.yml"], name + ": one file")
    escaped = REC_HEAD.replace("  role: \"customer\"", "  role: \"customer \\\"admin\\\" \\u202E\"").replace(
        "  - \"catalog seeded\"", "  - \"z\"\n  - \"a \\\\ b\"\n  - \"m\"") + (
        "  - n: 1\n    action: click\n    target: { label: \"Add \\\"item\\\"\", value: \"x\" }\n"
        "    expect: { kind: \"visible\", text: \"\\u2066y\" }\n    result: { outcome: confirmed }\n")
    step1 = {"action": "click", "target": {"label": "Add \"item\"", "value": "x"},
             "expect": {"kind": "visible", "text": "\u2066y"}}
    head = {"role": "r", "environment": "e", "preconditions": []}
    capture = {"slot": "s", "after_step": 1, "shows": "x", "image": "docs/s.png"}
    for name, record, spec, equal in (
            ("escaped", escaped, {"unit": "U-001", "from_record": True, "steps": [{"record_step": 1}]},
             dict(REC_SPEC, role="customer \"admin\" \u202e", preconditions=["z", "a \\ b", "m"], steps=[step1])),
            ("step-twice", _ec_record(), dict(head, unit="U-001", steps=[{"record_step": 1}, {"record_step": 1}]),
             dict(head, unit="U-001", steps=[REC_SPEC["steps"][0]] * 2)),
            ("head-alone", _ec_record(), {"unit": "U-001", "from_record": True, "steps": [FROM_STEP2],
                                          "captures": [capture]},
             dict(REC_SPEC, steps=[FROM_STEP2], captures=[capture]))):
        texts = []
        for k, (got_spec, rec) in enumerate(((spec, record), (equal, None))):
            top = os.path.join(tmp, "%s-%d" % (name, k))
            os.makedirs(os.path.join(top, BACKLOG_DIR))
            if rec is not None:
                _rput(top, rec)
                _eq(_rcheck(top)["form"], WRITTEN, name + ": the record in form")
            code, out, err = _wnew(top, tmp, got_spec, "%s-%d" % (name, k))
            _eq((code, err), (0, ""), "%s %d" % (name, k))
            texts.append(_wget(top, "U-001"))
        _eq(texts[0], texts[1], name + ": the bytes of the equivalent full --from")
        _true(b"result:" not in texts[0], name + ": no result")


def case_walk_new_record_step_refused(tmp):
    """A record_step naming a differs step (2), a blocked one (3) or none (9) is exit 3, record-step, line and reason
    null, nothing written, with from_record or without it. A record_step or a from_record outside its class -- 0, -1,
    a boolean, a string, a float, ten digits, a second key, null; from_record false, 1, a string or null, or beside
    role, environment or preconditions; record_step with no head -- is exit 2, --from read and the record not. walk-new
    --record, walk-append and walk-append --record refuse record_step and from_record alike. With the walkthrough
    already standing, the record's refusal still comes first, never exists, the walkthrough as it was."""
    one = REC_SPEC["steps"][0]
    head = {k: REC_SPEC[k] for k in ("role", "environment", "preconditions")}
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    before = _rstat(top)
    step = {"refused": "record-step", "line": None, "reason": None}
    for n in (2, 3, 9):
        for k, spec in enumerate(({"unit": "U-001", "from_record": True, "steps": [{"record_step": n}]},
                                  dict(head, unit="U-001", steps=[one, {"record_step": n}]))):
            code, out, err = _wnew(top, tmp, spec, "step-%d-%d" % (n, k))
            _eq((code, err, _obj(out), _IO["writes"]), (3, "", step, 0), "record_step %d (%d)" % (n, k))
            _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), "%d: nothing made" % n)
    for name, spec in (
            ("step-0", {"record_step": 0}), ("step-negative", {"record_step": -1}),
            ("step-bool", {"record_step": True}),
            ("step-string", {"record_step": "1"}), ("step-float", {"record_step": 1.0}),
            ("step-ten-digits", {"record_step": 1000000000}), ("step-null", {"record_step": None}),
            ("step-two-keys", {"record_step": 1, "action": "click"})):
        code, out, err = _wnew(top, tmp, {"unit": "U-001", "from_record": True, "steps": [spec]}, name)
        _refused(code, out, err, WHY_STEPS_FILE)
        _eq(_IO["reads"], 1, name + ": the record not read")
    for name, spec in (
            ("from-false", {"unit": "U-001", "from_record": False, "steps": [one]}),
            ("from-one", {"unit": "U-001", "from_record": 1, "steps": [one]}),
            ("from-string", {"unit": "U-001", "from_record": "true", "steps": [one]}),
            ("from-null", {"unit": "U-001", "from_record": None, "steps": [one]}),
            ("from-role", {"unit": "U-001", "from_record": True, "role": "customer", "steps": [one]}),
            ("from-environment", {"unit": "U-001", "from_record": True, "environment": "staging", "steps": [one]}),
            ("from-preconditions", {"unit": "U-001", "from_record": True, "preconditions": [], "steps": [one]}),
            ("from-all", dict(REC_SPEC, from_record=True)),
            ("no-head", {"unit": "U-001", "steps": [{"record_step": 1}]}),
            ("no-unit", {"from_record": True, "steps": [one]})):
        code, out, err = _wnew(top, tmp, spec, name)
        _refused(code, out, err, WHY_STEPS_FILE)
        _eq(_IO["reads"], 1, name + ": the record not read")
    _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), "nothing made")
    answer = _json_file(tmp, {"outcome": "confirmed"}, "answer.json")
    other = os.path.join(tmp, "other")
    os.makedirs(os.path.join(other, BACKLOG_DIR))
    for k, spec in enumerate((dict(REC_SPEC, steps=[{"record_step": 1}]),
                              {"unit": "U-001", "from_record": True, "steps": [one]})):
        code, out, err = _rcall("walk-new", other, "--from", _json_file(tmp, spec, "rn-%d.json" % k),
                                "--answer", answer)
        _refused(code, out, err, WHY_STEPS_FILE)
    _true(not os.path.lexists(_rdir(other)), "walk-new --record: nothing made")
    _wput(top, _ec_example())
    walk = _wstat(top)
    for k, add in enumerate(({"steps": [{"record_step": 1}]}, {"steps": [one], "from_record": True})):
        for verb, more, wid in ((_wcall, [], "W-001"), (_rcall, ["--answer", answer], "U-001")):
            code, out, err = verb("walk-append", top, "--from", _json_file(tmp, add, "wa-%d.json" % k), *more, wid=wid)
            _refused(code, out, err, WHY_STEPS_FILE)
            _eq(_IO["writes"], 0, "walk-append: nothing written")
    _eq((_wget(top), _rget(top), _wstat(top), _rstat(top)),
        (_ec_example().encode("utf-8"), _ec_record().encode("utf-8"), walk, before), "the walkthrough and the record")
    _wput(top, _ec_example(), "U-001")
    standing = (_wget(top, "U-001"), _wstat(top, "U-001"))
    code, out, err = _wnew(top, tmp, {"unit": "U-001", "from_record": True, "steps": [{"record_step": 9}]}, "standing")
    _eq((code, err, _obj(out), _IO["writes"]), (3, "", step, 0), "standing: record-step, not exists")
    _eq((_wget(top, "U-001"), _wstat(top, "U-001")), standing, "standing: the walkthrough as it was")


def case_walk_new_record_absent(tmp):
    """walk-new taking from the record where nothing stands at its path -- records absent, or no entry of that name in
    it -- is exit 3, record-absent, line and reason null, nothing made, by from_record or a record_step alike. Anything
    else standing there is the reader's to refuse, exit 2, with its own line, nothing read or written: a link, one to
    nothing among them, a FIFO, a directory; records a link, one to nothing, or a file. --from's own class is tested
    first: outside it, exit 2, where no record stands; and the name last: with the walkthrough already standing,
    record-absent, never exists, the walkthrough as it was."""
    absent = {"refused": "record-absent", "line": None, "reason": None}
    head = {k: REC_SPEC[k] for k in ("role", "environment", "preconditions")}
    one = REC_SPEC["steps"][0]
    for name, spec in (("no-records", {"unit": "U-001", "from_record": True, "steps": [one]}),
                       ("no-record", {"unit": "U-001", "from_record": True, "steps": [one]}),
                       ("step-alone", dict(head, unit="U-001", steps=[{"record_step": 1}]))):
        top = os.path.join(tmp, name)
        os.makedirs(os.path.join(top, BACKLOG_DIR) if name == "no-records" else _rdir(top))
        code, out, err = _wnew(top, tmp, spec, name)
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", absent, 0), name)
        _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), name + ": no walkthroughs made")
        _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR))), [] if name == "no-records" else [RECORD_DIR], name)
        bad = dict(spec, captures=[dict(CAP, after_step=9)])
        code, out, err = _wnew(top, tmp, bad, name + "-bad")
        _refused(code, out, err, WHY_STEPS_FILE)
        _wput(top, _ec_example(), "U-001")
        standing = (_wget(top, "U-001"), _wstat(top, "U-001"))
        code, out, err = _wnew(top, tmp, spec, name + "-standing")
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", absent, 0), name + ": standing, record-absent, not exists")
        _eq((_wget(top, "U-001"), _wstat(top, "U-001")), standing, name + ": standing, the walkthrough as it was")
    elsewhere = os.path.join(tmp, "elsewhere")
    _rput(elsewhere, _ec_record())
    nothing = os.path.join(tmp, "nothing")

    def records_as(make):
        def put(top):
            os.rmdir(_rdir(top))
            make(_rdir(top))
        return put
    for name, why, put in (
            ("link", WHY_RECORD_FILE, lambda top: os.symlink(_rpath(elsewhere), _rpath(top))),
            ("dangling", WHY_RECORD_FILE, lambda top: os.symlink(nothing, _rpath(top))),
            ("fifo", WHY_RECORD_FILE, lambda top: os.mkfifo(_rpath(top))),
            ("dir", WHY_RECORD_FILE, lambda top: os.mkdir(_rpath(top))),
            ("records-link", WHY_RECORD_DIR, records_as(lambda p: os.symlink(_rdir(elsewhere), p))),
            ("records-dangling", WHY_RECORD_DIR, records_as(lambda p: os.symlink(nothing, p))),
            ("records-file", WHY_RECORD_DIR, records_as(lambda p: open(p, "wb").close()))):
        top = os.path.join(tmp, name)
        os.makedirs(_rdir(top))
        put(top)
        code, out, err = _wnew(top, tmp, {"unit": "U-001", "from_record": True, "steps": [one]}, name)
        _refused(code, out, err, why)
        _eq((_IO["reads"], _IO["writes"]), (1, 0), name + ": the record not read, nothing written")
        _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), name + ": nothing made")
    _eq(_rget(elsewhere), _ec_record().encode("utf-8"), "the link's target")
    _eq(os.listdir(_rdir(elsewhere)), ["U-001.yml"], "nothing made there")
    # records readable and not searchable: whether a record stands there cannot be told, so it is no record-absent but
    # the reader's refusal. Where the mode binds nobody (a superuser), the row has nothing to test.
    top = os.path.join(tmp, "unsearchable")
    _rput(top, _ec_record())
    os.chmod(_rdir(top), 0o400)
    try:
        try:
            os.stat(_rpath(top))
            binds = False
        except PermissionError:
            binds = True
        if binds:
            code, out, err = _wnew(top, tmp, {"unit": "U-001", "from_record": True, "steps": [one]}, "unsearchable")
            _refused(code, out, err, WHY_RECORD_FILE)
    finally:
        os.chmod(_rdir(top), 0o700)


def case_walk_new_record_out_of_form(tmp):
    """walk-new taking from a record out of its form is exit 3, record-form, with walk-check --record's line and
    reason -- a comment line, line -- and from one out of its shape, with walk-check's -- a captures:, top-key; from a
    record whose unit is not --from's, U-002, record-form with line null and reason unit, a word no shape or form
    reason is. record-form comes before record-step, and before exists, with the walkthrough already standing; nothing
    is written, the record keeps its bytes and the walkthrough its own."""
    rec = _ec_record()
    target1 = "    target: \"/orders/new\"\n"
    comment = rec.replace(target1, "    # by hand\n" + target1)
    shape = rec + "captures: []\n"
    unit2 = rec.replace("  unit: U-001\n", "  unit: U-002\n")
    head = {k: REC_SPEC[k] for k in ("role", "environment", "preconditions")}
    for name, data, line, reason in (("comment", comment, _line_of(comment, "    # by hand"), "line"),
                                     ("shape", shape, _line_of(shape, "captures: []"), "top-key"),
                                     ("unit", unit2, None, "unit")):
        top = os.path.join(tmp, name)
        _rput(top, data)
        before = _rstat(top)
        for k, spec in enumerate(({"unit": "U-001", "from_record": True, "steps": [{"record_step": 1}]},
                                  {"unit": "U-001", "from_record": True, "steps": [{"record_step": 9}]},
                                  dict(head, unit="U-001", steps=[{"record_step": 9}]))):
            code, out, err = _wnew(top, tmp, spec, "%s-%d" % (name, k))
            _eq((code, err, _obj(out), _IO["writes"]),
                (3, "", {"refused": "record-form", "line": line, "reason": reason}, 0), "%s %d" % (name, k))
        _eq((_rget(top), _rstat(top)), (data.encode("utf-8"), before), name + ": the record untouched")
        _true(not os.path.lexists(os.path.join(top, BACKLOG_DIR, WALK_DIR)), name + ": nothing made")
        _wput(top, _ec_example(), "U-001")
        standing = (_wget(top, "U-001"), _wstat(top, "U-001"))
        code, out, err = _wnew(top, tmp, {"unit": "U-001", "from_record": True, "steps": [{"record_step": 1}]},
                               name + "-standing")
        _eq((code, err, _obj(out), _IO["writes"]),
            (3, "", {"refused": "record-form", "line": line, "reason": reason}, 0), name + ": standing, not exists")
        _eq((_wget(top, "U-001"), _wstat(top, "U-001")), standing, name + ": standing, the walkthrough as it was")
    _eq(_rcheck(os.path.join(tmp, "unit"))["form"], WRITTEN, "U-002's record is in its form")
    _true("unit" not in WALK_REASONS + FORM_REASONS, "unit is no shape or form reason")


def case_walk_new_unchanged_without_new_keys(tmp):
    """Without captures, record_step and from_record -- or with captures [] -- walk-new prints and writes what it did
    before them: stdout and the file's bytes equal literals taken from the script before it (base 9bf68569d)."""
    top = os.path.join(tmp, "top")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    one = ('{\n  "created": true,\n  "steps": [\n    1\n  ]\n}\n',
           b'walkthrough:\n  id: U-002\n  unit: U-001\n  role: "customer"\n  environment: "staging"\n'
           b'preconditions:\n  - "catalog seeded"\nsteps:\n  - n: 1\n    action: navigate\n'
           b'    target: "/orders/new"\n    expect: { kind: "heading", text: "New order" }\n')
    three = ('{\n  "created": true,\n  "steps": [\n    1,\n    2,\n    3\n  ]\n}\n',
             b'walkthrough:\n  id: U-003\n  unit: U-001\n  role: "customer \\"admin\\""\n'
             b'  environment: "staging \\u202E"\npreconditions: []\nsteps:\n  - n: 1\n    action: navigate\n'
             b'    target: "/orders/new"\n    expect: { kind: "heading", text: "New order" }\n  - n: 2\n'
             b'    action: click\n    target: { label: "Add \\"item\\"" }\n'
             b'    expect: { kind: "visible", label: "Item details" }\n  - n: 3\n    action: wait\n'
             b'    target: ""\n    expect: { kind: "visible" }\n')
    empty = dict(NEW_SPEC, preconditions=[])
    for wid, spec, (stdout, data) in (("U-002", REC_SPEC, one), ("U-003", empty, three),
                                      ("U-002", dict(REC_SPEC, captures=[]), one),
                                      ("U-003", dict(empty, captures=[]), three)):
        if os.path.lexists(_wpath(top, wid)):
            os.remove(_wpath(top, wid))
        code, out, err = _wnew(top, tmp, spec, wid + str(len(spec)), wid=wid)
        _eq((code, out, err), (0, stdout, ""), wid + " stdout")
        _eq(_wget(top, wid), data, wid + " bytes")
    _true(not os.path.lexists(_rdir(top)), "no records made")


def case_walk_ec_captured_example_in_shape(tmp):
    """EC section 4's captured example, read from the reference itself, is in shape, its one slot's image a path,
    printed; and walk-new writes it byte for byte from the --from holding its values."""
    _eq(_ec_text().count(IMAGE_LEAD), 1, "the paragraph's lead, once")
    example = _ec_captured()
    top = os.path.join(tmp, "top")
    _wput(top, example, "U-002")
    slot = {"slot": "step-1", "after_step": 1, "image": "docs/assets/U-002/step-1.png", "image_kind": "path"}
    _eq(_wcheck(top, "U-002"), dict(_wok([1], slots=[slot], wid="U-002", unit="U-002"), images_outside_class=0))
    spec = {"unit": "U-002", "role": "customer", "environment": "staging", "preconditions": [],
            "steps": [{"action": "navigate", "target": "/orders/new",
                       "expect": {"kind": "heading", "text": "New order"}}],
            "captures": [{"slot": "step-1", "after_step": 1, "shows": "the empty order form",
                          "image": "docs/assets/U-002/step-1.png"}]}
    top = os.path.join(tmp, "new")
    os.makedirs(os.path.join(top, BACKLOG_DIR))
    code, out, err = _wnew(top, tmp, spec, "captured", wid="U-002")
    _eq((code, err), (0, ""), "walk-new")
    _eq(_wget(top, "U-002"), example.encode("utf-8"), "walk-new writes the captured example")


def case_walk_capture_keys_pinned(tmp):
    """EC section 4's *In shape* bullet names a capture's keys, exactly CAPTURE_KEYS, in order; its *Out of shape*
    bullet counts them in words. *A capture's image* gives the two classes as the script holds them: IMAGE_PATH as
    IMAGE_PATH_RE's pattern, anchored, its one regular expression; at most IMAGE_PATH_CAP bytes; a URL opening
    URL_PREFIX, at most URL_CAP characters; each once."""
    sec = _ec_section(4)
    lines = sec[sec.index(WALK_LEAD):].split("\n")
    bullet = next(ln for ln in lines if ln.startswith("- **In shape:**"))
    _eq(bullet.count(CAPTURE_KEYS_PHRASE), 1, "the In shape bullet names the keys once")
    span = bullet.split(CAPTURE_KEYS_PHRASE, 1)[1].split(";", 1)[0]
    _eq(tuple(re.findall(r"`([a-z_]+)`", span)), CAPTURE_KEYS, "the In shape bullet's capture keys")
    out = next(ln for ln in lines if ln.startswith("- **Out of shape**"))
    _eq(out.count("with its keys among the %s (`capture`)" % NUMBER_WORDS[len(CAPTURE_KEYS)]), 1,
        "the Out of shape bullet counts them")
    para = sec[sec.index(IMAGE_LEAD):].split("\n\n", 1)[0]
    _eq(re.findall(r"`(\^[^`]*\$)`", para), ["^" + IMAGE_PATH_RE.pattern + "$"], "IMAGE_PATH, as the script's")
    for text in ("at most {:,} bytes".format(IMAGE_PATH_CAP), "opening `%s`" % URL_PREFIX,
                 "at most {:,} characters".format(URL_CAP)):
        _eq(para.count(text), 1, "the paragraph gives " + text)


def case_capture_image_path_pinned(tmp):
    """docs-capture.md's pre-placement test -- which /docs-capture runs at its Phase 8 on each image's placement path,
    in the place of the walk's class test's ref, which needs a page -- holds IMAGE_PATH's pattern once in that file,
    as one raw Python literal equal to IMAGE_PATH_RE.pattern. walk-new's class is the authority: run from the file's
    own bytes on a path in the class, one holding a space, one whose extension is upper case, one climbing out by ..,
    one with text after its extension and one over IMAGE_PATH_CAP bytes, the program agrees with _image_class, which
    walk-new holds a capture's image to, and, on each within the cap, with IMAGE_PATH_RE -- printing the path and
    exiting 0 where the class takes it, and printing class and exiting 1 where not; and a path holding an empty or a
    . segment it prints made plain, in that class. The last two inputs catch a program that matches a prefix only, or
    that drops the cap."""
    with open(DC_PATH, encoding="utf-8") as fh:
        dc = fh.read()
    literal = 'r"' + IMAGE_PATH_RE.pattern + '"'
    _eq(dc.count(IMAGE_PATH_RE.pattern), 1, "docs-capture.md holds IMAGE_PATH's pattern once")
    _eq(dc.count(literal), 1, "as one raw Python literal")
    at = dc.index(literal)
    start, end = dc.rfind("python3 -I -c '", 0, at), dc.find("'", at)
    _true(start != -1 and "'" not in dc[start + len("python3 -I -c '"):at] and end != -1,
          "the literal stands inside a python3 -I -c program")
    program = dc[start + len("python3 -I -c '"):end]
    long_path = "a/" * 2100 + "x.png"
    _true(IMAGE_PATH_RE.fullmatch(long_path) is not None and len(long_path.encode("utf-8")) > IMAGE_PATH_CAP,
          "the long path is in the pattern and over the cap, so the cap alone refuses it")
    for path in ("docs/assets/U-1/step-1.png", "docs/a b.png", "docs/x.PNG", "../x.png", "docs/x.png.md", long_path):
        takes = _image_class(path) == "path"
        if path != long_path:
            _eq(IMAGE_PATH_RE.fullmatch(path) is not None, takes,
                "walk-new's class and IMAGE_PATH_RE agree on %r" % path)
        ran = subprocess.run([sys.executable, "-I", "-c", program, path], capture_output=True)
        _eq((ran.returncode, ran.stdout.decode("utf-8", "replace")), (0, path + "\n") if takes else (1, "class\n"),
            "the pre-placement test on %r" % path[:40])
    # A path it makes plain -- an empty or a . segment set aside -- comes out in walk-new's class, never as given.
    for path, plain in (("docs//assets/U-1/step-1.png", "docs/assets/U-1/step-1.png"),
                        ("./internal/x.png", "internal/x.png")):
        ran = subprocess.run([sys.executable, "-I", "-c", program, path], capture_output=True)
        _eq((ran.returncode, ran.stdout.decode("utf-8", "replace")), (0, plain + "\n"), "made plain: %r" % path)
        _eq(_image_class(plain), "path", "and in walk-new's class")


# ---- backlog-run.md section 11's image program: save ----

# The name save gives its temporary file in the capture folder, before it links it to notes.md.
SAVE_TMP = ".dc-notes-"
SHOTS = ["01-form.png", "02-item.png"]


def _image_program():
    """backlog-run.md section 11's image program: the text between its python3 -I -c ' and the quote closing it, read
    from the reference's own bytes, as case_slot_comment_pinned reads docs-verify.md's slot program, so every save
    case runs the program the reference gives its commands, never a copy; it holds save's temporary name once."""
    with open(BR_PATH, encoding="utf-8") as fh:
        br = fh.read()
    sec = br[br.index("\n## 11. Images\n"):br.index("\n## 12. ")]
    lead = "python3 -I -c '"
    start = sec.index(lead, sec.index("**The image program**")) + len(lead)
    program = sec[start:sec.index("'", start)]
    _eq(program.count('"' + SAVE_TMP + '"'), 1, "the image program holds save's temporary name once")
    return program


def _devino(path):
    s = os.stat(path)
    return "%d:%d" % (s.st_dev, s.st_ino)


def _save_fixture(tmp, data=b"01. Open the order form.\n02. Add an item.\n"):
    """A capture folder holding two screenshots, and the run's draft in a walk directory beside it: (the folder, the
    draft, the folder's <dev>:<ino>, the draft's SHA-256)."""
    folder, walk = os.path.join(tmp, "capture"), os.path.join(tmp, "walk")
    os.makedirs(folder)
    os.makedirs(walk)
    for name in SHOTS:
        with open(os.path.join(folder, name), "wb") as fh:
            fh.write(b"\x89PNG\r\n\x1a\n")
    draft = os.path.join(walk, "draft.md")
    with open(draft, "wb") as fh:
        fh.write(data)
    return folder, draft, _devino(folder), hashlib.sha256(data).hexdigest()


def _save(folder, draft, devino, digest):
    """save, run from backlog-run.md's bytes as its command runs it, each value one argument: (exit, stdout,
    stderr)."""
    ran = subprocess.run([sys.executable, "-I", "-c", _image_program(), "save", folder, draft, devino, digest],
                         capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
    return ran.returncode, ran.stdout.decode("utf-8", "replace"), ran.stderr.decode("utf-8", "replace")


SAVE_CALLS = ("fsync", "fstat", "read", "unlink")
SAVE_EIO = OSError(errno.EIO, "failed (the self-test's)")


def _save_in(folder, draft, devino, digest, link=None, opened=None, fail=None, before=None):
    """save, run in this process from backlog-run.md's bytes: os.link replaced by `link` where one is given, and
    `opened(path, flags)` called before each os.open the program makes. For each of SAVE_CALLS, `before`, {name: f},
    calls f(n) before the program's n-th call of os.<name>, from 1, and `fail`, {name: (numbers, exception)}, makes
    the calls of those numbers raise it. Each descriptor the program opened is closed after it. (exit, stdout)."""
    real = {n: getattr(os, n) for n in ("link", "open") + SAVE_CALLS}
    argv, fds, counts, code, out = sys.argv, [], dict.fromkeys(SAVE_CALLS, 0), None, io.StringIO()

    def opener(path, flags, mode=0o777, *, dir_fd=None):
        if opened:
            opened(path, flags)
        fd = real["open"](path, flags, mode, dir_fd=dir_fd)
        fds.append(fd)
        return fd

    def counted(name):
        def call(*args, **kwargs):
            counts[name] += 1
            if before and name in before:
                before[name](counts[name])
            if fail and name in fail and counts[name] in fail[name][0]:
                raise fail[name][1]
            return real[name](*args, **kwargs)
        return call

    try:
        if link is not None:
            os.link = link
        os.open, sys.argv = opener, ["-c", "save", folder, draft, devino, digest]
        for name in SAVE_CALLS:
            setattr(os, name, counted(name))
        with contextlib.redirect_stdout(out):
            try:
                exec(compile(_image_program(), BR_PATH, "exec"), {"__name__": "__main__"})
            except SystemExit as e:
                code = e.code
    finally:
        for name, f in real.items():
            setattr(os, name, f)
        sys.argv = argv
        for fd in sorted(set(fds)):
            try:
                os.close(fd)
            except OSError:
                pass
    return code, out.getvalue()


def _link_raising(code, before=None):
    """An os.link that raises `code`, having run `before` first where one is given."""
    def link(*args, **kwargs):
        if before:
            before()
        raise OSError(code, os.strerror(code))
    return link


def _save_left(folder):
    """The folder's names besides its screenshots, in order."""
    return sorted(n for n in os.listdir(folder) if n not in SHOTS)


def case_image_save_writes(tmp):
    """save writes the approved draft into the capture folder as notes.md, once: it prints saved and exits 0;
    notes.md's bytes are the draft's, a regular file of one link, mode 0666 less the umask; and nothing else in the
    folder changed -- no .dc-notes- file left beside it. A draft of exactly 1 MiB, the read's bound, is saved too."""
    folder, draft, devino, digest = _save_fixture(tmp)
    _eq(_save(folder, draft, devino, digest), (0, "saved\n", ""), "save")
    notes = os.path.join(folder, "notes.md")
    _eq(_bytes_of(notes), _bytes_of(draft), "notes.md holds the draft's bytes")
    mask = os.umask(0)
    os.umask(mask)
    st = os.lstat(notes)
    _eq((stat.S_ISREG(st.st_mode), st.st_nlink, stat.S_IMODE(st.st_mode)), (True, 1, 0o666 & ~mask),
        "a regular file of one link, mode 0666 less the umask")
    _eq(_save_left(folder), ["notes.md"], "notes.md alone added; no .dc-notes- file left")
    sub = os.path.join(tmp, "bound")
    os.makedirs(sub)
    folder, draft, devino, digest = _save_fixture(sub, b"01. x\n" * 174762 + b"0123")
    _eq((len(_bytes_of(draft)), _save(folder, draft, devino, digest)), (1048576, (0, "saved\n", "")),
        "a draft of exactly 1 MiB")
    _eq(_bytes_of(os.path.join(folder, "notes.md")), _bytes_of(draft), "its bytes saved whole")


def case_image_save_refuses_existing(tmp):
    """A notes.md already in the folder is never written over: save prints exists and exits 1, its bytes unchanged,
    no .dc-notes- file left. A notes.md that is a link, its target absent, is refused alike, nothing followed: the
    link stands and its target is never made."""
    folder, draft, devino, digest = _save_fixture(tmp)
    notes = os.path.join(folder, "notes.md")
    with open(notes, "wb") as fh:
        fh.write(b"01. The person's own line.\n")
    _eq(_save(folder, draft, devino, digest), (1, "exists\n", ""), "save where a notes.md stands")
    _eq(_bytes_of(notes), b"01. The person's own line.\n", "its bytes unchanged")
    _eq(_save_left(folder), ["notes.md"], "no .dc-notes- file left")
    os.unlink(notes)
    target = os.path.join(tmp, "elsewhere.md")
    os.symlink(target, notes)
    _eq(_save(folder, draft, devino, digest), (1, "exists\n", ""), "save where notes.md is a link")
    _true(os.path.islink(notes) and not os.path.lexists(target), "the link stands, its target never made")
    _eq(_save_left(folder), ["notes.md"], "no .dc-notes- file left")


def case_image_save_refuses_moved_folder(tmp):
    """save holds the folder to the <dev>:<ino> it is given: another directory's prints moved and exits 1; so does the
    folder replaced by a link to the very directory it was, which O_NOFOLLOW alone refuses, the device and inode
    being that directory's; and so does the folder gone. A path whose last segment is empty, . or .. -- the link
    with a / or a /. after it, which would carry it past O_NOFOLLOW, and the directory itself with a / after it --
    prints moved before anything is opened. Nothing is written in either directory."""
    folder, draft, devino, digest = _save_fixture(tmp)
    other = os.path.join(tmp, "other")
    os.makedirs(other)
    _eq(_save(folder, draft, _devino(other), digest), (1, "moved\n", ""), "another directory's <dev>:<ino>")
    _eq(_save(folder + "/", draft, devino, digest), (1, "moved\n", ""), "the folder with a / after it")
    was = os.path.join(tmp, "capture-was")
    os.rename(folder, was)
    os.symlink(was, folder)
    _eq(_save(folder, draft, devino, digest), (1, "moved\n", ""), "the folder replaced by a link to it")
    for tail in ("/", "/."):
        _eq(_save(folder + tail, draft, devino, digest), (1, "moved\n", ""), "the link with %s after it" % tail)
    os.unlink(folder)
    _eq(_save(folder, draft, devino, digest), (1, "moved\n", ""), "the folder gone")
    _eq((_save_left(was), os.listdir(other)), ([], []), "nothing written in either directory")


def case_image_save_hash_mismatch(tmp):
    """save reads the draft once and holds it to the approved hash: a draft that is not the hashed bytes prints hash
    and exits 1. A draft that is no regular file -- a link to a file holding the hashed bytes, a FIFO, which it never
    blocks on, a directory, or nothing -- prints not-file and exits 1. A draft past 1 MiB, the read's bound, prints
    hash though the hash given is its own; and any failure of the read, a MemoryError among them, prints not-file,
    never a traceback. Nothing is written in any of them."""
    folder, draft, devino, digest = _save_fixture(tmp)
    _eq(_save(folder, draft, devino, hashlib.sha256(b"01. Other bytes.\n").hexdigest()), (1, "hash\n", ""),
        "a draft that is not the hashed bytes")
    big = b"01. x\n" * 174762 + b"01234"
    with open(draft + ".big", "wb") as fh:
        fh.write(big)
    _eq((len(big), _save(folder, draft + ".big", devino, hashlib.sha256(big).hexdigest())),
        (1048577, (1, "hash\n", "")), "a draft past 1 MiB, its own hash given")
    _eq(_save_in(folder, draft, devino, digest, fail={"read": ((1,), MemoryError())}), (1, "not-file\n"),
        "the read failing with a MemoryError")
    real = draft + ".real"
    os.rename(draft, real)
    os.symlink(real, draft)
    _eq(_save(folder, draft, devino, digest), (1, "not-file\n", ""), "a link to the hashed bytes")
    os.unlink(draft)
    os.mkfifo(draft)
    _eq(_save(folder, draft, devino, digest), (1, "not-file\n", ""), "a FIFO")
    os.unlink(draft)
    os.mkdir(draft)
    _eq(_save(folder, draft, devino, digest), (1, "not-file\n", ""), "a directory")
    os.rmdir(draft)
    _eq(_save(folder, draft, devino, digest), (1, "not-file\n", ""), "nothing")
    _eq(_save_left(folder), [], "nothing written")


def case_image_save_link_fallback(tmp):
    """Where the file system takes no hard link, save creates notes.md exclusively instead. Run in this process from
    backlog-run.md's bytes, os.link raising EPERM, EOPNOTSUPP, ENOTSUP -- EOPNOTSUPP's value on Linux, its own on
    macOS -- or EXDEV: saved, exit 0, the bytes equal, no .dc-notes- file left. A notes.md placed meanwhile, before
    the create: exists, exit 1, its bytes unchanged. After a good link, a temporary file already gone when save
    removes it is no failure: saved. The read-back made to see other bytes -- another writer renaming a file over
    notes.md after the fallback's create, and after a real link -- exits 3, printing nothing, notes.md left as it
    stands and no .dc-notes- file left; so does a read-back that cannot open notes.md, a link renamed over it, which
    it never follows and leaves standing; and so does one that finds no regular file, a FIFO renamed over the
    notes.md of an empty draft, whose read would give the same no bytes. The temporary file's removal failing after
    a good link exits 3 too, notes.md as it stands. And a failure before the link or within the fallback's create --
    the temporary file's sync, the fstat of its descriptor, the fallback's own sync, a link failing with another
    error -- exits 2, printing nothing, leaving no file of the program's own: no notes.md, no .dc-notes- file; and
    where another writer renamed a file over the notes.md it created before its sync failed, it removes nothing but
    its own, and theirs stands."""
    k = [0]

    def fixture():
        k[0] += 1
        sub = os.path.join(tmp, "arm-%d" % k[0])
        os.makedirs(sub)
        return _save_fixture(sub)

    for name, code in (("EPERM", errno.EPERM), ("EOPNOTSUPP", errno.EOPNOTSUPP), ("ENOTSUP", errno.ENOTSUP),
                       ("EXDEV", errno.EXDEV)):
        folder, draft, devino, digest = fixture()
        _eq(_save_in(folder, draft, devino, digest, link=_link_raising(code)), (0, "saved\n"), name)
        _eq(_bytes_of(os.path.join(folder, "notes.md")), _bytes_of(draft), "the bytes equal")
        _eq(_save_left(folder), ["notes.md"], "no .dc-notes- file left")
    # Another hand removes the temporary file right after the link: its removal finds it gone, and save goes on.
    real_link, real_unlink = os.link, os.unlink

    def link_then_gone(src, dst, *, src_dir_fd=None, dst_dir_fd=None, follow_symlinks=True):
        real_link(src, dst, src_dir_fd=src_dir_fd, dst_dir_fd=dst_dir_fd, follow_symlinks=follow_symlinks)
        real_unlink(src, dir_fd=src_dir_fd)
    folder, draft, devino, digest = fixture()
    _eq(_save_in(folder, draft, devino, digest, link=link_then_gone), (0, "saved\n"), "the temporary file gone")
    _eq((_bytes_of(os.path.join(folder, "notes.md")), _save_left(folder)), (_bytes_of(draft), ["notes.md"]),
        "the bytes equal, nothing else left")
    # Its removal failing otherwise: exit 3, notes.md as it stands, the temporary file left where it could not go.
    folder, draft, devino, digest = fixture()
    _eq(_save_in(folder, draft, devino, digest, fail={"unlink": ((1,), SAVE_EIO)}), (3, ""),
        "the temporary file's removal failing")
    left = _save_left(folder)
    _eq((_bytes_of(os.path.join(folder, "notes.md")), len(left), left[0].startswith(SAVE_TMP)),
        (_bytes_of(draft), 2, True), "notes.md as it stands, the temporary file beside it")
    folder, draft, devino, digest = fixture()
    notes = os.path.join(folder, "notes.md")

    def place():
        with open(notes, "wb") as fh:
            fh.write(b"01. Theirs.\n")
    _eq(_save_in(folder, draft, devino, digest, link=_link_raising(errno.EPERM, place)), (1, "exists\n"),
        "a notes.md placed before the create")
    _eq((_bytes_of(notes), _save_left(folder)), (b"01. Theirs.\n", ["notes.md"]), "its bytes unchanged, nothing left")
    for link, what in ((_link_raising(errno.EPERM), "after the fallback's create"), (None, "after a real link")):
        folder, draft, devino, digest = fixture()
        notes = os.path.join(folder, "notes.md")

        def replace(path, flags, folder=folder, notes=notes):
            if path == "notes.md" and not flags & (os.O_WRONLY | os.O_RDWR):
                theirs = os.path.join(folder, "theirs.tmp")
                with open(theirs, "wb") as fh:
                    fh.write(b"01. Theirs.\n")
                os.replace(theirs, notes)
        _eq(_save_in(folder, draft, devino, digest, link=link, opened=replace), (3, ""), "the read-back " + what)
        _eq((_bytes_of(notes), _save_left(folder)), (b"01. Theirs.\n", ["notes.md"]),
            "notes.md left as it stands, no .dc-notes- file left, " + what)
    # The read-back itself failing: notes.md replaced by a link after the create, which O_NOFOLLOW will not open --
    # though the link's target holds the approved bytes, so a read-back that followed it would pass.
    folder, draft, devino, digest = fixture()
    notes, target = os.path.join(folder, "notes.md"), os.path.join(folder, "..", "theirs.md")
    with open(target, "wb") as fh:
        fh.write(_bytes_of(draft))

    def relink(path, flags):
        if path == "notes.md" and not flags & (os.O_WRONLY | os.O_RDWR):
            os.symlink(target, notes + ".tmp")
            os.replace(notes + ".tmp", notes)
    _eq(_save_in(folder, draft, devino, digest, link=_link_raising(errno.EPERM), opened=relink), (3, ""),
        "the read-back failing on a link")
    _eq((os.readlink(notes), _bytes_of(target), _save_left(folder)), (target, _bytes_of(draft), ["notes.md"]),
        "the link left as it stands, its target untouched, no .dc-notes- file left")
    # The read-back finding no regular file: an empty draft, and a FIFO renamed over notes.md, which reads as no
    # bytes, as the draft is.
    sub = os.path.join(tmp, "empty")
    os.makedirs(sub)
    folder, draft, devino, digest = _save_fixture(sub, b"")
    notes = os.path.join(folder, "notes.md")

    def fifo(path, flags):
        if path == "notes.md" and not flags & (os.O_WRONLY | os.O_RDWR):
            os.mkfifo(notes + ".fifo")
            os.replace(notes + ".fifo", notes)
    _eq(_save_in(folder, draft, devino, digest, opened=fifo), (3, ""), "the read-back on a FIFO")
    _eq((stat.S_ISFIFO(os.lstat(notes).st_mode), _save_left(folder)), (True, ["notes.md"]),
        "the FIFO left as it stands, no .dc-notes- file left")
    # The fstat calls: the folder's, the draft's, then the temporary file's descriptor, the third.
    for link, fail, what in ((None, {"fsync": ((1,), SAVE_EIO)}, "the temporary file's sync failing"),
                             (None, {"fstat": ((3,), SAVE_EIO)}, "the fstat of the temporary file failing"),
                             (_link_raising(errno.EPERM), {"fsync": ((2,), SAVE_EIO)}, "the fallback's sync failing"),
                             (_link_raising(errno.EMLINK), None, "a link failing with EMLINK")):
        folder, draft, devino, digest = fixture()
        _eq(_save_in(folder, draft, devino, digest, link=link, fail=fail), (2, ""), what)
        _eq(_save_left(folder), [], "no file of its own left: " + what)
    # The fallback's sync failing once another writer has renamed a file over the notes.md it created: what it
    # removes is what it created, never theirs, which stands.
    folder, draft, devino, digest = fixture()
    notes = os.path.join(folder, "notes.md")

    def theirs(n):
        if n == 2:
            with open(notes + ".tmp", "wb") as fh:
                fh.write(b"01. Theirs.\n")
            os.replace(notes + ".tmp", notes)
    _eq(_save_in(folder, draft, devino, digest, link=_link_raising(errno.EPERM), fail={"fsync": ((2,), SAVE_EIO)},
                 before={"fsync": theirs}), (2, ""), "the fallback's sync failing after another writer's rename")
    _eq((_bytes_of(notes), _save_left(folder)), (b"01. Theirs.\n", ["notes.md"]),
        "their notes.md stands, no .dc-notes- file left")


# ---- docs-capture.md's notes form: the content test, the held return, and the draft's shape and change ----

# A line of each program that stands once in docs-capture.md, by which _dc_program finds the program holding it.
DC_CONTENT = 'got = got if got == ("jpeg"'
DC_HELD = 'KINDS = ("missing-note"'
DC_SHAPE = 'print(json.dumps({"hash": hashlib.sha256(raw).hexdigest(), "empty": empty}))'
DC_CHANGE = 'cr = b"\\r" if x.endswith'
DC_RETURN = 'def vals(s): return ([s["target"]]'
# R24a's opening number, one grammar: the held-return program and the capture return test each hold it, as this text.
R24A_OPENING = 'r" {0,3}[0-9]{1,9}[.)](?=[ \\t]|$)"'
# A screenshot's opening bytes, by the format the content test reads them as.
SNIFF = {"png": b"\x89PNG\r\n\x1a\n", "jpeg": b"\xff\xd8\xff\xe0", "gif87a": b"GIF87a", "gif89a": b"GIF89a",
         "webp": b"RIFF\x24\x00\x00\x00WEBPVP8 ", "svg": b"<svg xmlns='http://www.w3.org/2000/svg'></svg>",
         "text": b"This is not an image."}


def _dc_program(anchor):
    """docs-capture.md's program holding `anchor`, a line of it that stands once in the file: the text between the
    python3 -I -c ' before it and the quote closing it, read from the command's own bytes, as
    case_capture_image_path_pinned reads its pre-placement test, so every notes-form case runs the program the
    command gives its run, never a copy."""
    with open(DC_PATH, encoding="utf-8") as fh:
        dc = fh.read()
    _eq(dc.count(anchor), 1, "docs-capture.md holds %r once" % anchor[:40])
    at, lead = dc.index(anchor), "python3 -I -c '"
    start = dc.rfind(lead, 0, at)
    _true(start != -1 and "'" not in dc[start + len(lead):at], "%r stands inside a python3 -I -c program" % anchor[:40])
    return dc[start + len(lead):dc.index("'", at)]


def _dc_run(anchor, *args):
    """The program `anchor` finds, run as the command runs it, each value one argument: (exit, the JSON it printed,
    or None where it printed nothing)."""
    ran = subprocess.run([sys.executable, "-I", "-c", _dc_program(anchor), *args], capture_output=True,
                         stdin=subprocess.DEVNULL, timeout=120)
    out = ran.stdout.decode("utf-8", "replace")
    return ran.returncode, (json.loads(out) if out.strip() else None)


def _dc_walk(tmp, names, handed=None):
    """A new walk directory under `tmp` holding handed.json: the capture's images `names`, each a copy's name such as
    03.png, in number order; the reader's images `handed`, every one but an SVG's where it is None; and not_read, the
    number of each other."""
    walk = tempfile.mkdtemp(dir=tmp)
    hd = [n for n in names if not n.endswith(".svg")] if handed is None else handed
    with open(os.path.join(walk, "handed.json"), "w", encoding="utf-8") as fh:
        json.dump({"capture": [{"number": int(n.split(".")[0]), "name": n} for n in names], "handed": hd,
                   "not_read": [int(n.split(".")[0]) for n in names if n not in hd]}, fh)
    return walk


def _dc_return(notes=(), mismatches=(), unread=(), remarks="", status="DONE"):
    """One capture-reader return as the command transcribes it into reader-<s>.json: `notes` (image, text) pairs,
    `mismatches` (kind, image, line, why) and `unread` (image, why)."""
    return {"status": status, "notes": [{"image": i, "text": t} for i, t in notes],
            "mismatches": [{"kind": k, "image": i, "line": n, "why": w} for k, i, n, w in mismatches],
            "unread": [{"image": i, "why": w} for i, w in unread], "remarks": remarks}


def _dc_held(walk, mode, returns, notes=b""):
    """The held-return program over `returns`, each written as reader-<s>.json in `walk`, in `mode`; in a check the
    notes copy's bytes `notes` written as account.md and handed with their SHA-256: (exit, its JSON, draft.md's
    bytes, or None where it wrote none)."""
    files = []
    for s, r in enumerate(returns, 1):
        files.append(os.path.join(walk, "reader-%d.json" % s))
        with open(files[-1], "w", encoding="utf-8") as fh:
            json.dump(r, fh)
    nf = ns = ""
    if mode == "check":
        nf, ns = os.path.join(walk, "account.md"), hashlib.sha256(notes).hexdigest()
        with open(nf, "wb") as fh:
            fh.write(notes)
    code, obj = _dc_run(DC_HELD, mode, os.path.join(walk, "handed.json"), nf, ns, *files)
    draft = os.path.join(walk, "draft.md")
    return code, obj, (_bytes_of(draft) if os.path.exists(draft) else None)


def _dc_unheld(code, obj, draft, word, what):
    _eq((code, obj, draft), (1, {"held": False, "test": word}, None), what)


def case_capture_reader_draft_held(tmp):
    """docs-capture.md's held-return program, run from the command's own bytes in a draft. Three notes, one for each
    of three images: held, draft.md holding 01., 02. and 03., each with its note, the hash of those bytes printed
    and no line empty. A third image that is an SVG, its number in not_read: its line 03. alone, and empty names it.
    Each refusal writes no draft.md: a note naming an image that is not one of the reader's -- the SVG's, or one the
    capture does not hold -- is image; two notes for one image, an image both in notes and in unread, an image in
    neither, and notes out of their images' order, are each once."""
    names = ["01.png", "02.png", "03.png"]
    three = _dc_return(notes=[("01.png", "The Orders list."), ("02.png", "The order form, empty."),
                              ("03.png", "The saved order.")])
    code, obj, draft = _dc_held(_dc_walk(tmp, names), "draft", [three])
    want = b"01. The Orders list.\n02. The order form, empty.\n03. The saved order.\n"
    _eq((code, obj, draft), (0, {"held": True, "hash": hashlib.sha256(want).hexdigest(), "empty": []}, want),
        "three notes")
    svg = ["01.png", "02.png", "03.svg"]
    two = _dc_return(notes=[("01.png", "The Orders list."), ("02.png", "The order form, empty.")])
    code, obj, draft = _dc_held(_dc_walk(tmp, svg), "draft", [two])
    want = b"01. The Orders list.\n02. The order form, empty.\n03.\n"
    _eq((code, obj, draft), (0, {"held": True, "hash": hashlib.sha256(want).hexdigest(), "empty": ["03"]}, want),
        "an SVG in not_read: its line empty")
    for image in ("03.svg", "04.png"):
        bad = _dc_return(notes=[("01.png", "One."), ("02.png", "Two."), (image, "Three.")])
        _dc_unheld(*_dc_held(_dc_walk(tmp, svg), "draft", [bad]), "image", "a note naming %s" % image)
    once = (_dc_return(notes=[("01.png", "One."), ("01.png", "Again."), ("02.png", "Two."), ("03.png", "Three.")]),
            _dc_return(notes=[("01.png", "One."), ("02.png", "Two."), ("03.png", "Three.")],
                       unread=[("02.png", "The tool showed no picture.")]),
            _dc_return(notes=[("01.png", "One."), ("03.png", "Three.")]),
            _dc_return(notes=[("01.png", "One."), ("03.png", "Three."), ("02.png", "Two.")]))
    for r, what in zip(once, ("two notes for one image", "an image in notes and in unread", "an image in neither",
                              "notes out of their images' order")):
        _dc_unheld(*_dc_held(_dc_walk(tmp, names), "draft", [r]), "once", what)


def case_capture_reader_check_held(tmp):
    """docs-capture.md's held-return program, run from the command's own bytes in a check of a notes copy of four lines
    against five images. A return holding one mismatch of each of the four kinds -- missing-note on an image no line
    speaks of, its line null; extra-note on a line, its image null; order and content, each on an image and a line
    -- is held: four kept, in order, nothing unchecked, no split, no line unnumbered. A kind outside the four is
    kind; a line past the copy's last is line; two mismatches on one image are once. A line reading 03.text has no
    opening number, R24a's number wanting a space, a tab or the line's end after it, so it is unnumbered."""
    names = ["01.png", "02.png", "03.png", "04.png", "05.png"]
    notes = b"01. The Orders list.\n02. The order form.\n09. An extra note.\n04. Saved.\n"
    four = [("missing-note", "05.png", None, "No note speaks of it."), ("extra-note", None, 3, "No image shows it."),
            ("order", "04.png", 4, "It stands after image 3's place."),
            ("content", "02.png", 2, "The screen shows the form with an item.")]
    _eq(_dc_held(_dc_walk(tmp, names), "check", [_dc_return(mismatches=four)], notes),
        (0, {"held": True, "mismatches": 4, "kept": [[1, 1], [1, 2], [1, 3], [1, 4]], "not_checked": [],
             "split": False, "unnumbered": [], "unnumbered_more": 0}, None), "each of the four kinds held")
    for word, bad, what in (
            ("kind", [("other", "02.png", 2, "Something.")], "a kind outside the four"),
            ("line", [("content", "02.png", 9, "Something.")], "a line past the notes copy"),
            ("once", [("content", "02.png", 2, "Something."), ("order", "02.png", 1, "Something.")],
             "two mismatches on one image")):
        _dc_unheld(*_dc_held(_dc_walk(tmp, names), "check", [_dc_return(mismatches=bad)], notes), word, what)
    # R24a's opening number needs a space, a tab or the line's end after it: 03.text opens with none.
    _eq(_dc_held(_dc_walk(tmp, names), "check", [_dc_return()], notes + b"03.text\n"),
        (0, {"held": True, "mismatches": 0, "kept": [], "not_checked": [], "split": False, "unnumbered": [5],
             "unnumbered_more": 0}, None), "03.text, a line with no opening number")


def case_capture_reader_text_class(tmp):
    """docs-capture.md's held-return program, run from the command's own bytes in a draft: a note's text outside the
    note class -- 501 characters, a U+202E, a C0 control, a line break, or a lone surrogate -- is class, each, and no
    draft.md is written; 500 characters are held."""
    names = ["01.png"]
    code, obj, draft = _dc_held(_dc_walk(tmp, names), "draft", [_dc_return(notes=[("01.png", "x" * 500)])])
    _eq((code, draft), (0, b"01. " + b"x" * 500 + b"\n"), "500 characters held")
    for text, what in (("x" * 501, "501 characters"), ("a" + chr(0x202e) + "b", "a U+202E"),
                       ("a" + chr(1) + "b", "a C0 control"), ("a\nb", "a line break"),
                       ("a" + chr(0xd800) + "b", "a lone surrogate")):
        _dc_unheld(*_dc_held(_dc_walk(tmp, names), "draft", [_dc_return(notes=[("01.png", text)])]), "class", what)


def case_notes_draft_shape(tmp):
    """docs-capture.md's shape program, run from the command's own bytes on a draft of three images, the third an
    SVG: a file in shape prints the SHA-256 of its bytes and its empty line. A line missing is count, a line out of
    order order, a 501-character text length, and a U+202E class, each at its line, exit 1. The file with CRLF
    throughout, and with a leading byte-order mark, are each held, each hash the bytes' as they stand."""
    walk = _dc_walk(tmp, ["01.png", "02.png", "03.svg"])
    draft = os.path.join(walk, "draft.md")

    def shape(data):
        with open(draft, "wb") as fh:
            fh.write(data)
        return _dc_run(DC_SHAPE, draft, os.path.join(walk, "handed.json"))
    for data, what in ((b"01. One.\n02. Two.\n03.\n", "in shape"), (b"01. One.\r\n02. Two.\r\n03.\r\n", "CRLF"),
                       (b"\xef\xbb\xbf01. One.\n02. Two.\n03.\n", "a byte-order mark")):
        _eq(shape(data), (0, {"hash": hashlib.sha256(data).hexdigest(), "empty": ["03"]}), what)
    for data, line, reason in ((b"01. One.\n02. Two.\n", 3, "count"), (b"01. One.\n03.\n02. Two.\n", 2, "order"),
                               (b"01. " + b"x" * 501 + b"\n02. Two.\n03.\n", 1, "length"),
                               ("01. One.\n02. a" + chr(0x202e) + "b\n03.\n", 2, "class")):
        _eq(shape(data if isinstance(data, bytes) else data.encode("utf-8")),
            (1, {"line": line, "reason": reason}), reason)


def case_notes_change_line(tmp):
    """docs-capture.md's change program, run from the command's own bytes on a draft with a byte-order mark and CRLF
    endings: 02's line replaced, its own number and line ending kept and every other byte equal, the new bytes' hash
    and the line still empty printed. A number no image of the capture has, 09, is refused number, and a text out of
    the note class is refused class, each leaving the draft's bytes as they were."""
    walk = _dc_walk(tmp, ["01.png", "02.png", "03.svg"])
    draft = os.path.join(walk, "draft.md")
    old = b"\xef\xbb\xbf01. One.\r\n02. Two.\r\n03.\r\n"
    with open(draft, "wb") as fh:
        fh.write(old)
    k = [0]

    def change(number, text):
        k[0] += 1
        cf = os.path.join(walk, "change-%d.json" % k[0])
        with open(cf, "w", encoding="utf-8") as fh:
            json.dump({"number": number, "text": text}, fh)
        return _dc_run(DC_CHANGE, draft, cf)
    _eq(change("09", "Nine."), (1, {"refused": "number"}), "09, not an image")
    _eq(change("02", "a" + chr(0x202e) + "b"), (1, {"refused": "class"}), "a text out of class")
    _eq(_bytes_of(draft), old, "each refusal leaves the draft as it was")
    new = b"\xef\xbb\xbf01. One.\r\n02. Add an item.\r\n03.\r\n"
    _eq(change("02", "Add an item."), (0, {"hash": hashlib.sha256(new).hexdigest(), "empty": ["03"]}), "line 02")
    _eq(_bytes_of(draft), new, "line 02 replaced, every other byte equal")


def case_image_content_sniffed(tmp):
    """docs-capture.md's content test, run from the command's own bytes under in-repo on eight copies: a PNG, a JPEG,
    a GIF87a, a GIF89a and a WebP header each read as its format and handed over; a text file named .png, an SVG,
    and a JPEG named .png each read as none, not handed over, in not_read -- the SVG's why svg, the others' content.
    handed.json holds the three sets it prints."""
    walk, idir = tempfile.mkdtemp(dir=tmp), tempfile.mkdtemp(dir=tmp)
    shots = [("01.png", "01-a.png", "png"), ("02.jpg", "02-b.jpg", "jpeg"), ("03.gif", "03-c.gif", "gif87a"),
             ("04.gif", "04-d.gif", "gif89a"), ("05.webp", "05-e.webp", "webp"), ("06.png", "06-x.png", "text"),
             ("07.svg", "07-g.svg", "svg"), ("08.png", "08-h.png", "jpeg")]
    for name, _, kind in shots:
        with open(os.path.join(idir, name), "wb") as fh:
            fh.write(SNIFF[kind] + b"\x00" * 32)
    with open(os.path.join(walk, "folder.json"), "w", encoding="utf-8") as fh:
        json.dump({"account": None, "form": "notes", "dev": 1, "ino": 2,
                   "images": [{"number": int(n.split(".")[0]), "name": n, "file": f, "hint": None}
                              for n, f, _ in shots]}, fh)
    code, obj = _dc_run(DC_CONTENT, os.path.join(walk, "folder.json"), idir, "in-repo",
                        os.path.join(walk, "handed.json"))
    _eq(code, 0, "the content test ran")
    _eq(obj["formats"], [["01-a.png", "png"], ["02-b.jpg", "jpeg"], ["03-c.gif", "gif"], ["04-d.gif", "gif"],
                         ["05-e.webp", "webp"], ["06-x.png", "none"], ["07-g.svg", "none"], ["08-h.png", "none"]],
        "each format, and none for a text file named .png, an SVG and a JPEG named .png")
    _eq(obj["why"], [["06-x.png", "content"], ["07-g.svg", "svg"], ["08-h.png", "content"]], "why each is not read")
    with open(os.path.join(walk, "handed.json"), encoding="utf-8") as fh:
        hj = json.load(fh)
    _eq((hj["handed"], hj["not_read"], len(hj["capture"])),
        (["01.png", "02.jpg", "03.gif", "04.gif", "05.webp"], [6, 7, 8], 8), "the three sets")
    _eq({k: obj[k] for k in ("capture", "handed", "not_read")}, hj, "printed as handed.json holds them")


def case_capture_reader_slices_merged(tmp):
    """docs-capture.md's held-return program, run from the command's own bytes over two slices of 52 images, 50 and
    2. A draft: one note per image across the slices joins into draft.md, one line per image in number order. A
    check: an extra-note both slices report on line 4 is kept, once; one only the first reports on line 5, which the
    second slice's images bear out, is dropped; split is true. The same image in both slices' notes is once."""
    names = ["%02d.png" % i for i in range(1, 53)]
    first = _dc_return(notes=[(n, "Screen %s." % n[:2]) for n in names[:50]])
    second = _dc_return(notes=[(n, "Screen %s." % n[:2]) for n in names[50:]])
    code, obj, draft = _dc_held(_dc_walk(tmp, names), "draft", [first, second])
    want = "".join("%s. Screen %s.\n" % (n[:2], n[:2]) for n in names).encode("utf-8")
    _eq((code, obj, draft), (0, {"held": True, "hash": hashlib.sha256(want).hexdigest(), "empty": []}, want),
        "a draft in two slices")
    notes = b"".join(b"%02d. Screen %02d.\n" % (i, i) for i in range(1, 4)) + b"A note.\nAnother note.\n"
    a = _dc_return(mismatches=[("extra-note", None, 4, "No image of mine shows it."),
                               ("extra-note", None, 5, "No image of mine shows it.")])
    b = _dc_return(mismatches=[("extra-note", None, 4, "No image of mine shows it.")])
    _eq(_dc_held(_dc_walk(tmp, names), "check", [a, b], notes),
        (0, {"held": True, "mismatches": 1, "kept": [[1, 1]], "not_checked": [], "split": True,
             "unnumbered": [4, 5], "unnumbered_more": 0}, None), "line 4 kept once, line 5 dropped")
    twice = _dc_return(notes=[(n, "Screen.") for n in names[50:]] + [("01.png", "Screen.")])
    _dc_unheld(*_dc_held(_dc_walk(tmp, names), "draft", [first, twice]), "once", "one image in both slices' notes")


def case_capture_reader_none_handed(tmp):
    """docs-capture.md's held-return program, run from the command's own bytes in a draft with no reader file, the
    capture's images three SVGs, none of them the reader's: held, draft.md holding 01., 02. and 03., every line
    empty."""
    code, obj, draft = _dc_held(_dc_walk(tmp, ["01.svg", "02.svg", "03.svg"]), "draft", [])
    want = b"01.\n02.\n03.\n"
    _eq((code, obj, draft), (0, {"held": True, "hash": hashlib.sha256(want).hexdigest(),
                                 "empty": ["01", "02", "03"]}, want), "no reader file, three SVGs")


def _dc_return_test(walk, form, account, ref, held):
    """docs-capture.md's capture return test, run from the command's own bytes in `walk`, as its Phase 7 runs it:
    `account` the account's copy's bytes, `ref` the folder.json or handed.json object, `held` the held return. (exit,
    its JSON, captures.json as written or None, whether spec.json was written)."""
    files = {"account.md": account, "ref.json": json.dumps(ref), "held.json": json.dumps(held),
             "roles.json": '["customer"]', "role.json": '{"role": "customer"}',
             "environment.json": '{"environment": "staging"}'}
    for name, data in files.items():
        with open(os.path.join(walk, name), "wb") as fh:
            fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))
    for name in ("spec.json", "captures.json"):
        if os.path.exists(os.path.join(walk, name)):
            os.unlink(os.path.join(walk, name))
    p = [os.path.join(walk, n) for n in ("held.json", "account.md", "ref.json")]
    code, obj = _dc_run(DC_RETURN, *p, form, os.path.join(walk, "spec.json"), os.path.join(walk, "captures.json"),
                        "U-1", *[os.path.join(walk, n) for n in ("role.json", "roles.json", "environment.json")],
                        hashlib.sha256(account).hexdigest())
    caps, written = os.path.join(walk, "captures.json"), None
    if os.path.exists(caps):
        with open(caps, encoding="utf-8") as fh:
            written = json.load(fh)
    return code, obj, written, os.path.exists(os.path.join(walk, "spec.json"))


def case_capture_return_notes_held(tmp):
    """docs-capture.md's capture return test, run from the command's own bytes. In the notes form, an account of four
    lines -- three numbered, and one stating a precondition alone, uncoverable -- against four images: the
    composer's captures, given out of order, are held and slotted by step, then image number, step-1, step-2 and
    step-2-2, the names the copies'; the fourth image, which no capture names, is unaligned. Each refusal writes
    neither file: an after_step no step has, and one image in two captures, are captures; an image the capture does
    not hold is image; a shows on no line of the copy is shows, and so is a shows taken from the uncoverable line,
    since R24a holds a shows to a line a step covers; an extra key in a capture, and a shows of one space, are
    captures; a line to cover given no entry is lines. A line of a no-break space alone is a line to cover, R24a's
    whitespace being space and tab, and its quote is held. A list-form account is held, its capture this program's
    own, and a list-form quote of a no-break space alone is coverage, its blankness every whitespace's. The program
    holds R24a's opening number as the held-return program does, as one text."""
    for anchor in (DC_RETURN, DC_HELD):
        _eq(_dc_program(anchor).count(R24A_OPENING), 1, "R24a's opening number in the program holding %r" % anchor)
    walk = tempfile.mkdtemp(dir=tmp)
    account = (b"01. The Orders list; click New order\n02. The empty order form; click Save\n"
               b"Signed in as a customer.\n03. The saved order, with its number\n")
    handed = {"capture": [{"number": n, "name": "%02d.png" % n} for n in (1, 2, 3, 4)],
              "handed": ["01.png", "02.png", "03.png", "04.png"], "not_read": []}
    steps = [{"action": "click", "target": {"label": "New order"}, "expect": {"kind": "heading",
                                                                              "label": "The empty order form"}},
             {"action": "click", "target": {"label": "Save"}, "expect": {"kind": "text", "label": "The saved order"}}]
    coverage = [{"quote": "click New order", "line": 1, "steps": [1]}, {"quote": "click Save", "line": 2, "steps": [2]},
                {"quote": "Signed in as a customer.", "line": 3, "uncoverable": "It states a precondition."},
                {"quote": "The saved order", "line": 4, "steps": [2]}]
    captures = [{"image": "03.png", "after_step": 2, "shows": "The saved order, with its number"},
                {"image": "02.png", "after_step": 2, "shows": "The empty order form; click Save"},
                {"image": "01.png", "after_step": 1, "shows": "The Orders list; click New order"}]
    held = {"status": "DONE", "preconditions": ["Signed in as a customer."], "steps": steps, "coverage": coverage,
            "captures": captures}
    code, obj, written, spec = _dc_return_test(walk, "notes", account, handed, held)
    _eq((code, obj), (0, {"held": True, "steps": 2, "uncoverable": [3], "outside": [],
                          "taken": ["step-1", "step-2", "step-2-2"], "not_taken": [["04.png", "unaligned"]]}),
        "the notes form held")
    _eq(([(c["slot"], c["after_step"], c["name"]) for c in written["taken"]], spec),
        ([("step-1", 1, "01.png"), ("step-2", 2, "02.png"), ("step-2-2", 2, "03.png")], True),
        "slotted by step, then image number, from an out-of-order list")
    for change, word, what in (
            ({"captures": [dict(captures[0], after_step=3)] + captures[1:]}, "captures", "an after_step no step has"),
            ({"captures": captures + [dict(captures[1], after_step=1)]}, "captures", "one image in two captures"),
            ({"captures": [dict(captures[0], slot="step-9")] + captures[1:]}, "captures", "an extra key in a capture"),
            ({"captures": [dict(captures[0], shows=" ")] + captures[1:]}, "captures", "a shows of one space"),
            ({"captures": [dict(captures[0], image="05.png")] + captures[1:]}, "image", "an image not the capture's"),
            ({"captures": [dict(captures[0], shows="The saved order, with its total")] + captures[1:]}, "shows",
             "a shows on no line"),
            ({"captures": [dict(captures[0], shows="Signed in as a customer.")] + captures[1:]}, "shows",
             "a shows from the uncoverable line"),
            ({"coverage": coverage[:2] + coverage[3:]}, "lines", "a line to cover with no entry")):
        _eq(_dc_return_test(walk, "notes", account, handed, dict(held, **change)),
            (1, {"held": False, "test": word}, None, False), what)
    # R24a's whitespace is space and tab alone: a line of a no-break space is a line to cover, and its quote is held.
    blank = {"quote": chr(0xa0), "line": 5, "uncoverable": "It holds no words."}
    code, obj, _, _ = _dc_return_test(walk, "notes", account + chr(0xa0).encode("utf-8") + b"\n", handed,
                                      dict(held, coverage=coverage + [blank]))
    _eq((code, obj and obj.get("uncoverable")), (0, [3, 5]), "a line of a no-break space alone, its quote held")
    account = b"1. Open Orders.\n   ![The list](01.png)\n2. Click Save.\n"
    folder = {"account": "capture.md", "images": ["01.png"], "preamble": [], "outside": [],
              "items": [{"number": 1, "first": 1, "last": 2, "lines": [1]}, {"number": 2, "first": 3, "last": 3,
                                                                              "lines": [3]}],
              "refs": [{"item": 1, "pos": 1, "line": 2, "alt": "The list", "name": "01.png"}]}
    held = {"status": "DONE", "preconditions": [], "left_out": {"names": [], "urls": []},
            "steps": [{"action": "click", "target": {"label": "Orders"}, "expect": {"kind": "visible",
                                                                                    "label": "Orders"}},
                      {"action": "click", "target": {"label": "Save"}, "expect": {"kind": "visible", "label": "Save"}}],
            "coverage": [{"quote": "Open Orders.", "line": 1, "steps": [1]}, {"quote": "Click Save.", "line": 3,
                                                                              "steps": [2]}]}
    code, obj, written, spec = _dc_return_test(walk, "list", account, folder, held)
    _eq((code, obj["taken"], written["taken"], spec),
        (0, ["step-1"], [{"slot": "step-1", "after_step": 1, "shows": "The list", "item": 1, "pos": 1,
                          "name": "01.png"}], True), "a list-form account held")
    # In the list form a quote's blankness is every whitespace's: a quote of a no-break space alone is coverage.
    nbsp = dict(held, coverage=[dict(held["coverage"][0], quote=chr(0xa0))] + held["coverage"][1:])
    _eq(_dc_return_test(walk, "list", account, folder, nbsp), (1, {"held": False, "test": "coverage"}, None, False),
        "a list-form quote of a no-break space alone")


# ---- align ----

# Where a ref's record stands in its tree, as the self-test names it apart from the script's own constants.
REC_TREE_PATH = ".dev-workflows/records/"
ALIGN_KEYS = ["pairs", "expect_differs", "digest_pairs", "left_unpaired", "right_unpaired", "last_pair", "left",
              "right"]
# EC section 4's record example's step 3, blocked: the digest of navigate /admin/orders, DIGEST_VECTORS' fifth.
EC_DIGEST3 = "sha256:" + DIGEST_VECTORS[4][3]


def _astep(action, target, expect=None):
    """A full step walk-new takes, its expect {kind: visible} where none is given."""
    return {"action": action, "target": target, "expect": expect if expect is not None else {"kind": "visible"}}


def _align(tmp, top, right, left=None, wid=None, left_record=None, name="al"):
    """align's (exit, stdout, stderr). `right` and `left` are each a list of steps, written as {"steps": ...}, or an
    object, written as it stands."""
    def put(obj, side):
        return _json_file(tmp, obj if isinstance(obj, dict) else {"steps": obj}, "%s-%s.json" % (name, side))
    argv = ["align", "--repo", top, "--right", put(right, "right")]
    if left is not None:
        argv += ["--left", put(left, "left")]
    if wid is not None:
        argv += ["--id", wid]
    if left_record is not None:
        argv += ["--left-record", left_record]
    return _call(argv)


def _aligned(tmp, top, right, **kw):
    code, out, err = _align(tmp, top, right, **kw)
    _eq((code, err), (0, ""), "align's exit and stderr")
    return _obj(out)


def _alignment_of(pairs, left, right, differs=(), digests=()):
    """R6's object for `pairs` between a left list of `left` steps and a right one of `right`."""
    lp, rp = {p[0] for p in pairs}, {p[1] for p in pairs}
    return {"pairs": [list(p) for p in pairs], "expect_differs": [list(p) for p in differs],
            "digest_pairs": [list(p) for p in digests],
            "left_unpaired": [k for k in range(1, left + 1) if k not in lp],
            "right_unpaired": [k for k in range(1, right + 1) if k not in rp],
            "last_pair": list(pairs[-1]) if pairs else None, "left": left, "right": right}


def _bare_top(tmp, name="top"):
    top = os.path.join(tmp, name)
    os.makedirs(top)
    return top


def case_align_wizard(tmp):
    """A left list that stops part way through the skeleton: its Next pairs with the skeleton's first Next, the
    earliest right-hand step that can stand there, so the steps after it stay unpaired and are asked. The object holds
    R6's keys in R6's order; no git runs, the two lists are read, nothing else, and nothing is written."""
    top = _bare_top(tmp)
    nav, nxt = _astep("navigate", "/orders/new"), _astep("click", {"label": "Next"})
    right = [nav, nxt, _astep("type", {"label": "Quantity"}), nxt, _astep("click", {"label": "Save"})]
    code, out, err = _align(tmp, top, right, left=[nav, nxt])
    _eq((code, err), (0, ""), "exit and stderr")
    obj = _obj(out)
    _eq(list(obj), ALIGN_KEYS, "the keys, in order")
    _eq(obj, {"pairs": [[1, 1], [2, 2]], "expect_differs": [], "digest_pairs": [], "left_unpaired": [],
              "right_unpaired": [3, 4, 5], "last_pair": [2, 2], "left": 2, "right": 5})
    _eq(dict(_IO), {"git": 0, "reads": 2, "writes": 0}, "the two lists read, nothing else")
    _eq(os.listdir(top), [], "nothing made")


def case_align_tie_break_left_latest(tmp):
    """Where one right-hand step can pair with either of two left-hand ones, the pair takes the latest left-hand one:
    at the last place, and at a place before it."""
    top = _bare_top(tmp)
    a, b = _astep("click", {"label": "A"}), _astep("click", {"label": "B"})
    obj = _aligned(tmp, top, [a], left=[a, a])
    _eq(obj, _alignment_of([(2, 1)], 2, 1), "the last place")
    _eq((obj["pairs"], obj["left_unpaired"], obj["right_unpaired"]), ([[2, 1]], [1], []), "the brief's values")
    _eq(_aligned(tmp, top, [a, b], left=[a, a, b], name="before"), _alignment_of([(2, 1), (3, 2)], 3, 2),
        "a place before the last")


def case_align_fixed_choice(tmp):
    """Two longest pairings, {x, z} and {y, z}: the one answer is y's, its first place taking the earliest right-hand
    step, so every place is decided and the self-test holds one answer."""
    top = _bare_top(tmp)
    x, y, z = (_astep("click", {"label": t}) for t in "xyz")
    obj = _aligned(tmp, top, [y, x, z], left=[x, y, z])
    _eq(obj, _alignment_of([(2, 1), (3, 3)], 3, 3))
    _eq((obj["pairs"], obj["left_unpaired"], obj["right_unpaired"], obj["last_pair"]),
        ([[2, 1], [3, 3]], [1], [2], [3, 3]), "the brief's values")


def case_align_normalisation_and_expect(tmp):
    """Two steps pair where their normalised action and target are equal -- NFKC, case-folded, NFKC again, each run of
    whitespace one space, a mapping target's value set aside. Two paired steps' expects differ where any key's
    normalised value does, kind and value among them, or a key stands on one side alone; an expect equal once
    normalised does not differ."""
    top = _bare_top(tmp)
    left = _astep("click", {"label": "add  item"}, {"kind": "visible", "label": "Item"})
    right = _astep("click", {"label": " Add\u00a0Item", "value": "3"}, {"kind": "visible", "label": "Items"})
    _eq(_aligned(tmp, top, [right], left=[left]), _alignment_of([(1, 1)], 1, 1, differs=[(1, 1)]), "the brief's pair")
    click = {"label": "Add"}
    for k, (name, lstep, rstep, pairs, differs) in enumerate((
            ("expect equal once normalised", _astep("click", click, {"kind": "visible", "label": "ITEM  "}),
             _astep("click", click, {"kind": "Visible", "label": " item"}), [(1, 1)], []),
            ("kind alone", _astep("click", click, {"kind": "visible"}), _astep("click", click, {"kind": "hidden"}),
             [(1, 1)], [(1, 1)]),
            ("an expect's value", _astep("click", click, {"kind": "visible", "value": "1"}),
             _astep("click", click, {"kind": "visible", "value": "2"}), [(1, 1)], [(1, 1)]),
            ("a key on one side", _astep("click", click), _astep("click", click, {"kind": "visible", "label": "x"}),
             [(1, 1)], [(1, 1)]),
            ("a target key besides value", _astep("click", {"label": "Add", "role": "button"}),
             _astep("click", click), [], []),
            ("the action", _astep("click", click), _astep("type", click), [], []),
            ("a string and a mapping", _astep("navigate", "x"), _astep("navigate", {"label": "x"}), [], []),
            ("NFKC", _astep("click", {"label": "\ufb01le"}), _astep("click", {"label": "FILE"}), [(1, 1)], []),
            ("a string target", _astep("navigate", " /Orders/New"), _astep("navigate", "/orders/new"), [(1, 1)],
             []))):
        _eq(_aligned(tmp, top, [rstep], left=[lstep], name="n%d" % k), _alignment_of(pairs, 1, 1, differs), name)


def case_align_digest_pairs(tmp):
    """--left-record on EC section 4's record example, LF and CRLF alike: its blocked step 3, in the digest form, pairs
    with a skeleton step whose action is its action and whose digest is its target, and its expect is never compared;
    its differs step 2 pairs as any step does, its expect compared. A skeleton step 3 that digests otherwise, takes
    another action, or holds the digest's own text as its target pairs with nothing; nor does the skeleton's own step 3
    where the record's blocked step states action click over that navigate step's digest, a record in its form. The
    record keeps its bytes."""
    right = [_astep("navigate", "/orders/new", {"kind": "heading", "text": "New order"}),
             _astep("click", {"label": "Add item"}, {"kind": "visible", "label": "Line item details"}),
             _astep("navigate", "/Admin/Orders")]
    for name, data in (("lf", _ec_record()), ("crlf", _ec_record().replace("\n", "\r\n"))):
        top = os.path.join(tmp, name)
        _rput(top, data)
        before = _rstat(top)
        obj = _aligned(tmp, top, right, left_record="U-001", name=name)
        _eq(obj, _alignment_of([(1, 1), (2, 2), (3, 3)], 3, 3, differs=[(2, 2)], digests=[(3, 3)]), name)
        _true([3, 3] not in obj["expect_differs"], name + ": the digest pair is never compared")
        _eq((_rget(top), _rstat(top), _IO["git"], _IO["writes"]), (data.encode("utf-8"), before, 0, 0),
            name + ": the record untouched, no git run")
        _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR))), [RECORD_DIR], name + ": nothing made")
    top = os.path.join(tmp, "lf")
    click3 = _ec_record().replace("    action: navigate\n    target: \"" + EC_DIGEST3,
                                  "    action: click\n    target: \"" + EC_DIGEST3)
    _true(click3 != _ec_record(), "step 3's action rewritten")
    clicked = os.path.join(tmp, "click3")
    _rput(clicked, click3)
    _eq(_rcheck(clicked)["form"], WRITTEN, "a blocked step's stated action is not held to its digest: in form")
    _eq(_aligned(tmp, clicked, right, left_record="U-001", name="click3"),
        _alignment_of([(1, 1), (2, 2)], 3, 3, differs=[(2, 2)]), "its digest, but another stated action: no pair")
    for k, (name, step3) in enumerate((("another path", _astep("navigate", "/admin/other")),
                                       ("another action", _astep("click", "/admin/orders")),
                                       ("the digest's text", _astep("navigate", EC_DIGEST3)))):
        _eq(_aligned(tmp, top, right[:2] + [step3], left_record="U-001", name="d%d" % k),
            _alignment_of([(1, 1), (2, 2)], 3, 3, differs=[(2, 2)]), name)


def case_align_left_record(tmp):
    """--left-record reads the record as walk-check --record does and holds it to its form: out of its form, exit 3,
    record-form with walk-check --record's line and reason; out of its shape, record-form with walk-check's; nothing at
    its path -- records absent, or no entry of that name -- record-absent, line and reason null. Anything else standing
    there is exit 2, the reader's line. The --right file is held to its class first. A record in its form whose unit
    is not --left-record's id is record-form, line null and reason unit, after the form; its own id is compared with
    no name. Nothing is written, and the record keeps its bytes."""
    rec = _ec_record()
    right = [_astep("navigate", "/orders/new", {"kind": "heading", "text": "New order"})]
    target1 = "    target: \"/orders/new\"\n"
    comment = rec.replace(target1, "    # by hand\n" + target1)
    shape = rec + "captures: []\n"
    for name, data, line, reason in (("comment", comment, _line_of(comment, "    # by hand"), "line"),
                                     ("shape", shape, _line_of(shape, "captures: []"), "top-key"),
                                     ("shape-crlf", shape.replace("\n", "\r\n"), _line_of(shape, "captures: []"),
                                      "top-key")):
        top = os.path.join(tmp, name)
        _rput(top, data)
        before = _rstat(top)
        code, out, err = _align(tmp, top, right, left_record="U-001", name=name)
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", {"refused": "record-form", "line": line, "reason": reason},
                                                     0), name)
        _eq((_rget(top), _rstat(top)), (data.encode("utf-8"), before), name + ": the record untouched")
        code, out, err = _align(tmp, top, [{"record_step": 1}], left_record="U-001", name=name + "-right")
        _refused(code, out, err, WHY_RIGHT)
        _eq(_IO["reads"], 1, name + ": the record not read before the --right file's class")
    absent = {"refused": "record-absent", "line": None, "reason": None}
    for name, make in (("no-records", lambda top: os.makedirs(os.path.join(top, BACKLOG_DIR))),
                       ("no-record", lambda top: os.makedirs(_rdir(top)))):
        top = os.path.join(tmp, name)
        make(top)
        code, out, err = _align(tmp, top, right, left_record="U-001", name=name)
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", absent, 0), name)
        _eq(sorted(os.listdir(os.path.join(top, BACKLOG_DIR))), [] if name == "no-records" else [RECORD_DIR],
            name + ": nothing made")
    elsewhere = os.path.join(tmp, "elsewhere")
    _rput(elsewhere, rec)
    for name, why, put in (("link", WHY_RECORD_FILE, lambda top: os.symlink(_rpath(elsewhere), _rpath(top))),
                           ("dir", WHY_RECORD_FILE, lambda top: os.mkdir(_rpath(top))),
                           ("records-link", WHY_RECORD_DIR,
                            lambda top: (os.rmdir(_rdir(top)), os.symlink(_rdir(elsewhere), _rdir(top))))):
        top = os.path.join(tmp, name)
        os.makedirs(_rdir(top))
        put(top)
        code, out, err = _align(tmp, top, right, left_record="U-001", name=name)
        _refused(code, out, err, why)
        _eq(_IO["writes"], 0, name + ": nothing written")
    _eq(_rget(elsewhere), rec.encode("utf-8"), "the link's target untouched")
    unit = {"refused": "record-form", "line": None, "reason": "unit"}
    top = os.path.join(tmp, "unit")
    _rput(top, rec.replace("  unit: U-001\n", "  unit: U-002\n"))
    before = _rstat(top)
    code, out, err = _align(tmp, top, right, left_record="U-001", name="unit")
    _eq((code, err, _obj(out), _IO["writes"]), (3, "", unit, 0), "another unit's record: record-form, unit")
    _rput(top, comment.replace("  unit: U-001\n", "  unit: U-002\n"))
    code, out, err = _align(tmp, top, right, left_record="U-001", name="unit-form")
    form = {"refused": "record-form", "line": _line_of(comment, "    # by hand"), "reason": "line"}
    _eq((code, _obj(out)), (3, form), "the form before the unit")
    top = os.path.join(tmp, "id")
    _rput(top, rec.replace("  id: U-001\n", "  id: U-002\n"))
    _eq(_aligned(tmp, top, right, left_record="U-001", name="id"), _alignment_of([(1, 1)], 3, 1),
        "the record's own id is compared with no name")


def case_align_record_step_left(tmp):
    """--left's {"record_step": <n>}, with --id, takes the record's step n -- its action, target and expect, decoded --
    where n is a confirmed step, and otherwise is exit 3, record-step, line and reason null: 9, no step; 2, differs; 3,
    blocked. The record is read only where a record_step stands, as --left-record reads it: record-absent, then
    record-form -- its shape, its form, then its unit, which must be --id -- then record-step; --id with no record_step
    reads none. walk-new's --from, with from_record, captures, unit and the rest,
    serves as a left list unchanged, read for its steps alone."""
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    before = _rstat(top)
    add = _astep("click", {"label": "Add item"}, {"kind": "visible", "label": "Item details"})
    left = {"unit": "U-001", "from_record": True, "role": "ignored", "steps": [{"record_step": 1}, add],
            "captures": [dict(CAP, after_step=1)]}
    new_order = _astep("navigate", "/Orders/New", {"kind": "heading", "text": "New order"})
    _eq(_aligned(tmp, top, [new_order, add], left=left, wid="U-001"), _alignment_of([(1, 1), (2, 2)], 2, 2),
        "the record's step 1, its expect the skeleton's")
    old_order = _astep("navigate", "/orders/new", {"kind": "heading", "text": "Old order"})
    _eq(_aligned(tmp, top, [old_order], left=[{"record_step": 1}], wid="U-001", name="old"),
        _alignment_of([(1, 1)], 1, 1, differs=[(1, 1)]), "the record's expect, compared")
    step = {"refused": "record-step", "line": None, "reason": None}
    for n in (9, 2, 3):
        code, out, err = _align(tmp, top, [old_order], left=[add, {"record_step": n}], wid="U-001", name="s%d" % n)
        _eq((code, err, _obj(out), _IO["writes"]), (3, "", step, 0), "record_step %d" % n)
    _eq((_rget(top), _rstat(top)), (_ec_record().encode("utf-8"), before), "the record untouched")
    other = os.path.join(tmp, "other")
    os.makedirs(os.path.join(other, BACKLOG_DIR))
    code, out, err = _align(tmp, other, [old_order], left=[{"record_step": 1}], wid="U-001", name="absent")
    _eq((code, err, _obj(out)), (3, "", {"refused": "record-absent", "line": None, "reason": None}), "record-absent")
    _eq(_aligned(tmp, other, [old_order], left=[add], wid="U-001", name="none"), _alignment_of([], 1, 1),
        "--id with no record_step: no record read")
    _eq(_IO["reads"], 2, "the two lists alone")
    _rput(other, _ec_record().replace("  unit: U-001\n", "  unit: U-002\n"))
    code, out, err = _align(tmp, other, [old_order], left=[{"record_step": 9}], wid="U-001", name="unit")
    _eq((code, err, _obj(out), _IO["writes"]), (3, "", {"refused": "record-form", "line": None, "reason": "unit"}, 0),
        "another unit's record: record-form, unit, before record-step")
    comment = _ec_record().replace("    target: \"/orders/new\"\n", "    # by hand\n    target: \"/orders/new\"\n")
    _rput(other, comment)
    code, out, err = _align(tmp, other, [old_order], left=[{"record_step": 9}], wid="U-001", name="form")
    _eq((code, err, _obj(out)), (3, "", {"refused": "record-form", "line": _line_of(comment, "    # by hand"),
                                         "reason": "line"}), "record-form, before record-step")


def case_align_nothing_pairs(tmp):
    """Lists with no step in common pair nothing: pairs empty, last_pair null, every step unpaired. A record whose
    steps: holds no step is in its form, and gives a left list of none."""
    top = _bare_top(tmp)
    a, b = _astep("click", {"label": "A"}), _astep("click", {"label": "B"})
    obj = _aligned(tmp, top, [b, b], left=[a])
    _eq(obj, {"pairs": [], "expect_differs": [], "digest_pairs": [], "left_unpaired": [1], "right_unpaired": [1, 2],
              "last_pair": None, "left": 1, "right": 2})
    top = os.path.join(tmp, "empty")
    _rput(top, REC_HEAD)
    _eq(_rcheck(top)["form"], WRITTEN, "a record of no step is in its form")
    _eq(_aligned(tmp, top, [b], left_record="U-001", name="empty"), _alignment_of([], 0, 1), "no step on the left")


def case_align_prints_no_text(tmp):
    """align prints indices and counts alone: no target, expect, value, role, environment or precondition text of
    either list or of the record reaches stdout, paired or unpaired, its expect differing or not. Stdout holds R6's
    keys, null, digits and JSON's own marks, nothing else."""
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    left = [_astep("click", {"label": "Qzleft one"}, {"kind": "qzkind", "label": "Qzexpect one"}),
            _astep("navigate", "/qz/left/two"), {"record_step": 1}]
    right = [_astep("click", {"label": "QZLEFT  ONE", "value": "qzvalue"}, {"kind": "qzkind", "label": "Qzother"}),
             _astep("type", {"label": "Qzright three"}, {"kind": "qzkind", "text": "qztext"}),
             _astep("navigate", "/Admin/Orders", {"kind": "qzkind"}),
             _astep("click", {"label": "Add item"}, {"kind": "visible", "label": "Qz details"})]
    outs = []
    for name, kw in (("left", {"left": left, "wid": "U-001"}), ("record", {"left_record": "U-001"})):
        code, out, err = _align(tmp, top, right, name=name, **kw)
        _eq((code, err), (0, ""), name)
        outs.append(out)
    _eq(_obj(outs[0])["expect_differs"], [[1, 1]], "a pair whose expect differs")
    _eq(_obj(outs[1])["digest_pairs"], [[3, 3]], "a digest pair")
    texts = ("qz", "orders", "add item", "details", "customer", "staging", "catalog", "seeded", "sha256", "84e4",
             "heading", "visible", "navigate", "click", "type")
    for name, out in zip(("left", "record"), outs):
        _true(not any(t in out.lower() for t in texts), name + ": no text of the lists or the record")
        rest = out
        for key in sorted(ALIGN_KEYS + ["null"], key=len, reverse=True):  # pairs stands inside digest_pairs
            rest = rest.replace(key, "")
        _true(re.fullmatch(r"[\[\]{}\",:0-9 \n]*", rest) is not None, name + ": keys, null, digits and marks alone")


def case_align_bad_args(tmp):
    """Each is exit 2 with its fixed line, nothing written and no git run. Before anything is read: both --left and
    --left-record, neither, no --right, --id with --left-record, a flag twice or as --flag=value, --record or --records
    on align, a path outside the absolute-path class, --left-record or --id outside the unit-id class, --repo no
    directory. Then each list held to its class: 201 steps or none, a step out of walk-new's -- a list value among
    them --, a record_step on the right or one outside its class, no steps, a file above 1 MiB or not a regular file;
    and a record_step with no --id, the record not read. --left is held to its class before --right. A list file of
    exactly 1 MiB is in; one byte more is out."""
    top = os.path.join(tmp, "top")
    _rput(top, _ec_record())
    step = _astep("click", {"label": "A"})
    good = _json_file(tmp, {"steps": [step]}, "good.json")
    base = ["align", "--repo", top, "--right", good]
    for argv, why in (
            (base + ["--left", good, "--left-record", "U-001"], WHY_USAGE),
            (base, WHY_USAGE),
            (["align", "--repo", top, "--left", good], WHY_USAGE),
            (base + ["--left-record", "U-001", "--id", "U-001"], WHY_USAGE),
            (base + ["--left", good, "--id", "U-001", "--id", "U-001"], WHY_USAGE),
            (base + ["--left", good, "--left", good], WHY_USAGE),
            (base + ["--right", good, "--left", good], WHY_USAGE),
            (base + ["--left-record", "U-001", "--left-record", "U-001"], WHY_USAGE),
            (base + ["--left=" + good], WHY_USAGE),
            (base + ["--left", good, "--record"], WHY_USAGE),
            (base + ["--left", good, "--records"], WHY_USAGE),
            (["align", "--right", good, "--left", good], WHY_USAGE),
            (base + ["--left", "good.json"], WHY_LEFT_PATH),
            (["align", "--repo", top, "--right", "good.json", "--left", good], WHY_RIGHT_PATH),
            (base + ["--left-record", "../x"], WHY_LEFT_RECORD),
            (base + ["--left", good, "--id", "../x"], WHY_ID),
            (["align", "--repo", good, "--right", good, "--left", good], WHY_REPO)):
        code, out, err = _call(argv)
        _refused(code, out, err, why)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (argv[3:],))
    big = _json_file(tmp, {"steps": [step], "pad": "x" * STEPS_FILE_CAP}, "big.json")
    linked = os.path.join(tmp, "linked.json")
    os.symlink(good, linked)
    files = [("201 steps", {"steps": [step] * 201}), ("no step", {"steps": []}), ("no steps", {"unit": "U-001"}),
             ("a list", [step]), ("steps an object", {"steps": {"action": "click"}}),
             ("an action out of class", {"steps": [dict(step, action="hover")]}),
             ("an expect with no kind", {"steps": [dict(step, expect={"label": "x"})]}),
             ("a key besides", {"steps": [dict(step, note="x")]}),
             ("a list value in a target", {"steps": [dict(step, target={"label": ["a", "b"]})]}),
             ("a list value in an expect", {"steps": [dict(step, expect={"kind": "visible", "label": ["a"]})]}),
             ("a list target", {"steps": [dict(step, target=["a"])]}),
             ("a record_step of 0", {"steps": [{"record_step": 0}]}),
             ("a record_step true", {"steps": [{"record_step": True}]}),
             ("a record_step beside a key", {"steps": [{"record_step": 1, "action": "click"}]})]
    for side, why in (("--left", WHY_LEFT), ("--right", WHY_RIGHT)):
        for k, (name, obj) in enumerate(files + [("above 1 MiB", big), ("a link", linked)]):
            path = obj if isinstance(obj, str) else _json_file(tmp, obj, "f%d.json" % k)
            argv = ["align", "--repo", top, "--right", path if side == "--right" else good,
                    "--left", path if side == "--left" else good, "--id", "U-001"]
            code, out, err = _call(argv)
            _refused(code, out, err, why)
            _eq((_IO["git"], _IO["writes"]), (0, 0), "%s %s: no git run, nothing written" % (side, name))
            _true(_IO["reads"] <= 2, "%s %s: the record not read" % (side, name))
    for side, why in (("--left", WHY_LEFT), ("--right", WHY_RIGHT)):  # 1 MiB, 1,048,576 bytes, in; one byte more out
        for size, ok in ((1048576, True), (1048577, False)):
            head = json.dumps({"steps": [step], "pad": ""})
            path = _json_file(tmp, json.dumps({"steps": [step], "pad": "x" * (size - len(head))}), "edge.json")
            _eq(os.path.getsize(path), size, "the file's size")
            argv = ["align", "--repo", top, "--right", path if side == "--right" else good,
                    "--left", path if side == "--left" else good]
            code, out, err = _call(argv)
            if ok:
                _eq((code, err, _obj(out)["pairs"]), (0, "", [[1, 1]]), "%s of %d bytes, in" % (side, size))
            else:
                _refused(code, out, err, why)
    many = _json_file(tmp, {"steps": [step] * 201}, "many.json")
    code, out, err = _call(["align", "--repo", top, "--right", many, "--left", many])
    _refused(code, out, err, WHY_LEFT)
    _eq(_IO["reads"], 1, "--left held to its class first")
    rs = _json_file(tmp, {"steps": [{"record_step": 1}]}, "rs.json")
    code, out, err = _call(["align", "--repo", top, "--right", rs, "--left", good])
    _refused(code, out, err, WHY_RIGHT)
    code, out, err = _call(["align", "--repo", top, "--right", good, "--left", rs])
    _refused(code, out, err, WHY_LEFT_ID)
    _eq(_IO["reads"], 2, "a record_step with no --id: the two lists read, the record not")


# ---- moved --records ----

def _records_repo(tmp):
    """A repository whose branch docs/a drafts U-2 and adds U-2's record, .dev-workflows/records/U-2.yml, and whose
    main, after docs/a was cut from it, adds U-1's; HEAD on main, no origin."""
    top = _repo(tmp, _units(("U-1", "missing"), ("U-2", "missing")))
    _fx(top, "switch", "-q", "-c", "docs/a")
    _put(top, _units(("U-1", "missing"), ("U-2", "drafted")))
    _rput(top, "a record\n", "U-2")
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "docs/a drafts U-2, its record")
    _fx(top, "switch", "-q", "main")
    _rput(top, "a record\n", "U-1")
    _fx(top, "add", "-A")
    _fx(top, "commit", "-qm", "U-1's record on main")
    return top


def _moved_records(top, *ids, base="main"):
    """moved --records' records member, once every other key is checked against moved's stdout without the flag, byte
    for byte, and records is checked to come last."""
    code, out, err = _moved(top, *ids, base=base, records=True)
    _eq((code, err), (0, ""), "moved --records' exit and stderr")
    obj = _obj(out)
    _eq(list(obj)[-1], "records", "records, after today's keys")
    got = obj.pop("records")
    code, plain, err = _moved(top, *ids, base=base)
    _eq((code, err), (0, ""), "moved's exit and stderr")
    _eq(json.dumps(obj, indent=2, ensure_ascii=True) + "\n", plain, "today's keys, byte for byte")
    return got


def _commit_record(top, uid, message, date=None):
    """A commit on the branch HEAD is on that adds <uid>'s record."""
    _rput(top, "a record\n", uid)
    _fx(top, "add", "-A", date=date)
    _fx(top, "commit", "-qm", message, date=date)


def case_moved_records_base_and_refs(tmp):
    """main, the base, holds U-1's record; docs/a, whose commit HEAD lacks, holds U-2's. With origin, the base is
    origin/main, and the local main is a base member where moved reads it -- holding commits origin/main lacks, HEAD
    not on it, or one git cannot place -- so a record either holds is named by it, origin/main first; a local main that
    is an ancestor of origin/main, or that HEAD is on, is not read. R11b: where git reads docs/a's status and not its
    records, docs/a stands in moved, which its status gives, and in unreadable at once."""
    top = _records_repo(tmp)
    _eq(_moved_records(top, "U-1", "U-2"),
        {"base": {"U-1": ["main"]}, "refs": {"U-2": [{"ref": "docs/a", "ahead": True}]}, "examined": 1})
    docs_a, real = _fx(top, "rev-parse", "docs/a").strip(), _git

    def git(top_, *args):
        if args == ("ls-tree", "-z", "--full-tree", docs_a, "--", REC_TREE_PATH + "U-1.yml", REC_TREE_PATH + "U-2.yml"):
            return 128, b""
        return real(top_, *args)
    code, out, err = _with("_git", git, lambda: _moved(top, "U-1", "U-2", records=True))
    _eq((code, err, _obj(out)), (0, "", {
        "moved": {"U-2": ["docs/a"]}, "unreadable": ["docs/a"], "base": {"moved": {}, "unreadable": []}, "read": 1,
        "more": 0, "names_outside_class": 0, "records": {"base": {"U-1": ["main"]}, "refs": {}, "examined": 1}}),
        "docs/a in moved and in unreadable at once")
    four = (("U-1", "missing"), ("U-2", "missing"), ("U-3", "missing"), ("U-4", "missing"))
    sub = os.path.join(tmp, "origin")
    os.makedirs(sub)
    top, other = _cloned(sub, _units(*four))
    _fx(top, "branch", "w")
    _rput(top, "a record\n", "U-1")
    _commit_record(top, "U-3", "the local main: U-1's and U-3's records, unpushed")
    _rput(other, "a record\n", "U-2")
    _commit_record(other, "U-3", "origin: U-2's and U-3's records")
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_records(top, "U-1", "U-2", "U-3", "U-4"),
        {"base": {"U-1": ["main"], "U-2": ["origin/main"], "U-3": ["origin/main", "main"]}, "refs": {},
         "examined": 0}, "a local main holding commits origin/main lacks")
    local, remote = (_fx(top, "rev-parse", ref).strip() for ref in ("main", "origin/main"))
    real = _git
    for k, answer in enumerate(((128, b""), None)):  # one git cannot place is read, as moved reads it
        def git(top_, *args, answer=answer):
            return answer if args == ("merge-base", "--is-ancestor", local, remote) else real(top_, *args)
        _eq(_with("_git", git, lambda: _moved_records(top, "U-1", "U-2", "U-3")),
            {"base": {"U-1": ["main"], "U-2": ["origin/main"], "U-3": ["origin/main", "main"]}, "refs": {},
             "examined": 0}, "a local main git cannot place, %d" % k)
    _fx(top, "switch", "-q", "main")
    _eq(_moved_records(top, "U-1", "U-2", "U-3"),
        {"base": {"U-2": ["origin/main"], "U-3": ["origin/main"]}, "refs": {}, "examined": 0}, "HEAD on the local main")
    sub = os.path.join(tmp, "behind")
    os.makedirs(sub)
    top, other = _cloned(sub, _units(*four))
    _fx(top, "branch", "w")
    _commit_record(other, "U-4", "origin: U-4's record")
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "pull", "-q", "--ff-only", "origin", "main")
    _fx(other, "rm", "-q", REC_TREE_PATH + "U-4.yml")
    _fx(other, "commit", "-qm", "origin: U-4's record removed")
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_records(top, "U-4"), {"base": {}, "refs": {}, "examined": 0}, "a local main behind origin/main")


def case_moved_records_ahead_false(tmp):
    """refs/remotes/origin/<HEAD's branch> at HEAD's commit, which holds U-3's record: HEAD holds every commit it does,
    so it is not ahead. Where HEAD is on main instead, both w and origin/w are ahead. `merge-base --is-ancestor <oid>
    HEAD` exiting neither 0 nor 1, or not answering, is ahead."""
    top = _repo(tmp, _units(("U-3", "missing")))
    _fx(top, "switch", "-q", "-c", "w")
    _commit_record(top, "U-3", "w: U-3's record")
    _fx(top, "update-ref", "refs/remotes/origin/w", "HEAD")
    _eq(_moved_records(top, "U-3"), {"base": {}, "refs": {"U-3": [{"ref": "origin/w", "ahead": False}]},
                                     "examined": 1})
    real = _git
    for k, answer in enumerate(((128, b""), None)):
        def git(top_, *args, answer=answer, **kw):
            if args[:2] == ("merge-base", "--is-ancestor") and args[-1] == "HEAD":
                return answer
            return real(top_, *args, **kw)
        _eq(_with("_git", git, lambda: _moved_records(top, "U-3")),
            {"base": {}, "refs": {"U-3": [{"ref": "origin/w", "ahead": True}]}, "examined": 1}, "git answering %d" % k)
    _fx(top, "switch", "-q", "main")
    got = _moved_records(top, "U-3")
    got["refs"]["U-3"].sort(key=lambda r: r["ref"])
    _eq(got, {"base": {}, "refs": {"U-3": [{"ref": "origin/w", "ahead": True}, {"ref": "w", "ahead": True}]},
              "examined": 2}, "HEAD on main")


def case_moved_records_merged_ref_left_out(tmp):
    """docs/m, merged into main, holds U-5's record, which main has since removed: the base's own read covers what it
    holds, so docs/m is left out and examined counts it not. `merge-base --is-ancestor <oid> <base>` exiting neither 0
    nor 1, or not answering, leaves it in."""
    top = _repo(tmp, _units(("U-5", "missing")))
    _fx(top, "switch", "-q", "-c", "docs/m")
    _commit_record(top, "U-5", "docs/m: U-5's record")
    _fx(top, "switch", "-q", "main")
    _fx(top, "merge", "-q", "--no-ff", "-m", "merge docs/m", "docs/m")
    _fx(top, "rm", "-q", REC_TREE_PATH + "U-5.yml")
    _fx(top, "commit", "-qm", "main removes U-5's record")
    _eq(_moved_records(top, "U-5"), {"base": {}, "refs": {}, "examined": 0})
    oid = _fx(top, "rev-parse", "docs/m").strip()
    real = _git
    for k, answer in enumerate(((128, b""), None)):
        def git(top_, *args, answer=answer, **kw):
            if args[:3] == ("merge-base", "--is-ancestor", oid) and args[-1] != "HEAD":
                return answer
            return real(top_, *args, **kw)
        _eq(_with("_git", git, lambda: _moved_records(top, "U-5")),
            {"base": {}, "refs": {"U-5": [{"ref": "docs/m", "ahead": False}]}, "examined": 1}, "git answering %d" % k)


def case_moved_records_unkept_ref_seen(tmp):
    """docs/u's backlog is its merge base's, so moved does not keep it and read counts it not; its record is listed
    all the same. Past moved's 20-kept cap, it reads the first 60 refs moved lists past its drops, merged ones left out
    after the 60 are taken: a ref among them is listed; one past them is not. R11b: one among them whose tree git
    cannot read, past where moved stopped, is listed unreadable by its own name."""
    top = _repo(tmp, _units(("U-2", "missing")))
    _fx(top, "switch", "-q", "-c", "docs/u")
    _commit_record(top, "U-2", "docs/u: U-2's record, the backlog as it was")
    _fx(top, "switch", "-q", "main")
    code, out, err = _moved(top, "U-2")
    _eq((code, _obj(out)["read"]), (0, 0), "moved does not keep docs/u")
    _eq(_moved_records(top, "U-2"), {"base": {}, "refs": {"U-2": [{"ref": "docs/u", "ahead": True}]},
                                     "examined": 1})
    top = _repo(tmp, _units(("U-2", "missing")), "window")
    main_oid = _fx(top, "rev-parse", "main").strip()
    _branch_with(top, "kept", _units(("U-2", "drafted")))
    _fx(top, "switch", "-q", "-c", "held")
    _commit_record(top, "U-2", "held: U-2's record")
    _fx(top, "switch", "-q", "main")
    trees = {name: _fx(top, "rev-parse", name + "^{tree}").strip() for name in ("kept", "held")}
    for name in ("kept", "held"):
        _fx(top, "branch", "-q", "-D", name)
    for k in range(62):  # r21 and r59 hold U-2's record, r00 to r20 are kept, each older than the one before it
        tree = trees["held" if k in (21, 59) else "kept"]
        commit = _fx(top, "commit-tree", tree, "-p", main_oid, "-m", "r%02d" % k, date=1700001000 - k).strip()
        _fx(top, "update-ref", "refs/heads/r%02d" % k, commit)
    for name in ("m0", "m1"):  # merged, at main's own commit, newer than every r: the first two of the 60
        _fx(top, "update-ref", "refs/heads/" + name, main_oid)
    res = _moved_ok(top, "U-2")
    _eq((res["read"], res["more"]), (20, 64 - 22), "moved kept 20, and stopped")
    _eq(_moved_records(top, "U-2"), {"base": {}, "refs": {"U-2": [{"ref": "r21", "ahead": True}]}, "examined": 58})
    # R11b: r21's tree, past the point moved stopped and behind the two merged refs, cannot be read: it is named by
    # itself, never by the ref at its place among those read, and listed though moved never examined it.
    r21, real = _fx(top, "rev-parse", "r21").strip(), _git

    def git(top_, *args):
        if args == ("ls-tree", "-z", "--full-tree", r21, "--", REC_TREE_PATH + "U-2.yml"):
            return 128, b""
        return real(top_, *args)
    code, out, err = _with("_git", git, lambda: _moved(top, "U-2", records=True))
    _eq((code, err), (0, ""), "r21's ls-tree failing: the read goes on")
    got = _obj(out)
    _eq((got["unreadable"], got["read"], got["more"], got["records"]),
        (["r21"], 20, 64 - 22, {"base": {}, "refs": {}, "examined": 58}), "r21 unreadable, by its own name")


def case_moved_records_any_object(tmp):
    """Any entry at a ref's .dev-workflows/records/<id>.yml counts as a record: a directory, a symbolic link, an
    executable file, a submodule's entry, whose commit the repository lacks. A ref whose records is a file, or which
    holds nothing at the path, holds none. In a blobless clone, its source moved away, a record whose blob the
    clone lacks still counts, its entry being in the tree, and an absent path still holds none."""
    top = _repo(tmp, _units(("U-1", "missing")))
    rdir = os.path.join(top, BACKLOG_DIR, RECORD_DIR)
    for k, (name, make) in enumerate((
            ("docs/dir", lambda: (os.makedirs(os.path.join(rdir, "U-1.yml")),
                                  open(os.path.join(rdir, "U-1.yml", "x"), "w").close())),
            ("docs/link", lambda: (os.makedirs(rdir), os.symlink("elsewhere", os.path.join(rdir, "U-1.yml")))),
            ("docs/exec", lambda: (_rput(top, "x\n", "U-1"), os.chmod(_rpath(top, "U-1"), 0o755))),
            ("docs/gitlink", lambda: _fx(top, "update-index", "--add", "--cacheinfo",
                                         "160000,%s,%sU-1.yml" % ("0123456789" * 4, REC_TREE_PATH))),
            ("docs/file", lambda: open(rdir, "w").close()),
            ("docs/other", lambda: _rput(top, "x\n", "U-9")))):
        _fx(top, "switch", "-q", "-c", name, "main")
        make()
        if name != "docs/gitlink":  # the index alone holds a submodule's entry: add -A would drop it again
            _fx(top, "add", "-A", date=1700000000 + k)
        _fx(top, "commit", "-qm", name, date=1700000000 + k)
        _fx(top, "switch", "-q", "main")
        _true(not os.path.lexists(rdir), name + ": git took the records path away again")
    _eq(_moved_records(top, "U-1"),
        {"base": {}, "refs": {"U-1": [{"ref": "docs/gitlink", "ahead": True}, {"ref": "docs/exec", "ahead": True},
                                      {"ref": "docs/link", "ahead": True}, {"ref": "docs/dir", "ahead": True}]},
         "examined": 6})
    clone, blob = _partial_clone(tmp, "blobless", "blob:none")
    try:
        _fx(clone, "cat-file", "-e", blob)
        absent = False
    except subprocess.CalledProcessError:
        absent = True
    _true(absent, "the blobless clone lacks the record's blob")
    _eq(_moved_records(clone, "U-1", "U-9"),
        {"base": {}, "refs": {"U-1": [{"ref": "origin/docs/x", "ahead": True}]}, "examined": 1},
        "a blobless clone: the record counts by its entry; U-9's absent path holds none")


def _partial_clone(tmp, name, filter_spec, keep=False):
    """A clone at <tmp>/<name>, by file:// with --filter=<filter_spec>, of a repository whose main holds U-1 and U-9
    and whose branch docs/x, cut from main, adds U-1's record and leaves the backlog as it was; the repository is then
    moved away, so its promisor cannot answer, unless `keep`. (the clone, the record's blob id)"""
    src = _repo(tmp, _units(("U-1", "missing"), ("U-9", "missing")), name + "-src")
    _fx(src, "switch", "-q", "-c", "docs/x")
    _commit_record(src, "U-1", "docs/x: U-1's record")
    _fx(src, "switch", "-q", "main")
    blob = _fx(src, "rev-parse", "docs/x:" + REC_TREE_PATH + "U-1.yml").strip()
    _fx(src, "config", "uploadpack.allowFilter", "true")
    top = os.path.join(tmp, name)
    _fx(tmp, "-c", "protocol.file.allow=always", "clone", "-q", "--filter=" + filter_spec, "file://" + src, top)
    _eq(_fx(top, "config", "--get", "remote.origin.partialclonefilter").strip(), filter_spec, name + "'s filter")
    if not keep:
        os.rename(src, src + "-gone")
    return top, blob


def case_moved_records_one_ls_tree_per_ref(tmp):
    """Each base member and each ref read is asked by one `git ls-tree -z --full-tree <oid> -- <path>...`, every --id's
    record path in it, in --id's order -- the base first, then each ref, newest first -- here three refs and two ids; no
    cat-file reads a record. An ls-tree that answers outside its form is exit 2 with R11's line, stdout empty: bytes
    after its last NUL, an entry with none, an empty entry, a mode or a type outside its set, an object id of another
    length, a path not asked for -- one that only ends as an asked one does among them -- or given twice, an entry not
    <mode> SP <type> SP <oid> TAB <path>. So is a ref whose object id git printed outside the object-id class, which no
    ls-tree is then asked about. R11b: a ref whose ls-tree exits other than 0, or does not answer, is a tree git cannot
    read here, never "no record": it is listed unreadable, as moved lists a ref it cannot answer for, is named in no
    records entry, and the read goes on, exit 0 -- in unreadable once, its refs newest first, where moved lists one too;
    and so is a treeless clone, a ref's tree absent locally, whether its promisor is moved away or could still answer,
    since the script lets git fetch nothing: the tree is as absent after the run. A tree:2 clone holds the ref's backlog
    and not its records/ tree: moved alone lists nothing, and --records lists the ref, which read counts not."""
    top = _repo(tmp, _units(("U-1", "missing"), ("U-2", "missing")))
    for k, name in enumerate(("r1", "r2", "r3")):
        _fx(top, "switch", "-q", "-c", name, "main")
        _commit_record(top, "U-%d" % (1 + k % 2), name, date=1700000000 + k)
    _fx(top, "switch", "-q", "main")
    oids = [_fx(top, "rev-parse", name).strip() for name in ("main", "r3", "r2", "r1")]
    paths = (REC_TREE_PATH + "U-1.yml", REC_TREE_PATH + "U-2.yml")
    real, calls = _git, []

    def logged(top_, *args):
        calls.append(args)
        return real(top_, *args)
    _with("_git", logged, lambda: _moved(top, "U-1", "U-2"))
    plain = list(calls)
    calls[:] = []
    got = _with("_git", logged, lambda: _moved(top, "U-1", "U-2", records=True))
    _eq(_IO["git"], len(calls), "_IO counts every git call")
    _eq(calls[:len(plain)], plain, "moved's own calls first, as without the flag")
    extra = calls[len(plain):]
    _eq([c for c in extra if c[0] == "ls-tree"], [("ls-tree", "-z", "--full-tree", oid, "--") + paths for oid in oids],
        "one ls-tree per base member and per ref read, every path in it")
    _eq(sorted(c[:2] for c in extra if c[0] != "ls-tree"), [("merge-base", "--is-ancestor")] * 6,
        "beside them, three merged tests and three ahead tests, and no cat-file")
    _eq((got[0], _obj(got[1])["records"]),
        (0, {"base": {}, "refs": {"U-1": [{"ref": "r3", "ahead": True}, {"ref": "r1", "ahead": True}],
                                  "U-2": [{"ref": "r2", "ahead": True}]}, "examined": 3}))
    held = real(top, "ls-tree", "-z", "--full-tree", oids[1], "--", *paths)[1]
    blob = _fx(top, "rev-parse", "r3:" + paths[0]).strip()
    _eq(held, ("100644 blob %s\t%s\0" % (blob, paths[0])).encode("ascii"), "r3's answer, in ls-tree -z's form")
    plain_keys = {"moved": {}, "unreadable": [], "base": {"moved": {}, "unreadable": []}, "read": 0, "more": 0,
                  "names_outside_class": 0}
    for k, answer in enumerate((None, (128, b""), (1, held))):  # r3's records ls-tree alone: a tree git cannot read
        def git(top_, *args, answer=answer):
            return answer if args == ("ls-tree", "-z", "--full-tree", oids[1], "--") + paths else real(top_, *args)
        code, out, err = _with("_git", git, lambda: _moved(top, "U-1", "U-2", records=True))
        _eq((code, err), (0, ""), "r3's ls-tree failing, %d: the read goes on" % k)
        _eq(_obj(out), dict(plain_keys, unreadable=["r3"], records={
            "base": {}, "refs": {"U-1": [{"ref": "r1", "ahead": True}], "U-2": [{"ref": "r2", "ahead": True}]},
            "examined": 3}), "r3 unreadable, in no records entry, %d" % k)
    # moved itself cannot read r2's backlog, so lists it; --records cannot read r3's, r2's or r1's tree: each is listed
    # once, newest first, and read counts r2 alone, the one moved kept.

    def lost(top_, *args):
        if args[:3] == ("ls-tree", "-z", "--full-tree") and args[3] in oids[1:]:
            if args[4:] == ("--",) + paths or args[3:] == (oids[2], "--", BACKLOG_PATH):
                return None
        return real(top_, *args)
    code, out, err = _with("_git", lost, lambda: _moved(top, "U-1", "U-2"))
    _eq((code, err, _obj(out)), (0, "", dict(plain_keys, unreadable=["r2"], read=1)), "moved alone lists r2")
    code, out, err = _with("_git", lost, lambda: _moved(top, "U-1", "U-2", records=True))
    _eq((code, err, _obj(out)), (0, "", dict(plain_keys, unreadable=["r3", "r2", "r1"], read=1, records={
        "base": {}, "refs": {}, "examined": 3})), "each ref once, newest first")
    for k, answer in enumerate(((0, held[:-1]), (0, held + b"x"), (0, held + b"x\0"),
                                (0, held + held), (0, held.replace(b"U-1.yml", b"U-3.yml")),
                                (0, held.replace(b"\t", b"\tx/")),  # ends as an asked path does, and is none of them
                                (0, held.replace(b"U-1.yml", b"U-1.yml x")), (0, held.replace(b"100644", b"100664")),
                                (0, held.replace(b"100644", b"10644")), (0, held.replace(b" blob ", b" blub ")),
                                (0, held.replace(b"\t", b" ")), (0, held.replace(b"\t", b"x\t")),
                                (0, held + b"\0"), (0, held.replace(blob.encode("ascii"), blob[:39].encode("ascii"))))):
        def git(top_, *args, answer=answer):
            return answer if args[:4] == ("ls-tree", "-z", "--full-tree", oids[1]) else real(top_, *args)
        code, out, err = _with("_git", git, lambda: _moved(top, "U-1", "U-2", records=True))
        _refused(code, out, err, WHY_RECORDS)
    calls[:] = []

    def odd(top_, *args):
        calls.append(args)
        r = real(top_, *args)
        if args[:1] == ("for-each-ref",):
            return r[0], r[1].replace(oids[2].encode("ascii"), b"z" * 40, 1)
        return r
    code, out, err = _with("_git", odd, lambda: _moved(top, "U-1", "U-2", records=True))
    _refused(code, out, err, WHY_RECORDS)
    _true(not any(c[-1] == paths[-1] for c in calls), "no ls-tree asked for a record")
    for name, keep in (("treeless", False), ("treeless-kept", True)):  # kept: its promisor could answer, is not asked
        clone, _ = _partial_clone(tmp, name, "tree:0", keep=keep)
        tree = _git(clone, "log", "-1", "--format=%T", "origin/docs/x")[1].decode("ascii").strip()
        _true(OBJECT_ID_RE.fullmatch(tree) and _git(clone, "cat-file", "-e", tree)[0] != 0,
              name + ": the clone lacks origin/docs/x's tree")
        code, out, err = _moved(clone, "U-1", "U-9")
        _eq((code, err, _obj(out)["unreadable"]), (0, "", ["origin/docs/x"]), name + ": moved alone runs")
        _eq(_moved_records(clone, "U-1", "U-9"), {"base": {}, "refs": {}, "examined": 1},
            name + ": origin/docs/x listed unreadable once, its record unknown, exit 0")
        _true(_git(clone, "cat-file", "-e", tree)[0] != 0, name + ": nothing fetched, the tree still absent")
    plain = {"moved": {}, "unreadable": [], "base": {"moved": {}, "unreadable": []}, "read": 0, "more": 0,
             "names_outside_class": 0}
    for name, keep in (("depth2", False), ("depth2-kept", True)):  # the backlog's tree held, records/ not
        clone, _ = _partial_clone(tmp, name, "tree:2", keep=keep)
        sub = _git(clone, "rev-parse", "--verify", "--quiet", "origin/docs/x:" + REC_TREE_PATH.rstrip("/"))
        tree = sub[1].decode("ascii").strip() if sub and sub[0] == 0 else ""
        _true(OBJECT_ID_RE.fullmatch(tree) and _git(clone, "cat-file", "-e", tree)[0] != 0,
              name + ": the clone lacks origin/docs/x's records tree")
        code, out, err = _moved(clone, "U-1", "U-9")
        _eq((code, err, _obj(out)), (0, "", plain), name + ": moved alone reads the backlog, and lists nothing")
        code, out, err = _moved(clone, "U-1", "U-9", records=True)
        _eq((code, err, _obj(out)), (0, "", dict(plain, unreadable=["origin/docs/x"], records={
            "base": {}, "refs": {}, "examined": 1})), name + ": --records lists origin/docs/x, read counting it not")
        _true(_git(clone, "cat-file", "-e", tree)[0] != 0, name + ": nothing fetched, the records tree still absent")


def case_moved_records_unreadable_base(tmp):
    """R11b: a base member whose ls-tree exits other than 0, or does not answer, leaves the base's records unknown,
    never "no record": it is listed in unreadable and in base's unreadable, as moved lists a base it cannot read -- the
    base first, then the local <base>, then each ref, each once -- is named in no records entry, and the refs are still
    read, exit 0. In a treeless clone whose base, docs/x, has a tree the clone lacks, moved itself lists the base,
    whether its promisor is moved away or could answer, since the script lets git fetch nothing, and docs/y, made in the
    clone, is read. Where git reads a base member's status and not its records -- origin/main's ls-tree of the records,
    or the local main's, failing alone -- --records lists it, in its place whichever of the two lists each name: the
    base before the local <base>, a member before a ref, which read counts only where moved kept it. A base member's
    ls-tree answering outside its form stays exit 2. Where origin/main moved U-1 since w left it and git cannot read
    its records, it stands in moved and base's moved, as its status gives, and in unreadable and base's unreadable."""
    for name, keep in (("treeless", False), ("treeless-kept", True)):
        clone, _ = _partial_clone(tmp, name, "tree:0", keep=keep)
        _fx(clone, "switch", "-q", "-c", "docs/y")
        _commit_record(clone, "U-9", "docs/y: U-9's record, made in the clone")
        _fx(clone, "switch", "-q", "main")
        tree = _git(clone, "log", "-1", "--format=%T", "origin/docs/x")[1].decode("ascii").strip()
        _true(OBJECT_ID_RE.fullmatch(tree) and _git(clone, "cat-file", "-e", tree)[0] != 0,
              name + ": the clone lacks the base's tree")
        code, out, err = _moved(clone, "U-1", "U-9", base="docs/x")
        _eq((code, err, _obj(out)["base"]), (0, "", {"moved": {}, "unreadable": ["origin/docs/x"]}),
            name + ": moved alone lists the base unreadable")
        _eq(_moved_records(clone, "U-1", "U-9", base="docs/x"),
            {"base": {}, "refs": {"U-9": [{"ref": "docs/y", "ahead": True}]}, "examined": 1},
            name + ": the base's record unknown, docs/y read")
        _true(_git(clone, "cat-file", "-e", tree)[0] != 0, name + ": nothing fetched, the tree still absent")
    four = (("U-1", "missing"), ("U-2", "missing"), ("U-3", "missing"), ("U-4", "missing"))
    sub = os.path.join(tmp, "origin")
    os.makedirs(sub)
    top, other = _cloned(sub, _units(*four))
    _fx(top, "branch", "w")
    _rput(top, "a record\n", "U-1")
    _commit_record(top, "U-3", "the local main: U-1's and U-3's records, unpushed")
    _rput(other, "a record\n", "U-2")
    _commit_record(other, "U-3", "origin: U-2's and U-3's records")
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "-c", "docs/r", "w")
    _commit_record(top, "U-4", "docs/r: U-4's record")
    _fx(top, "switch", "-q", "w")
    ids = ("U-1", "U-2", "U-3", "U-4")
    docs_r = {"U-4": [{"ref": "docs/r", "ahead": True}]}
    _eq(_moved_records(top, *ids), {"base": {"U-1": ["main"], "U-2": ["origin/main"], "U-3": ["origin/main", "main"]},
                                    "refs": docs_r, "examined": 1}, "every member read")
    remote, local, ref = (_fx(top, "rev-parse", n).strip() for n in ("origin/main", "main", "docs/r"))
    paths = tuple(REC_TREE_PATH + uid + ".yml" for uid in ids)
    real = _git

    def failing(answer, records_of, status_of=()):
        def git(top_, *args):
            if args[:3] == ("ls-tree", "-z", "--full-tree") and (
                    (args[3] in records_of and args[4:] == ("--",) + paths)
                    or (args[3] in status_of and args[4:] == ("--", BACKLOG_PATH))):
                return answer
            return real(top_, *args)
        return git
    for k, answer in enumerate((None, (128, b""))):
        for what, records_of, status_of, lists, bases, records in (
                ("origin/main's records", (remote,), (), ["origin/main"], ["origin/main"],
                 {"base": {"U-1": ["main"], "U-3": ["main"]}, "refs": docs_r, "examined": 1}),
                ("the local main's records", (local,), (), ["main"], ["main"],
                 {"base": {"U-2": ["origin/main"], "U-3": ["origin/main"]}, "refs": docs_r, "examined": 1}),
                ("every member's and docs/r's records", (remote, local, ref), (), ["origin/main", "main", "docs/r"],
                 ["origin/main", "main"], {"base": {}, "refs": {}, "examined": 1}),
                ("origin/main's records, and the local main's status, which moved lists", (remote,), (local,),
                 ["origin/main", "main"], ["origin/main", "main"],
                 {"base": {"U-1": ["main"], "U-3": ["main"]}, "refs": docs_r, "examined": 1})):
            code, out, err = _with("_git", failing(answer, records_of, status_of),
                                   lambda: _moved(top, *ids, records=True))
            _eq((code, err), (0, ""), "%s, %d: the read goes on" % (what, k))
            _eq(_obj(out), {"moved": {}, "unreadable": lists, "base": {"moved": {}, "unreadable": bases}, "read": 0,
                            "more": 0, "names_outside_class": 0, "records": records}, "%s, %d" % (what, k))
    for member in (remote, local):  # outside its form is git's anomaly, never a tree a clone lacks
        code, out, err = _with("_git", failing((0, b"x"), (member,)), lambda: _moved(top, *ids, records=True))
        _refused(code, out, err, WHY_RECORDS)
    sub = os.path.join(tmp, "moving")  # origin/main drafts U-1, with its record, after w is cut from it
    os.makedirs(sub)
    top, other = _cloned(sub, _units(*four[:2]))
    _fx(top, "branch", "w")
    _rput(other, "a record\n", "U-1")
    _commit_units(other, "origin drafts U-1, with its record", ("U-1", "drafted"), four[1])
    _fx(other, "push", "-q", "origin", "main")
    _fx(top, "fetch", "-q", "origin")
    _fx(top, "switch", "-q", "w")
    _eq(_moved_records(top, "U-1", "U-2"), {"base": {"U-1": ["origin/main"]}, "refs": {}, "examined": 0},
        "origin/main read: it moved U-1 and holds its record")
    moving = _fx(top, "rev-parse", "origin/main").strip()
    asked = ("ls-tree", "-z", "--full-tree", moving, "--", REC_TREE_PATH + "U-1.yml", REC_TREE_PATH + "U-2.yml")
    for k, answer in enumerate((None, (128, b""))):
        def git(top_, *args, answer=answer):
            return answer if args == asked else real(top_, *args)
        code, out, err = _with("_git", git, lambda: _moved(top, "U-1", "U-2", records=True))
        _eq((code, err, _obj(out)), (0, "", {
            "moved": {"U-1": ["origin/main"]}, "unreadable": ["origin/main"],
            "base": {"moved": {"U-1": ["origin/main"]}, "unreadable": ["origin/main"]}, "read": 0, "more": 0,
            "names_outside_class": 0, "records": {"base": {}, "refs": {}, "examined": 0}}),
            "origin/main in moved and base's moved, and in unreadable and base's unreadable, at once, %d" % k)


def case_moved_records_bad_args(tmp):
    """--records is a bare flag of moved alone: given twice, with a value, or to another verb, exit 2, nothing read,
    run or written."""
    top = _repo(tmp, MINI)
    good = _json_file(tmp, {"steps": [_astep("click", {"label": "A"})]}, "good.json")
    moved = ["moved", "--repo", top, "--base", "main", "--id", "U-001"]
    for argv in (moved + ["--records", "--records"], moved + ["--records=x"], moved + ["--records", "x"],
                 ["edit", "--repo", top, "--id", "U-001", "--status", "drafted", "--records"],
                 ["check", "--repo", top, "--records"],
                 ["align", "--repo", top, "--right", good, "--left", good, "--records"],
                 ["walk-check", "--repo", top, "--id", "U-001", "--records"],
                 ["id-class", "--id", "U-001", "--records"]):
        code, out, err = _call(argv)
        _refused(code, out, err, WHY_USAGE)
        _eq(dict(_IO), {"git": 0, "reads": 0, "writes": 0}, "%r: nothing read, run or written" % (argv[:1] + argv[3:],))


# moved's stdout without --records over _records_repo with a bad-shape branch, taken from the script at c973ad798,
# before --records.
MOVED_PLAIN = ('{\n  "moved": {\n    "U-2": [\n      "docs/a"\n    ]\n  },\n  "unreadable": [\n    "bad-shape"\n  ],\n'
               '  "base": {\n    "moved": {},\n    "unreadable": []\n  },\n  "read": 2,\n  "more": 0,\n'
               '  "names_outside_class": 0\n}\n')


def case_moved_without_records_unchanged(tmp):
    """Without --records, moved prints what it printed before the flag, byte for byte, over refs and a base that hold
    records: no records key, every other key as it was."""
    top = _records_repo(tmp)
    _branch_with(top, "bad-shape", _units(("U-1", "missing"), ("U-2", "missing")).replace(
        "    blocked_by: []\n", "    blocked_by: |\n", 1))
    code, out, err = _moved(top, "U-1", "U-2")
    _eq((code, out, err), (0, MOVED_PLAIN, ""), "stdout, byte for byte")
    _true("records" not in out, "no records key")


CASES = (case_bf_sample_in_shape, case_crlf_ok, case_quoted_scalars_in, case_block_scalar_out,
         case_quoted_multiline_out, case_flow_question_out,
         case_flow_multiline_out, case_continuation_out, case_nested_continuation_out,
         case_anchor_alias_tag_tab_out, case_control_out, case_encoding_out, case_key_out, case_second_id_out,
         case_duplicate_status_out, case_column0_entries_out, case_nbsp_indent_out, case_trailing_text_out,
         case_status_missing_out, case_status_flow_out, case_document_start_line_one_only,
         case_entry_indent_non_id_out, case_too_large_out,
         case_units_twice_out, case_units_flow_out, case_units_empty_ok, case_under_indent_out, case_id_quoted_out,
         case_duplicate_id, case_symlink_refused, case_not_regular_refused, case_moved_on_branch,
         case_ref_name_outside_class, case_ref_unreadable, case_absent_not_moved, case_twenty_cap,
         case_examined_cap, case_no_base, case_moved_working_refused, case_edit_two_keys, case_edit_tilde_null,
         case_edit_page_path_set, case_edit_page_path_same, case_edit_no_page_path_key, case_edit_refused_content,
         case_edit_changed_while_reading, case_edit_changed_after_write, case_edit_undo_blocked, case_edit_undo_failed,
         case_edit_undo_failed_over_another_writer, case_edit_undo_failed_unreadable,
         case_edit_noop,
         case_edit_not_a_repository, case_edit_undo, case_bad_args,
         case_own_moves_open_draft_branch, case_own_moves_real_move, case_own_moves_no_merge_base,
         case_own_moves_merge_base_unreadable, case_own_moves_unchanged_without_flag, case_own_moves_bad_args,
         case_base_merge_commit, case_base_squash_branch_deleted, case_base_own_draft_not_moved,
         case_base_reset_on_branch_not_moved, case_base_criss_cross_every_merge_base, case_base_shallow_unknown,
         case_base_orphan_unknown, case_base_fork_backlog_unreadable,
         case_local_base_unpushed_move, case_local_base_diverged, case_local_base_behind_not_read,
         case_local_base_holds_working_branch, case_local_base_same_draft_on_origin, case_local_base_head_on_it,
         case_local_base_shallow_unknown, case_ref_named_as_a_base,
         case_edit_from_refused, case_edit_from_ok, case_edit_walkthrough_unset, case_edit_walkthrough_other,
         case_edit_walkthrough_same, case_edit_no_walkthrough_key, case_edit_block_sets, case_edit_block_refused,
         case_edit_no_blocked_by_key, case_edit_record_noop, case_edit_new_flags_bad_args,
         case_export_whole_tree, case_export_links_not_followed, case_export_submodule_skipped,
         case_export_name_out_of_class, case_export_ignore_files_renamed, case_export_large_file_skipped,
         case_export_over_cap, case_export_commit_absent, case_export_paths_at_ref, case_export_path_states,
         case_export_out_refused, case_export_bare_repo_refused, case_export_bad_args, case_export_no_filter_run,
         case_export_timeout, case_export_name_collision, case_export_renamed_in_any_case,
         case_export_parent_ignore_files, case_export_blob_absent,
         case_walk_ec_example_in_shape, case_walk_ec_result_example, case_walk_block_result_in,
         case_walk_unknown_outcome_out, case_walk_observed_on_confirmed_out, case_walk_step_opener_out,
         case_walk_step_number_out, case_walk_action_out, case_walk_top_key_out, case_walk_block_scalar_out,
         case_walk_too_large_out, case_walk_stamp_states, case_walk_stamp_writes_and_clears, case_walk_stamp_replaces,
         case_walk_record_escapes, case_walk_record_markup_is_text, case_walk_record_replaces_block_result,
         case_walk_record_multiline_refused, case_walk_record_missing_observed_refused,
         case_walk_record_note_on_confirmed_refused, case_walk_record_step_absent, case_walk_new_canonical,
         case_walk_new_from_refused, case_walk_append_after_last, case_walk_append_no_steps,
         case_walk_symlink_refused, case_walk_bad_args, case_walk_changed_while_reading,
         case_walk_changed_after_write, case_walk_counts, case_id_class_matches_walkthrough_flag,
         case_id_class_bad_args, case_walk_stamp_page_bounded, case_walk_flow_duplicate_key_out,
         case_walk_too_large_and_overflow, case_walk_whitespace_is_no_text, case_constants_assigned_once,
         case_export_blob_line_pinned, case_capture_export_line_pinned, case_walk_many_keys_read_in_time,
         case_walk_shape_paragraph_pinned,
         case_slot_comment_pinned, case_states_definition_pinned,
         case_visibility_marker_pinned,
         case_shape_paragraph_pinned, case_marker_phrase_pinned,
         case_record_new_written, case_record_append_differs_escaped, case_record_not_done_digest,
         case_record_digest_vectors, case_record_answer_rules, case_record_shape_refuses_captures_stamp,
         case_record_form_reasons, case_record_roles, case_record_covers, case_record_after_drops,
         case_record_crlf_in_form, case_record_symlink_refused, case_record_new_exists, case_record_append_absent,
         case_record_bad_args, case_record_ec_example_in_shape, case_record_form_paragraph_pinned,
         case_walk_unchanged_without_record,
         case_walk_new_captures, case_walk_new_captures_refused, case_walk_check_image_outside_class,
         case_walk_check_no_image_unchanged, case_walk_new_from_record, case_walk_new_record_step_refused,
         case_walk_new_record_absent, case_walk_new_record_out_of_form, case_walk_new_unchanged_without_new_keys,
         case_walk_ec_captured_example_in_shape, case_walk_capture_keys_pinned, case_capture_image_path_pinned,
         case_image_save_writes, case_image_save_refuses_existing, case_image_save_refuses_moved_folder,
         case_image_save_hash_mismatch, case_image_save_link_fallback,
         case_capture_reader_draft_held, case_capture_reader_check_held, case_capture_reader_text_class,
         case_notes_draft_shape, case_notes_change_line, case_image_content_sniffed,
         case_capture_reader_slices_merged, case_capture_reader_none_handed, case_capture_return_notes_held,
         case_align_wizard, case_align_tie_break_left_latest, case_align_fixed_choice,
         case_align_normalisation_and_expect, case_align_digest_pairs, case_align_left_record,
         case_align_record_step_left, case_align_nothing_pairs, case_align_prints_no_text, case_align_bad_args,
         case_moved_records_base_and_refs, case_moved_records_ahead_false, case_moved_records_merged_ref_left_out,
         case_moved_records_unkept_ref_seen, case_moved_records_any_object, case_moved_records_one_ls_tree_per_ref,
         case_moved_records_unreadable_base, case_moved_records_bad_args, case_moved_without_records_unchanged)


def selftest():
    # The script's own git drops every GIT_ variable, so the user's global git configuration is kept from it by
    # pointing HOME and XDG_CONFIG_HOME at each case's empty directory; the fixtures' git sets GIT_CONFIG_NOSYSTEM too.
    saved = {k: os.environ.get(k) for k in ("HOME", "XDG_CONFIG_HOME")}
    failed = []
    try:
        for fn in CASES:
            name = fn.__name__[len("case_"):]
            with tempfile.TemporaryDirectory() as tmp:
                tmp = os.path.realpath(tmp)
                os.environ["HOME"] = os.environ["XDG_CONFIG_HOME"] = tmp
                try:
                    fn(tmp)
                    print("ok   " + name)
                except Exception as e:  # any exception is that case failing, and it is named
                    failed.append(name)
                    print("FAIL %s: %s: %s" % (name, type(e).__name__, e))
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    if failed:
        print("selftest: FAIL, %d of %d cases, the first %s" % (len(failed), len(CASES), failed[0]))
        return 1
    print("selftest: %d passed" % len(CASES))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
