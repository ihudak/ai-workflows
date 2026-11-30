#!/usr/bin/env python3
"""evidence-check.py -- checks that every place an evidence entry cites is there, before /prd-ground writes it.

  evidence-check.py check     (one part of the manifest, one JSON object, on standard input)
  evidence-check.py --selftest

check: reads one part of the manifest, at most 65,536 bytes --

  {"repos":    [{"commit": "<40 or 64 hex>", "path": "<the clone's absolute path>"}, ...],
   "design":   "<the folder's design/ directory, absolute>",       (where a [DG#n] is listed)
   "findings": [{"id": "[CG#n]" | "[DG#n]",
                 "commit": "<40 or 64 hex>",       (every [CG#n]; a [DG#n] of class 4 only)
                 "frame_set": "<its frame set's directory name>",   (every [DG#n]; never a [CG#n])
                 "whole": true,                    (the list is the block's whole evidence; omitted: some of it)
                 "evidence": [{"path": "<as the block writes it>", "lines": [<1-based numbers>]}, ...]}, ...]}

-- and checks each evidence entry that names a path, by three tests, none of which reads a note:

  - a [CG#n]'s path, and a class-4 [DG#n]'s path its frame set does not hold, names a regular file at the
    finding's commit, in a clone a repos entry pins at that commit (git ls-tree at the commit, never the
    working tree); two clones pinned at one commit -- a fork and its upstream -- are both taken, and the first
    that git can read answers, a clone on which a git call has not answered in time being one it cannot read for
    the rest of the part;
  - a [DG#n]'s path names a regular file in its frame set, design/<frame_set>/<path>;
  - an entry carrying lines cites no line past its file's last: a file holds one line per newline, and one more
    where it does not end in one, so an empty file holds none.

A path is one from the root it lies under, read after any leading "./": a non-empty printable value (UTF-8, no
control character, no U+2028 or U+2029, no bidirectional control) that does not open with "/", end with "/", or
hold an empty, "." or ".." component. It reaches git only as one argument after "--", with literal pathspecs, and
a frame set's name is held to the folder-name class of the workflows-core addressing reference, section 2, before
any path is built from it. A null path or null lines is read as none.

Prints one JSON object: {"findings": F, "entries": E, "checked": C, "listed": {...}, "misses": [...],
"unchecked": [...], "emptied": [...]}. E counts every entry listed and C those it checked, an entry with neither a
path nor lines -- a statement of what was searched -- being neither checked nor a miss; listed maps each finding's
id to the number of evidence entries the part listed for it, so the caller can tell an entry it left out of the
part from one that passed.

A miss is {"finding", "entry" (its position in the finding's evidence, from 1), "path", "lines" (where the entry
has them and they are line numbers), "why", "where"}, why being one of not-a-path (lines with no path beside them,
or a path that is not one from the root), bad-lines (lines that are not a non-empty list of 1-based numbers),
absent, not-a-file (a directory, or anything else that is not a regular file, a link and a submodule aside),
past-end (with "last_line", the file's line count, and, where the file has some of the cited lines, "within",
those lines in the order cited), and where one of commit, frame-set and frame-set+commit (a class-4 path neither
holds), omitted on not-a-path and bad-lines.

An entry is unchecked -- {"finding", "entry", "path", "why"} -- where it cannot be checked: the entry is no object
of path and lines, or holds another key; its finding holds a key the manifest does not define, a whole that is
not true or false, a commit that is not 40 or 64 lowercase hex or none on a [CG#n], a frame_set on a [CG#n], none
in the folder-name class on a [DG#n], or a [DG#n] in a manifest naming no absolute design; no repos entry pins the
finding's commit, or none pinning it names a clone git can read and that holds it -- the why telling a path that
is not absolute, a directory that is no work tree, one git refuses as another user's and one that lacks the commit
apart; git cannot run, does not answer in time -- GIT_TIMEOUT, 30 seconds a call -- or has stopped answering in
time on that clone earlier in the part, or fails to list or read the path; the part has run past RUN_BUDGET, 480
seconds, before it reached the entry; the path is a symbolic link or a submodule at the commit, or lies inside or
beyond one; its lines are cited and the file is a Git LFS pointer, or passes through a filter at checkout, at the
commit; the frame set is no directory, is a symbolic link, cannot be read, or the path is or passes through a link
in it; or reading the place it cites failed. The why is fixed text naming which.

emptied names each finding marked whole every entry of which that cites a place -- every entry but a statement of
what was searched -- missed, a past-end entry with lines within its file not counting as missed. No output names a
local path or a value the check refused: a miss or an unchecked entry carries "path" only where its path is one from
the root, as the manifest gave it, and "lines" only where they are line numbers; a refusal names no value from the
manifest but a finding's id.

It refuses the manifest (exit 3), and checks nothing, only where it cannot read its structure: it is not UTF-8, not one JSON
object naming each key once, or nested too deep to read; it holds a key it does not define; repos or findings is not
a list; a repos entry is not an object of exactly commit and path; or a finding is not an object holding one [CG#n]
or [DG#n] id no other finding holds and an evidence list. Every other value it reads per entry, as above: a repos
entry whose commit is not hex pins nothing.

Exit 0: it ran, within RUN_BUDGET and the git calls under way when it ran out, so the caller can give the call a
timeout of ten minutes. Exit 3: it refused the manifest -- the caller's own input, which it can rebuild and send once
more.
Exit 4: the part is above 65,536 bytes, the most one part may hold; nothing was checked, and the caller splits it.
Exit 2: it could not run. Nothing is written, ever; the cause is one line on stderr, naming no path. Python standard
library only.
"""

import argparse
import contextlib
import errno
import io
import itertools
import json
import os
import re
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata

ID_RE = re.compile(r"\[(CG|DG)#[1-9][0-9]*\]")
OID_RE = re.compile(r"[0-9a-f]{40}([0-9a-f]{24})?")
FILE_MODES = (b"100644", b"100755", b"100664")
LINK_MODE, GITLINK_MODE = b"120000", b"160000"
LFS_POINTER = b"version https://git-lfs.github.com/spec/"
BIDI = set("؜‎‏‪‫‬‭‮⁦⁧⁨⁩")
GIT_SET = {"GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0", "GIT_NO_LAZY_FETCH": "1", "LC_ALL": "C"}
GIT_TIMEOUT = 30
RUN_BUDGET = 480
GIT_USAGE = 129
PART_BYTES = 65536
TOP_KEYS = {"repos", "design", "findings"}
FINDING_KEYS = {"id", "commit", "frame_set", "whole", "evidence"}
ENTRY_KEYS = {"path", "lines"}

# The fixed <why> of an unchecked entry; none carries a value from the manifest.
WHY_ENTRY_FORM = "the entry is not an object of path and lines"
WHY_ENTRY_KEY = "the entry holds a key the manifest does not define"
WHY_FINDING_KEY = "the finding holds a key the manifest does not define"
WHY_WHOLE = "the finding's whole is not true or false"
WHY_FINDING_COMMIT = "the finding's commit is missing or is not 40 or 64 lowercase hex"
WHY_CG_FRAME_SET = "the code finding names a frame set"
WHY_FRAME_SET_NAME = "the design finding names no frame set in the folder-name class"
WHY_NO_DESIGN = "the manifest names no design folder by an absolute path"
WHY_NO_REPO = "no repository of the run is pinned at the finding's commit"
WHY_CLONE_PATH = "the clone pinned at the finding's commit is not named by an absolute path"
WHY_NOT_CLONE = "the clone pinned at the finding's commit is no git work tree"
WHY_DUBIOUS = "git refuses to read the clone pinned at the finding's commit, which another user owns"
WHY_NO_COMMIT = "the clone does not hold the finding's commit"
WHY_NO_GIT = "git could not run"
WHY_GIT_SLOW = "git did not answer in time"
WHY_CLONE_STALLED = "git stopped answering in time on the clone pinned at the finding's commit, which this check asks no more"
WHY_BUDGET = "the check ran out of the time one part may take before it reached this entry"
WHY_UNREADABLE = "the check could not read the place this entry cites"
WHY_GIT_FAILED = "git could not list or read the file at the commit"
WHY_LINK = "the path is a symbolic link at the commit, which this check does not follow"
WHY_THROUGH_LINK = "the path passes through a symbolic link at the commit, which this check does not follow"
WHY_SUBMODULE = "the path is a submodule at the commit, whose files this check does not read"
WHY_IN_SUBMODULE = "the path lies inside a submodule at the commit, whose files this check does not read"
WHY_LFS = "the file is a Git LFS pointer at the commit, which does not hold its lines"
WHY_FILTERED = "the file passes through a filter at checkout, so its lines at the commit may not be the ones a reader sees"
WHY_NO_SET = "the frame set is no directory"
WHY_SET_LINK = "the frame set is a symbolic link, which this check does not follow"
WHY_SET_UNREADABLE = "the frame set could not be read"
WHY_FRAME_LINK = "the path is a symbolic link in its frame set, which this check does not follow"
WHY_FRAME_THROUGH_LINK = "the path passes through a symbolic link in its frame set, which this check does not follow"

GIT = "git"
_DEADLINE = None  # when the part's time runs out, on time.monotonic()'s clock; None outside check()


class Refused(Exception):
    """The manifest's structure is not one the check can read; main() prints the message and exits 3."""


class Unchecked(Exception):
    """An entry cannot be checked, for a reason outside its own path and lines; carries the entry's fixed why."""


def parse_manifest(text):
    """The manifest on standard input: one JSON object, each key of every object once."""
    def pairs(items):
        seen = {}
        for key, value in items:
            if key in seen:
                raise Refused("the manifest names one key twice in one object")
            seen[key] = value
        return seen

    try:
        return json.loads(text, object_pairs_hook=pairs)
    except RecursionError:
        raise Refused("the manifest nests too deeply to read")
    except ValueError as e:
        raise Refused("the manifest on standard input is not JSON: %s" % e)


def frame_set_name_ok(name):
    """workflows-core addressing section 2's class of a folder's name, as /prd-ground's frame-set program tests it."""
    return (isinstance(name, str) and name != "" and ".." not in name and (name[0] == "_" or name[0].isalnum())
            and all(c.isalnum() or c in "._@+-" or unicodedata.category(c).startswith("M") for c in name))


def _rooted(path):
    """The path with any leading "./" taken off: "./src/a.py" names src/a.py."""
    while path.startswith("./"):
        path = path[2:]
    return path


def path_ok(path):
    """A path from the root it lies under, read after any leading "./", and a printable value."""
    if not isinstance(path, str):
        return False
    path = _rooted(path)
    if not path or path.startswith("/") or path.endswith("/"):
        return False
    if any(unicodedata.category(c) == "Cc" or c in "  " or c in BIDI for c in path):
        return False
    try:
        path.encode("utf-8")
    except UnicodeError:
        return False
    return all(part not in ("", ".", "..") for part in path.split("/"))


def lines_ok(lines):
    return (isinstance(lines, list) and lines != []
            and all(isinstance(n, int) and not isinstance(n, bool) and n >= 1 for n in lines))


def _validate(manifest):
    """The manifest's structure, refused where it cannot be read; every other value is read per entry."""
    if not isinstance(manifest, dict):
        raise Refused("the manifest is not one JSON object of repos, design and findings")
    if set(manifest) - TOP_KEYS:
        raise Refused("the manifest holds a key it does not define")
    for key in ("repos", "findings"):
        if not isinstance(manifest.get(key), list):
            raise Refused("the manifest's %s is not a list" % key)
    for n, repo in enumerate(manifest["repos"], 1):
        if not isinstance(repo, dict) or set(repo) != {"commit", "path"}:
            raise Refused("repos entry %d is not an object of exactly commit and path" % n)
    seen = set()
    for n, f in enumerate(manifest["findings"], 1):
        if not isinstance(f, dict) or not isinstance(f.get("id"), str) or not ID_RE.fullmatch(f["id"]):
            raise Refused("findings entry %d is no object with an id that is one [CG#n] or [DG#n]" % n)
        if f["id"] in seen:
            raise Refused("%s is listed twice" % f["id"])
        seen.add(f["id"])
        if not isinstance(f.get("evidence"), list):
            raise Refused("%s's evidence is not a list" % f["id"])


def _finding_problem(f, design):
    """The fixed why every entry of the finding is unchecked for, or None where its own fields can be read."""
    if set(f) - FINDING_KEYS:
        return WHY_FINDING_KEY
    if "whole" in f and not isinstance(f["whole"], bool):
        return WHY_WHOLE
    if "commit" in f and (not isinstance(f["commit"], str) or not OID_RE.fullmatch(f["commit"])):
        return WHY_FINDING_COMMIT
    if f["id"].startswith("[CG"):
        if "commit" not in f:
            return WHY_FINDING_COMMIT
        if "frame_set" in f:
            return WHY_CG_FRAME_SET
        return None
    if not frame_set_name_ok(f.get("frame_set")):
        return WHY_FRAME_SET_NAME
    if not isinstance(design, str) or not os.path.isabs(design) or "\0" in design:
        return WHY_NO_DESIGN
    return None


def _git_env():
    """The environment the script was given, less every GIT_ variable -- so a stray GIT_DIR or GIT_WORK_TREE never
    points git away from the clone -- plus GIT_SET, which forbids a prompt, an optional lock and a lazy fetch, and
    holds git's messages to one locale."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_SET)
    return env


def _limit():
    """(seconds, whether the part's budget set them) one git call may take: GIT_TIMEOUT, or what is left of the
    part's RUN_BUDGET where that is less; Unchecked where nothing is left."""
    if _DEADLINE is None:
        return GIT_TIMEOUT, False
    left = _DEADLINE - time.monotonic()
    if left <= 0:
        raise Unchecked(WHY_BUDGET)
    return (left, True) if left < GIT_TIMEOUT else (GIT_TIMEOUT, False)


def _git_run(clone, *args):
    """`git -C <clone> <args>`, an argument list and no shell, its exit, stdout and stderr; Unchecked where git
    cannot start or does not answer in time. Its stderr is never printed: it can echo a path."""
    limit, budget = _limit()
    try:
        return subprocess.run([GIT, "-c", "safe.bareRepository=explicit", "--literal-pathspecs", "-C", clone]
                              + list(args), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, env=_git_env(), timeout=limit)
    except OSError:
        raise Unchecked(WHY_NO_GIT)
    except subprocess.TimeoutExpired:
        raise Unchecked(WHY_BUDGET if budget else WHY_GIT_SLOW)


def _git(clone, *args):
    """git's stdout; Unchecked on a non-zero exit too."""
    r = _git_run(clone, *args)
    if r.returncode != 0:
        raise Unchecked(WHY_GIT_FAILED)
    return r.stdout


def _count_lines(chunks):
    """The line count of the bytes `chunks` yields: one per newline, one more where the last byte is not one."""
    count, last = 0, b""
    for chunk in chunks:
        if chunk:
            count += chunk.count(b"\n")
            last = chunk[-1:]
    return count + (1 if last and last != b"\n" else 0)


def _kill(p):
    """Kills the process and anything it started in its session."""
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except (AttributeError, OSError):
        with contextlib.suppress(OSError):
            p.kill()


def _blob_read(clone, oid):
    """(line count, is a Git LFS pointer) of the blob `oid`, read by its id with no filter and streamed, the whole
    read -- not only the wait after it -- bounded as every git call is (_limit); Unchecked where git cannot read it."""
    limit, budget = _limit()
    try:
        p = subprocess.Popen([GIT, "-c", "safe.bareRepository=explicit", "-C", clone, "cat-file", "blob", oid],
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             env=_git_env(), start_new_session=True)
    except OSError:
        raise Unchecked(WHY_NO_GIT)
    fired = threading.Event()

    def expire():
        fired.set()
        _kill(p)

    timer = threading.Timer(limit, expire)
    timer.daemon = True
    timer.start()
    try:
        with p:
            chunks = iter(lambda: p.stdout.read(1 << 20), b"")
            first = next(chunks, b"")
            count = _count_lines(itertools.chain([first], chunks))
            p.wait()
    finally:
        timer.cancel()
    if fired.is_set():
        raise Unchecked(WHY_BUDGET if budget else WHY_GIT_SLOW)
    if p.returncode != 0:
        raise Unchecked(WHY_GIT_FAILED)
    return count, first.startswith(LFS_POINTER)


class Clone:
    """One clone at one commit: whether git can read it there, and each path's (mode, type, oid), each blob's lines
    and each path's filter attribute, read once."""

    def __init__(self, path, commit):
        self.path, self.commit, self.why = path, commit, None
        self.tree, self.blobs, self.filters = {}, {}, {}
        if not isinstance(path, str) or not os.path.isabs(path) or "\0" in path:
            self.why = WHY_CLONE_PATH
            return
        if not os.path.isdir(path) or not os.path.lexists(os.path.join(path, ".git")):
            self.why = WHY_NOT_CLONE
            return
        try:
            r = _git_run(path, "rev-parse", "--git-dir")
            if r.returncode != 0:
                self.why = WHY_DUBIOUS if b"dubious ownership" in r.stderr else WHY_NOT_CLONE
                return
            if _git_run(path, "cat-file", "-e", commit + "^{commit}").returncode != 0:
                self.why = WHY_NO_COMMIT
        except Unchecked as e:
            self.why = str(e)

    def entry(self, path):
        """(mode, type, oid) of the path at the commit, or None where the commit holds nothing there: one ls-tree call
        per path, never several paths to one call, whose pathspecs interact -- a file under a directory one names
        lists the file in place of the directory. Unchecked where git cannot list it."""
        if path not in self.tree:
            out = _git(self.path, "ls-tree", "-z", "--full-tree", self.commit, "--", path)
            self.tree[path] = None
            for item in out.split(b"\0"):
                head, tab, name = item.partition(b"\t")
                fields = head.split()
                if tab and len(fields) == 3 and name.decode("utf-8", "surrogateescape") == path:
                    self.tree[path] = (fields[0], fields[1], fields[2].decode("ascii", "replace"))
        return self.tree[path]

    def filtered(self, path):
        """Whether the path's filter attribute is set at the commit: `check-attr --source`, or, on a git older than
        2.40 that refuses it, `check-attr --cached`, the index, which on a clone clean at its pin holds the commit's."""
        if path not in self.filters:
            r = _git_run(self.path, "check-attr", "-z", "--source=" + self.commit, "filter", "--", path)
            if r.returncode == GIT_USAGE:
                r = _git_run(self.path, "check-attr", "-z", "--cached", "filter", "--", path)
            if r.returncode != 0:
                raise Unchecked(WHY_GIT_FAILED)
            fields = r.stdout.split(b"\0")
            self.filters[path] = len(fields) >= 3 and fields[2] not in (b"unspecified", b"unset", b"")
        return self.filters[path]

    def _absent(self, path):
        """Why a path the commit lists nothing at is not there: absent, or Unchecked where a component before it is a
        symbolic link or a submodule, whose files git does not list."""
        parts = path.split("/")
        for n in range(1, len(parts)):
            found = self.entry("/".join(parts[:n]))
            if found is None:
                break
            if found[0] == LINK_MODE:
                raise Unchecked(WHY_THROUGH_LINK)
            if found[0] == GITLINK_MODE:
                raise Unchecked(WHY_IN_SUBMODULE)
            if found[1] != b"tree":
                break
        return "absent", None

    def test(self, path, lines):
        """(why, last_line) of a path at the commit: why None where it holds, absent, not-a-file or past-end;
        Unchecked where it cannot be told."""
        found = self.entry(path)
        if found is None:
            return self._absent(path)
        mode, kind, oid = found
        if mode == LINK_MODE:
            raise Unchecked(WHY_LINK)
        if mode == GITLINK_MODE:
            raise Unchecked(WHY_SUBMODULE)
        if kind != b"blob" or mode not in FILE_MODES:
            return "not-a-file", None
        if lines is None:
            return None, None
        if oid not in self.blobs:
            self.blobs[oid] = _blob_read(self.path, oid)
        last, pointer = self.blobs[oid]
        if pointer:
            raise Unchecked(WHY_LFS)
        if self.filtered(path):
            raise Unchecked(WHY_FILTERED)
        return ("past-end", last) if max(lines) > last else (None, last)


def _clones(repos):
    """Each commit's clones, in the order the repos list names them, one per clone: a repos entry whose commit is
    not 40 or 64 lowercase hex pins nothing."""
    by_commit, seen = {}, set()
    for repo in repos:
        commit, path = repo["commit"], repo["path"]
        if not isinstance(commit, str) or not OID_RE.fullmatch(commit):
            continue
        key = (path if isinstance(path, str) else repr(path), commit)
        if key not in seen:
            seen.add(key)
            by_commit.setdefault(commit, []).append(Clone(path, commit))
    return by_commit


def _clone_for(clones, commit):
    """The first clone pinned at the commit that git can read there; Unchecked, with the first one's why, where none."""
    pinned = clones.get(commit, [])
    for clone in pinned:
        if clone.why is None:
            return clone
    raise Unchecked(pinned[0].why if pinned else WHY_NO_REPO)


def _at_commit(clones, commit, path, lines):
    """(why, last_line) of a path at the commit, in the first clone that git can read there. A clone on which a git
    call does not answer in time is one git cannot read for the rest of the part, so a stalled git costs one
    timeout, never one an entry."""
    clone = _clone_for(clones, commit)
    try:
        return clone.test(path, lines)
    except Unchecked as e:
        if str(e) == WHY_GIT_SLOW:
            clone.why = WHY_CLONE_STALLED
        raise


def _set_problem(set_dir):
    """Why a frame set cannot be read, or None."""
    try:
        st = os.lstat(set_dir)
    except OSError as e:
        return WHY_NO_SET if e.errno in (errno.ENOENT, errno.ENOTDIR) else WHY_SET_UNREADABLE
    if stat.S_ISLNK(st.st_mode):
        return WHY_SET_LINK
    return None if stat.S_ISDIR(st.st_mode) else WHY_NO_SET


def _frame_test(set_dir, path, lines):
    """(why, last_line) of a path in a frame set: absent, not-a-file or past-end, each component tested with lstat
    so no symbolic link is followed -- one met is Unchecked -- and the file opened without following one or waiting
    on a FIFO."""
    here = set_dir
    parts = path.split("/")
    for n, part in enumerate(parts):
        here = os.path.join(here, part)
        last_part = n == len(parts) - 1
        try:
            st = os.lstat(here)
        except OSError as e:
            if e.errno in (errno.ENOENT, errno.ENOTDIR):
                return "absent", None
            raise Unchecked(WHY_SET_UNREADABLE)
        if stat.S_ISLNK(st.st_mode):
            raise Unchecked(WHY_FRAME_LINK if last_part else WHY_FRAME_THROUGH_LINK)
        if not last_part and not stat.S_ISDIR(st.st_mode):
            return ("absent", None) if stat.S_ISREG(st.st_mode) else ("not-a-file", None)
        if last_part and not stat.S_ISREG(st.st_mode):
            return "not-a-file", None
    if lines is None:
        return None, None
    try:
        fd = os.open(here, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    except OSError:
        raise Unchecked(WHY_SET_UNREADABLE)
    with os.fdopen(fd, "rb") as fh:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            return "not-a-file", None
        last = _count_lines(iter(lambda: fh.read(1 << 20), b""))
    return ("past-end", last) if max(lines) > last else (None, last)


def _test(f, rel, lines, design, clones):
    """(why, last_line, where) of one entry whose path and lines are well formed; Unchecked where it cannot be told."""
    if "frame_set" not in f:
        why, last = _at_commit(clones, f["commit"], rel, lines)
        return why, last, "commit"
    set_dir = os.path.join(design, f["frame_set"])
    problem = _set_problem(set_dir)
    if problem:
        raise Unchecked(problem)
    behind_link = None
    try:
        why, last = _frame_test(set_dir, rel, lines)
    except Unchecked as e:
        if str(e) != WHY_FRAME_THROUGH_LINK or "commit" not in f:
            raise
        behind_link, why, last = e, "absent", None
    if why != "absent" or "commit" not in f:
        return why, last, "frame-set"
    why, last = _at_commit(clones, f["commit"], rel, lines)
    if why != "absent":
        return why, last, "commit"
    if behind_link is not None:
        raise behind_link
    return why, last, "frame-set+commit"


def check(manifest):
    """Checks every entry of the manifest within RUN_BUDGET seconds; raises Refused, checking nothing, where it cannot
    read its structure."""
    global _DEADLINE
    _validate(manifest)
    _DEADLINE = time.monotonic() + RUN_BUDGET
    try:
        return _check(manifest)
    finally:
        _DEADLINE = None


def _check(manifest):
    design = manifest.get("design")
    clones = _clones(manifest["repos"])
    result = {"findings": len(manifest["findings"]), "entries": 0, "checked": 0, "listed": {}, "misses": [],
              "unchecked": [], "emptied": []}
    for f in manifest["findings"]:
        fid, missed, cited = f["id"], 0, 0
        result["listed"][fid] = len(f["evidence"])
        problem = _finding_problem(f, design)
        for k, entry in enumerate(f["evidence"], 1):
            result["entries"] += 1
            if not isinstance(entry, dict):
                cited += 1
                result["unchecked"].append({"finding": fid, "entry": k, "why": WHY_ENTRY_FORM})
                continue
            path, lines = entry.get("path"), entry.get("lines")
            shown = {"path": path} if path_ok(path) else {}
            if set(entry) - ENTRY_KEYS:
                cited += 1
                result["unchecked"].append(dict({"finding": fid, "entry": k}, **shown, why=WHY_ENTRY_KEY))
                continue
            if path is None and lines is None:
                continue
            cited += 1
            if problem:
                result["unchecked"].append(dict({"finding": fid, "entry": k}, **shown, why=problem))
                continue
            miss = dict({"finding": fid, "entry": k}, **shown)
            if lines is not None and lines_ok(lines):
                miss["lines"] = lines
            if not shown:
                why, last, where = "not-a-path", None, None
            elif lines is not None and not lines_ok(lines):
                why, last, where = "bad-lines", None, None
            else:
                try:
                    if time.monotonic() >= _DEADLINE:
                        raise Unchecked(WHY_BUDGET)
                    why, last, where = _test(f, _rooted(path), lines, design, clones)
                except Unchecked as e:
                    result["unchecked"].append(dict({"finding": fid, "entry": k}, **shown, why=str(e)))
                    continue
                except (OSError, ValueError):
                    result["unchecked"].append(dict({"finding": fid, "entry": k}, **shown, why=WHY_UNREADABLE))
                    continue
            result["checked"] += 1
            if why is not None:
                within = []
                miss["why"] = why
                if where is not None:
                    miss["where"] = where
                if why == "past-end":
                    miss["last_line"] = last
                    within = [n for n in lines if n <= last]
                    if within:
                        miss["within"] = within
                if not within:
                    missed += 1
                result["misses"].append(miss)
        if f.get("whole") is True and cited and missed == cited:
            result["emptied"].append(fid)
    return result


# ---- self-test ----

SELFTEST_GIT_ENV = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0"}


def _run_git(cwd, *args):
    env = dict(os.environ)
    env.update(SELFTEST_GIT_ENV)
    return subprocess.run(["git", "-c", "user.name=selftest", "-c", "user.email=selftest@example.invalid",
                           "-c", "init.defaultBranch=main", "-c", "commit.gpgsign=false", *args],
                          cwd=cwd, check=True, capture_output=True, env=env).stdout.decode().strip()


def _put(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data if isinstance(data, bytes) else data.encode("utf-8"))


def _lines_text(n, last_newline=True):
    body = "".join("line %d\n" % i for i in range(1, n + 1))
    return body if last_newline else body[:-1]


def _repo(tmp, files, name="code"):
    """A clone holding `files` ({path: text}) in one commit; returns (its path, the commit)."""
    path = os.path.join(tmp, name)
    os.makedirs(path)
    _run_git(path, "init", "-q")
    for rel, text in files.items():
        _put(os.path.join(path, rel), text)
    _run_git(path, "add", "-A")
    _run_git(path, "commit", "-q", "-m", "one")
    return path, _run_git(path, "rev-parse", "HEAD")


def _design(tmp, sets):
    """A design/ folder holding each frame set ({set: {path: bytes}}); returns its path."""
    design = os.path.join(tmp, "folder", "design")
    os.makedirs(design)
    for name, files in sets.items():
        os.makedirs(os.path.join(design, name))
        for rel, data in files.items():
            _put(os.path.join(design, name, rel), data)
    return design


def _manifest(repos=(), design=None, findings=()):
    m = {"repos": [{"commit": c, "path": p} for p, c in repos], "findings": list(findings)}
    if design is not None:
        m["design"] = design
    return m


def _cg(fid, commit, *entries, whole=True):
    f = {"id": fid, "commit": commit, "evidence": list(entries)}
    if whole:
        f["whole"] = True
    return f


def _dg(fid, frame_set, *entries, commit=None, whole=True):
    f = {"id": fid, "frame_set": frame_set, "evidence": list(entries)}
    if commit:
        f["commit"] = commit
    if whole:
        f["whole"] = True
    return f


def _e(path=None, lines=None):
    e = {}
    if path is not None:
        e["path"] = path
    if lines is not None:
        e["lines"] = lines
    return e


def _misses(result):
    return {(m["finding"], m["entry"]): m for m in result["misses"]}


def _unchecked(result):
    return {(u["finding"], u["entry"]): u for u in result["unchecked"]}


def case_a_cited_line_within_its_file_is_no_miss(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(10), "src/b.py": _lines_text(3, last_newline=False)})
    got = check(_manifest(repos=[(path, sha)], findings=[
        _cg("[CG#1]", sha, _e("src/a.py", [1, 10]), _e("src/b.py", [3]), _e("src/a.py"), _e())]))
    assert got["misses"] == [] and got["unchecked"] == [] and got["emptied"] == [], got
    assert got["findings"] == 1 and got["entries"] == 4 and got["checked"] == 3, got


def case_a_line_past_its_files_last_line_is_a_miss(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(10), "src/b.py": _lines_text(3, last_newline=False),
                            "src/empty.py": ""})
    got = check(_manifest(repos=[(path, sha)], findings=[
        _cg("[CG#1]", sha, _e("src/a.py", [9, 11]), _e("src/b.py", [4]), _e("src/empty.py", [1]),
            _e("src/a.py", [2]))]))
    m = _misses(got)
    assert set(m) == {("[CG#1]", 1), ("[CG#1]", 2), ("[CG#1]", 3)}, got
    assert m[("[CG#1]", 1)]["why"] == "past-end" and m[("[CG#1]", 1)]["last_line"] == 10, m
    assert m[("[CG#1]", 1)]["lines"] == [9, 11] and m[("[CG#1]", 1)]["path"] == "src/a.py", m
    assert m[("[CG#1]", 2)]["last_line"] == 3 and m[("[CG#1]", 3)]["last_line"] == 0, m
    assert all(x["where"] == "commit" for x in got["misses"]), got
    assert got["checked"] == 4 and got["emptied"] == [], got


def case_lines_are_counted_at_the_commit_never_in_the_working_tree(tmp):
    path, old = _repo(tmp, {"src/a.py": _lines_text(10)})
    _put(os.path.join(path, "src/a.py"), _lines_text(30))
    _put(os.path.join(path, "src/new.py"), _lines_text(5))
    _run_git(path, "add", "-A")
    _run_git(path, "commit", "-q", "-m", "two")
    _put(os.path.join(path, "src/a.py"), _lines_text(50))  # uncommitted, longer still
    got = check(_manifest(repos=[(path, old)], findings=[
        _cg("[CG#1]", old, _e("src/a.py", [20]), _e("src/new.py", [1]), _e("src/a.py", [10]))]))
    m = _misses(got)
    assert set(m) == {("[CG#1]", 1), ("[CG#1]", 2)}, got
    assert m[("[CG#1]", 1)]["why"] == "past-end" and m[("[CG#1]", 1)]["last_line"] == 10, m
    assert m[("[CG#1]", 2)]["why"] == "absent", m


def case_a_path_its_commit_does_not_hold_is_a_miss(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(3)})
    got = check(_manifest(repos=[(path, sha)], findings=[
        _cg("[CG#1]", sha, _e("src/gone.py", [1]), _e("src/gone.py"), _e("src/a.py/inner", [1]))]))
    m = _misses(got)
    assert set(m) == {("[CG#1]", 1), ("[CG#1]", 2), ("[CG#1]", 3)}, got
    assert all(x["why"] == "absent" and x["where"] == "commit" for x in got["misses"]), got


def case_a_directory_is_no_file(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(3), "pkg/mod/x.py": _lines_text(2)})
    got = check(_manifest(repos=[(path, sha)], findings=[
        _cg("[CG#1]", sha, _e("src", [1]), _e("pkg/mod"), _e("src/a.py", [3]))]))
    m = _misses(got)
    assert set(m) == {("[CG#1]", 1), ("[CG#1]", 2)}, got
    assert all(x["why"] == "not-a-file" for x in got["misses"]), got


def case_a_link_a_submodule_or_a_filtered_file_is_unchecked_with_a_true_reason(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(3), "pkg/x.py": _lines_text(1),
                            "data/big.csv": "version https://git-lfs.github.com/spec/v1\noid sha256:%s\nsize 9\n" % ("0" * 64),
                            "enc/secret.txt": _lines_text(2), ".gitattributes": "enc/* filter=crypt\n"})
    os.symlink("a.py", os.path.join(path, "src", "link.py"))
    os.symlink("src", os.path.join(path, "srclink"))
    _run_git(path, "add", "-A")
    _run_git(path, "update-index", "--add", "--cacheinfo", "160000,%s,vendor/sub" % sha)  # a submodule's gitlink
    _run_git(path, "commit", "-q", "-m", "two")
    sha = _run_git(path, "rev-parse", "HEAD")
    got = check(_manifest(repos=[(path, sha)], findings=[_cg("[CG#1]", sha,
        _e("src/link.py", [1]), _e("src/link.py"), _e("srclink/a.py", [1]), _e("vendor/sub"),
        _e("vendor/sub/lib/x.c", [1]), _e("data/big.csv", [120]), _e("data/big.csv"),
        _e("enc/secret.txt", [9]), _e("enc/secret.txt"), _e("pkg", [1]), _e("src/a.py", [4]))]))
    m, u = _misses(got), _unchecked(got)
    assert set(u) == {("[CG#1]", i) for i in (1, 2, 3, 4, 5, 6, 8)}, got
    assert u[("[CG#1]", 1)]["why"] == WHY_LINK and u[("[CG#1]", 2)]["why"] == WHY_LINK, u
    assert u[("[CG#1]", 3)]["why"] == WHY_THROUGH_LINK, u
    assert u[("[CG#1]", 4)]["why"] == WHY_SUBMODULE and u[("[CG#1]", 5)]["why"] == WHY_IN_SUBMODULE, u
    assert u[("[CG#1]", 6)]["why"] == WHY_LFS and u[("[CG#1]", 8)]["why"] == WHY_FILTERED, u
    assert set(m) == {("[CG#1]", 10), ("[CG#1]", 11)}, got
    assert m[("[CG#1]", 10)]["why"] == "not-a-file" and m[("[CG#1]", 11)]["why"] == "past-end", m
    assert got["emptied"] == [] and got["checked"] == 4, got
    # a git with no `check-attr --source` (before 2.40) reads the attributes from the index instead
    old_git = _fake_git(tmp, "old-git", 'for a; do case "$a" in --source|--source=*) exit 129;; esac; done\n'
                                        'exec git "$@"\n')
    with _swapped(GIT=old_git):
        got = check(_manifest(repos=[(path, sha)], findings=[_cg("[CG#1]", sha, _e("enc/secret.txt", [9]))]))
    assert _unchecked(got)[("[CG#1]", 1)]["why"] == WHY_FILTERED, got


def case_a_link_in_a_frame_set_is_unchecked_and_a_class_4_path_behind_one_is_looked_up_at_its_commit(tmp):
    cpath, csha = _repo(tmp, {"src/a.py": _lines_text(2)})
    design = _design(tmp, {"web": {"index.md": "# f\n", "a.png": b"x", "dir/b.png": b"y"}})
    os.symlink(os.path.join(design, "web"), os.path.join(design, "weblink"))
    os.symlink("dir", os.path.join(design, "web", "dirlink"))
    os.symlink(os.path.join(design, "web"), os.path.join(design, "web", "src"))
    got = check(_manifest(repos=[(cpath, csha)], design=design, findings=[
        _dg("[DG#1]", "weblink", _e("a.png")),
        _dg("[DG#2]", "web", _e("dirlink/b.png"), _e("dirlink")),
        _dg("[DG#3]", "web", _e("src/a.py", [2]), _e("src/none.py", [1]), commit=csha)]))
    u = _unchecked(got)
    assert u[("[DG#1]", 1)]["why"] == WHY_SET_LINK, got
    assert u[("[DG#2]", 1)]["why"] == WHY_FRAME_THROUGH_LINK and u[("[DG#2]", 2)]["why"] == WHY_FRAME_LINK, got
    assert ("[DG#3]", 1) not in u and ("[DG#3]", 1) not in _misses(got), got
    assert u[("[DG#3]", 2)]["why"] == WHY_FRAME_THROUGH_LINK and got["misses"] == [], got


def case_a_leading_dot_slash_is_read_as_the_path_after_it(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(3)})
    got = check(_manifest(repos=[(path, sha)], findings=[_cg("[CG#1]", sha,
        _e("./src/a.py", [3]), _e("././src/a.py"), _e("./src/a.py", [4]), _e("./", [1]), _e(".//src/a.py"))]))
    m = _misses(got)
    assert set(m) == {("[CG#1]", 3), ("[CG#1]", 4), ("[CG#1]", 5)}, got
    assert m[("[CG#1]", 3)]["why"] == "past-end" and m[("[CG#1]", 3)]["path"] == "./src/a.py", m
    assert m[("[CG#1]", 4)]["why"] == "not-a-path" and m[("[CG#1]", 5)]["why"] == "not-a-path", m


def case_a_path_that_is_not_one_from_the_root_is_a_miss_and_reaches_git_as_data(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(3), "-n": _lines_text(2), ":(glob)x": _lines_text(1),
                            "sp ace/$(x)`y`.py": _lines_text(4)})
    bad = ["/etc/passwd", "../x", "src/../src/a.py", "src/./a.py", "src//a.py", "src/", "", "src/\x07a.py",
           "src/a‮.py", "src/a.py\n"]
    got = check(_manifest(repos=[(path, sha)], findings=[
        _cg("[CG#1]", sha, *[_e(p, [1]) for p in bad]),
        _cg("[CG#2]", sha, _e("-n", [2]), _e(":(glob)x", [1]), _e("sp ace/$(x)`y`.py", [4]), _e(":(glob)*"),
            _e("src/*.py"))]))
    m = _misses(got)
    assert {k for k in m if k[0] == "[CG#1]"} == {("[CG#1]", i) for i in range(1, len(bad) + 1)}, got
    assert all(m[("[CG#1]", i)]["why"] == "not-a-path" for i in range(1, len(bad) + 1)), m
    assert {k for k in m if k[0] == "[CG#2]"} == {("[CG#2]", 4), ("[CG#2]", 5)}, got
    assert m[("[CG#2]", 4)]["why"] == "absent" and m[("[CG#2]", 5)]["why"] == "absent", m


def case_a_frame_path_its_frame_set_holds_is_no_miss_and_any_other_is(tmp):
    design = _design(tmp, {"web": {"index.md": "# frames\n", "login.png": b"\x89PNG\r\n", "flow/step.svg":
                                   _lines_text(4).encode()},
                           "mobile": {"index.md": "# frames\n", "home.png": b"\x89PNG"}})
    os.symlink(os.path.join(design, "mobile", "home.png"), os.path.join(design, "web", "home.png"))
    got = check(_manifest(design=design, findings=[
        _dg("[DG#1]", "web", _e("login.png"), _e("flow/step.svg", [4]), _e("flow/step.svg", [5]),
            _e("home.png"), _e("../mobile/home.png"), _e("missing.png"), _e("flow"), _e("src/a.py", [1]))]))
    m = _misses(got)
    assert set(m) == {("[DG#1]", i) for i in (3, 5, 6, 7, 8)}, got
    assert m[("[DG#1]", 3)]["why"] == "past-end" and m[("[DG#1]", 3)]["last_line"] == 4, m
    assert _unchecked(got) == {("[DG#1]", 4): {"finding": "[DG#1]", "entry": 4, "path": "home.png",
                                               "why": WHY_FRAME_LINK}}, got
    assert m[("[DG#1]", 5)]["why"] == "not-a-path", m
    assert m[("[DG#1]", 6)]["why"] == "absent" and m[("[DG#1]", 7)]["why"] == "not-a-file", m
    assert m[("[DG#1]", 8)]["why"] == "absent", m
    assert all(x["where"] == "frame-set" for x in got["misses"] if x["why"] != "not-a-path"), got
    assert got["checked"] == 7, got


def case_a_class_4_finding_checks_a_path_its_frame_set_lacks_at_its_commit(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(6)})
    design = _design(tmp, {"web": {"index.md": "# frames\n", "login.png": b"\x89PNG"}})
    got = check(_manifest(repos=[(path, sha)], design=design, findings=[
        _dg("[DG#2]", "web", _e("login.png"), _e("src/a.py", [6]), _e("src/a.py", [7]), _e("src/none.py"),
            commit=sha)]))
    m = _misses(got)
    assert set(m) == {("[DG#2]", 3), ("[DG#2]", 4)}, got
    assert m[("[DG#2]", 3)]["why"] == "past-end" and m[("[DG#2]", 3)]["where"] == "commit", m
    assert m[("[DG#2]", 4)]["why"] == "absent" and m[("[DG#2]", 4)]["where"] == "frame-set+commit", m


def case_lines_that_are_not_line_numbers_are_a_miss(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(6)})
    got = check(_manifest(repos=[(path, sha)], findings=[
        _cg("[CG#1]", sha, _e("src/a.py", [0]), _e("src/a.py", ["4-5"]), _e("src/a.py", [True]),
            _e("src/a.py", []), _e("src/a.py", 3), _e(lines=[2]), _e("src/a.py", [2]))]))
    m = _misses(got)
    assert set(m) == {("[CG#1]", i) for i in range(1, 7)}, got
    assert all(m[("[CG#1]", i)]["why"] == "bad-lines" for i in range(1, 6)), m
    assert m[("[CG#1]", 6)]["why"] == "not-a-path", m


def case_a_whole_block_every_entry_of_which_misses_is_emptied(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(2)})
    got = check(_manifest(repos=[(path, sha)], findings=[
        _cg("[CG#1]", sha, _e("src/a.py", [3]), _e("src/b.py")),
        _cg("[CG#2]", sha, _e("src/a.py", [3]), _e()),
        _cg("[CG#3]", sha, _e("src/a.py", [3]), whole=False),
        _cg("[CG#4]", sha, _e("src/a.py", [3]), _e("src/a.py", [2])),
        _cg("[CG#5]", sha),
        _cg("[CG#6]", sha, _e(), _e()),
        _cg("[CG#7]", sha, "src/a.py:9", _e("src/a.py", [3])),
        _cg("[CG#8]", sha, {"path": "src/a.py", "lines": [9], "note": "x"}, _e("src/a.py", [3])),
        _cg("[CG#9]", sha, _e("src/a.py", [2, 3]))]))
    # a statement of what was searched cites no place, so a block of statements and misses is emptied all the same;
    # an entry written as it stands, unchecked, or one whose cited lines the file partly has, keeps it from being so
    assert got["emptied"] == ["[CG#1]", "[CG#2]"], got
    assert len(got["misses"]) == 8, got


def case_a_source_it_cannot_read_leaves_its_entries_unchecked(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(2)})
    other = os.path.join(tmp, "not-a-clone")
    os.makedirs(other)
    absent_commit = "0" * 40
    design = _design(tmp, {"web": {"index.md": "# frames\n"}})
    got = check(_manifest(repos=[(path, sha), (other, "a" * 40), (path, absent_commit)], design=design, findings=[
        _cg("[CG#1]", "a" * 40, _e("src/a.py", [1])),
        _cg("[CG#2]", absent_commit, _e("src/a.py", [1])),
        _cg("[CG#3]", "b" * 40, _e("src/a.py", [1])),
        _dg("[DG#1]", "gone", _e("x.png")),
        _cg("[CG#4]", sha, _e("src/a.py", [3]))]))
    u = _unchecked(got)
    assert set(u) == {("[CG#1]", 1), ("[CG#2]", 1), ("[CG#3]", 1), ("[DG#1]", 1)}, got
    assert set(_misses(got)) == {("[CG#4]", 1)} and got["emptied"] == ["[CG#4]"], got
    assert all(isinstance(x["why"], str) and x["why"] for x in got["unchecked"]), got
    assert tmp not in json.dumps(got), "named a local path"


def case_a_git_that_cannot_run_leaves_the_code_entries_unchecked(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(2)})
    design = _design(tmp, {"web": {"index.md": "# frames\n", "a.png": b"x"}})
    real = globals()["GIT"]
    globals()["GIT"] = os.path.join(tmp, "no-such-git")
    try:
        got = check(_manifest(repos=[(path, sha)], design=design, findings=[
            _cg("[CG#1]", sha, _e("src/a.py", [1])), _dg("[DG#1]", "web", _e("a.png"), _e("b.png"))]))
    finally:
        globals()["GIT"] = real
    assert set(_unchecked(got)) == {("[CG#1]", 1)}, got
    assert set(_misses(got)) == {("[DG#1]", 2)}, got


def case_refuses_only_a_manifest_whose_structure_it_cannot_read(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(2)})
    good = _cg("[CG#1]", sha, _e("src/a.py", [1]))
    for manifest, want in (
        ([], "JSON object"),
        ({"repos": []}, "findings"),
        ({"findings": []}, "repos"),
        (_manifest(repos=[(path, sha)], findings=[dict(good, id="CG#1")]), "id"),
        (_manifest(repos=[(path, sha)], findings=["[CG#1]"]), "id"),
        (_manifest(repos=[(path, sha)], findings=[good, good]), "twice"),
        ({"repos": [{"commit": sha}], "findings": []}, "repos entry"),
        ({"repos": ["%s %s" % (path, sha)], "findings": []}, "repos entry"),
        (_manifest(repos=[(path, sha)], findings=[dict(good, evidence="src/a.py")]), "evidence"),
        (dict(_manifest(repos=[(path, sha)], findings=[good]), extra=1), "key"),
    ):
        try:
            check(manifest)
        except Refused as e:
            assert want in str(e), "refusal %r does not say %r" % (str(e), want)
            assert tmp not in str(e), "named a local path"
        else:
            raise AssertionError("not refused: %s" % json.dumps(manifest))
    for text in ("not json", "", '{"repos": [], "findings": [], "repos": []}', "[" * 200000 + "]" * 200000):
        try:
            parse_manifest(text)
        except Refused:
            pass
        else:
            raise AssertionError("parse_manifest took %r" % text[:40])


def case_a_malformed_value_is_a_result_for_its_own_entries_never_a_refusal(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(2)})
    design = _design(tmp, {"web": {"index.md": "# frames\n", "a.png": b"x"}})
    got = check(_manifest(repos=[(path, sha), ("relative/clone", "c" * 40), (path, "abc")], design=design,
                          findings=[
        _cg("[CG#1]", sha, {"path": None, "lines": [1]}, {"path": None}, {"path": 3, "lines": [1]}, "src/a.py:1",
            {"path": "src/a.py", "line": [1]}, _e("src/a.py", [9]), {"path": "src/a.py", "lines": None}),
        dict(_cg("[CG#2]", sha, _e("src/a.py", [1])), note="x"),
        dict(_cg("[CG#3]", sha, _e("src/a.py", [1])), whole="yes"),
        {"id": "[CG#4]", "evidence": [_e("src/a.py", [1])]},
        _cg("[CG#5]", "HEAD", _e("src/a.py", [1])),
        dict(_cg("[CG#6]", sha, _e("src/a.py", [1])), frame_set="web"),
        {"id": "[DG#1]", "evidence": [_e("a.png")]},
        _dg("[DG#2]", "../web", _e("a.png")),
        _cg("[CG#7]", "c" * 40, _e("src/a.py", [1])),
        _cg("[CG#8]", "d" * 40, _e("src/a.py", [1])),
        _cg("[CG#9]", sha, _e("src/a.py", [3]))]))
    m, u = _misses(got), _unchecked(got)
    assert set(m) == {("[CG#1]", 1), ("[CG#1]", 3), ("[CG#1]", 6), ("[CG#9]", 1)}, got
    assert m[("[CG#1]", 1)]["why"] == "not-a-path" and m[("[CG#1]", 3)]["why"] == "not-a-path", m
    assert m[("[CG#1]", 6)]["why"] == "past-end", m
    assert set(u) == {("[CG#1]", 4), ("[CG#1]", 5), ("[CG#2]", 1), ("[CG#3]", 1), ("[CG#4]", 1), ("[CG#5]", 1),
                      ("[CG#6]", 1), ("[DG#1]", 1), ("[DG#2]", 1), ("[CG#7]", 1), ("[CG#8]", 1)}, got
    assert u[("[CG#1]", 4)]["why"] == WHY_ENTRY_FORM and u[("[CG#1]", 5)]["why"] == WHY_ENTRY_KEY, u
    assert u[("[CG#2]", 1)]["why"] == WHY_FINDING_KEY and u[("[CG#3]", 1)]["why"] == WHY_WHOLE, u
    assert u[("[CG#4]", 1)]["why"] == WHY_FINDING_COMMIT and u[("[CG#5]", 1)]["why"] == WHY_FINDING_COMMIT, u
    assert u[("[CG#6]", 1)]["why"] == WHY_CG_FRAME_SET, u
    assert u[("[DG#1]", 1)]["why"] == WHY_FRAME_SET_NAME and u[("[DG#2]", 1)]["why"] == WHY_FRAME_SET_NAME, u
    assert u[("[CG#7]", 1)]["why"] == WHY_CLONE_PATH and u[("[CG#8]", 1)]["why"] == WHY_NO_REPO, u
    assert got["emptied"] == ["[CG#9]"] and got["entries"] == 17 and got["checked"] == 5, got
    assert tmp not in json.dumps(got), "named a local path"
    for d in (None, "relative/design", 3):
        m = _manifest(findings=[_dg("[DG#1]", "web", _e("a.png"))])
        if d is not None:
            m["design"] = d
        assert _unchecked(check(m))[("[DG#1]", 1)]["why"] == WHY_NO_DESIGN, d


def case_two_clones_at_one_commit_are_both_taken_and_a_readable_one_answers(tmp):
    upstream, sha = _repo(tmp, {"a.py": _lines_text(2)}, name="upstream")
    fork = os.path.join(tmp, "fork")
    _run_git(tmp, "clone", "-q", upstream, fork)
    broken = os.path.join(tmp, "broken")
    os.makedirs(broken)
    got = check(_manifest(repos=[(broken, sha), (upstream, sha), (fork, sha), (fork, sha)], findings=[
        _cg("[CG#1]", sha, _e("a.py", [2]), _e("a.py", [3]))]))
    assert got["unchecked"] == [] and set(_misses(got)) == {("[CG#1]", 2)}, got
    got = check(_manifest(repos=[(broken, sha)], findings=[_cg("[CG#1]", sha, _e("a.py", [2]))]))
    assert _unchecked(got)[("[CG#1]", 1)]["why"] == WHY_NOT_CLONE, got


def case_a_refused_path_is_never_printed(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(3)})
    local = os.path.join(tmp, "code", "src", "a.py")
    got = check(_manifest(repos=[(path, sha)], findings=[_cg("[CG#1]", sha,
        _e(local, [1]), _e("src/a‮.py", [1]), _e("src/a.py\n", [1]), {"path": 7, "lines": [1]},
        {"path": local, "lines": [1], "note": "x"}, local)]))
    assert len(got["misses"]) == 4 and len(got["unchecked"]) == 2, got
    assert all("path" not in x for x in got["misses"] + got["unchecked"]), got
    assert tmp not in json.dumps(got) and "‮" not in json.dumps(got, ensure_ascii=False), got


def case_a_clone_git_refuses_is_told_apart_from_one_missing_the_commit(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(2)})
    refusing = _fake_git(tmp, "refusing-git",
                         "echo \"fatal: detected dubious ownership in repository at '$PWD'\" >&2\nexit 128\n")
    with _swapped(GIT=refusing):
        got = check(_manifest(repos=[(path, sha)], findings=[_cg("[CG#1]", sha, _e("src/a.py", [1]))]))
    assert _unchecked(got)[("[CG#1]", 1)]["why"] == WHY_DUBIOUS, got
    got = check(_manifest(repos=[(path, "e" * 40)], findings=[_cg("[CG#1]", "e" * 40, _e("src/a.py", [1]))]))
    assert _unchecked(got)[("[CG#1]", 1)]["why"] == WHY_NO_COMMIT, got
    not_a_repo = os.path.join(tmp, "not-a-repo")
    os.makedirs(os.path.join(not_a_repo, ".git"))
    got = check(_manifest(repos=[(not_a_repo, sha)], findings=[_cg("[CG#1]", sha, _e("src/a.py", [1]))]))
    assert _unchecked(got)[("[CG#1]", 1)]["why"] == WHY_NOT_CLONE, got


def case_a_blob_read_that_hangs_is_bounded(tmp):
    hang = _fake_git(tmp, "hang-git", "exec sleep 60\n")
    start = time.monotonic()
    with _swapped(GIT=hang, GIT_TIMEOUT=1):
        try:
            _blob_read(tmp, "0" * 40)
        except Unchecked as e:
            assert str(e) == WHY_GIT_SLOW, e
        else:
            raise AssertionError("a hung read returned")
    assert time.monotonic() - start < 15, "the read was not bounded"


def case_a_refused_lines_value_or_key_is_never_printed(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(3)})
    local = os.path.join(tmp, "code", "secret")
    got = check(_manifest(repos=[(path, sha)], findings=[_cg("[CG#1]", sha,
        {"path": "src/a.py", "lines": local}, {"path": "src/a.py", "lines": ["1‮2"]}, {"lines": local},
        {"path": local, "lines": [2]}, {"lines": [1, 2]})]))
    m = _misses(got)
    assert [m[("[CG#1]", i)]["why"] for i in range(1, 6)] == ["bad-lines", "bad-lines", "not-a-path", "not-a-path",
                                                               "not-a-path"], got
    assert m[("[CG#1]", 1)]["path"] == "src/a.py" and "lines" not in m[("[CG#1]", 1)], m
    assert "lines" not in m[("[CG#1]", 2)] and "lines" not in m[("[CG#1]", 3)], m
    assert m[("[CG#1]", 4)]["lines"] == [2] and m[("[CG#1]", 5)]["lines"] == [1, 2], m
    text = json.dumps(got, ensure_ascii=False)
    assert tmp not in text and "‮" not in text, text
    for stdin in ('{"repos": [], "findings": [], %s: 1}' % json.dumps(local),
                  '{"repos": [], "findings": [{"id": "[CG#1]", "evidence": [], %s: 1, %s: 2}]}' % (
                      json.dumps(local), json.dumps(local))):
        code, out, err = _main_with(["check"], stdin)
        assert code == 3 and not out and err.count("\n") == 1 and tmp not in err, (code, err)


def case_a_design_folder_holding_a_nul_leaves_only_its_own_entries_unchecked(tmp):
    design = _design(tmp, {"web": {"a.png": b"x"}})
    cpath, csha = _repo(tmp, {"src/a.py": _lines_text(2)})
    m = _manifest(repos=[(cpath, csha)], design=design + "\0", findings=[
        _dg("[DG#1]", "web", _e("a.png")), _cg("[CG#1]", csha, _e("src/a.py", [9]))])
    code, out, err = _main_with(["check"], json.dumps(m))
    assert code == 0 and not err, (code, err)
    got = json.loads(out)
    assert _unchecked(got)[("[DG#1]", 1)]["why"] == WHY_NO_DESIGN, got
    assert set(_misses(got)) == {("[CG#1]", 1)}, got
    # a place that raises on being read is that entry's result, never the part's
    def raises(*args):
        raise OSError(errno.EIO, "read failed")
    with _swapped(_frame_test=raises):
        got = check(_manifest(repos=[(cpath, csha)], design=design, findings=[
            _dg("[DG#1]", "web", _e("a.png")), _cg("[CG#1]", csha, _e("src/a.py", [9]))]))
    assert _unchecked(got)[("[DG#1]", 1)]["why"] == WHY_UNREADABLE and set(_misses(got)) == {("[CG#1]", 1)}, got


def case_a_clone_that_stops_answering_is_asked_no_more(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(2)})
    hang = _fake_git(tmp, "hang-ls-tree", 'for a; do case "$a" in ls-tree) exec sleep 30;; esac; done\n'
                                          'exec git "$@"\n')
    start = time.monotonic()
    with _swapped(GIT=hang, GIT_TIMEOUT=1):
        got = check(_manifest(repos=[(path, sha)], findings=[
            _cg("[CG#1]", sha, *[_e("src/f%d.py" % i, [1]) for i in range(6)]),
            _cg("[CG#2]", sha, _e("src/a.py", [1]))]))
    assert time.monotonic() - start < 5, "each entry waited out its own timeout"
    u = _unchecked(got)
    assert u[("[CG#1]", 1)]["why"] == WHY_GIT_SLOW, got
    assert all(u[("[CG#1]", i)]["why"] == WHY_CLONE_STALLED for i in range(2, 7)), got
    assert u[("[CG#2]", 1)]["why"] == WHY_CLONE_STALLED and got["misses"] == [], got
    # a second clone pinned at the commit answers for the entries the stalled one cannot
    fork = os.path.join(tmp, "fork")
    _run_git(tmp, "clone", "-q", path, fork)
    real = _fake_git(tmp, "hang-first", 'case "$*" in *"%s"*ls-tree*) exec sleep 30;; esac\nexec git "$@"\n' % path)
    with _swapped(GIT=real, GIT_TIMEOUT=1):
        got = check(_manifest(repos=[(path, sha), (fork, sha)], findings=[
            _cg("[CG#1]", sha, _e("src/a.py", [1]), _e("src/a.py", [3]))]))
    assert _unchecked(got)[("[CG#1]", 1)]["why"] == WHY_GIT_SLOW, got
    assert set(_misses(got)) == {("[CG#1]", 2)}, got


def case_a_part_stops_checking_at_its_time_budget(tmp):
    path, sha = _repo(tmp, {"src/f%d.py" % i: _lines_text(2) for i in range(8)})
    slow = _fake_git(tmp, "slow-ls-tree", 'for a; do case "$a" in ls-tree) sleep 0.5;; esac; done\nexec git "$@"\n')
    design = _design(tmp, {"web": {"a.png": b"x"}})
    start = time.monotonic()
    with _swapped(GIT=slow, GIT_TIMEOUT=5, RUN_BUDGET=2):
        got = check(_manifest(repos=[(path, sha)], design=design, findings=[
            _cg("[CG#1]", sha, *[_e("src/f%d.py" % i, [1]) for i in range(8)]), _dg("[DG#1]", "web", _e("a.png"))]))
    assert time.monotonic() - start < 5, "the part ran past its budget"
    u = _unchecked(got)
    assert ("[CG#1]", 1) not in u and ("[CG#1]", 8) in u and ("[DG#1]", 1) in u, got
    assert {x["why"] for x in got["unchecked"]} == {WHY_BUDGET}, got


def case_lines_past_the_end_beside_lines_within_say_which_are_within(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(98), "src/b.py": _lines_text(5)})
    got = check(_manifest(repos=[(path, sha)], findings=[
        _cg("[CG#1]", sha, _e("src/a.py", [10, 11, 300]), _e("src/b.py", [2])),
        _cg("[CG#2]", sha, _e("src/a.py", [99, 300])),
        _cg("[CG#3]", sha, _e("src/a.py", [300, 11]))]))
    m = _misses(got)
    assert m[("[CG#1]", 1)]["why"] == "past-end" and m[("[CG#1]", 1)]["within"] == [10, 11], m
    assert m[("[CG#1]", 1)]["lines"] == [10, 11, 300] and m[("[CG#1]", 1)]["last_line"] == 98, m
    assert "within" not in m[("[CG#2]", 1)] and m[("[CG#3]", 1)]["within"] == [11], m
    assert got["emptied"] == ["[CG#2]"], got


def case_the_result_names_how_many_entries_each_finding_listed(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(2)})
    got = check(_manifest(repos=[(path, sha)], findings=[
        _cg("[CG#1]", sha, _e("src/a.py", [1]), _e(), "x"), _cg("[CG#2]", sha), _cg("[CG#3]", "HEAD", _e("a"))]))
    assert got["listed"] == {"[CG#1]": 3, "[CG#2]": 0, "[CG#3]": 1}, got


def _fake_git(tmp, name, body):
    """An executable stand-in for git, for the states a real repository cannot be put in here."""
    path = os.path.join(tmp, name)
    with open(path, "w") as fh:
        fh.write("#!/bin/sh\n" + body)
    os.chmod(path, 0o755)
    return path


@contextlib.contextmanager
def _swapped(**values):
    """Sets module globals for the length of a case, then puts them back."""
    old = {k: globals()[k] for k in values}
    globals().update(values)
    try:
        yield
    finally:
        globals().update(old)


def _main_with(argv, stdin):
    data = stdin if isinstance(stdin, bytes) else stdin.encode("utf-8", "surrogatepass")
    out, err = io.StringIO(), io.StringIO()
    real = sys.stdin
    sys.stdin = io.TextIOWrapper(io.BytesIO(data), encoding="utf-8")
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(argv)
    finally:
        sys.stdin = real
    return code, out.getvalue(), err.getvalue()


def case_the_cli_catches_every_failure_in_one_line_and_names_no_local_path(tmp):
    for stdin in ("[" * 20000 + "]" * 20000, b"{\"repos\": [\xff]}"):
        code, out, err = _main_with(["check"], stdin)
        assert code == 3 and not out and err.count("\n") == 1 and err.startswith("evidence-check: "), (code, err[:200])
        assert "Traceback" not in err, err
    code, out, err = _main_with(["check"], "[" * 200000 + "]" * 200000)
    assert code == 4 and not out and err.count("\n") == 1, (code, err[:200])

    def fails(manifest):
        raise ValueError(tmp)

    with _swapped(check=fails):
        code, out, err = _main_with(["check"], json.dumps(_manifest()))
    assert code == 2 and not out and err.count("\n") == 1 and tmp not in err, (code, err)


def case_a_part_above_its_byte_cap_is_refused_with_exit_4(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(2)})
    findings = [_cg("[CG#%d]" % n, sha, _e("src/a.py", [1])) for n in range(1, 1000)]
    text = json.dumps(_manifest(repos=[(path, sha)], findings=findings))
    assert len(text.encode()) > PART_BYTES, len(text)
    code, out, err = _main_with(["check"], text)
    assert code == 4 and not out and err.count("\n") == 1 and tmp not in err, (code, err)
    code, out, err = _main_with(["check"], json.dumps(_manifest(repos=[(path, sha)], findings=findings[:100])))
    assert code == 0 and json.loads(out)["checked"] == 100, (code, err)


def case_the_cli_prints_one_json_object_and_refuses_with_exit_3(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(2)})
    manifest = _manifest(repos=[(path, sha)], findings=[_cg("[CG#1]", sha, _e("src/a.py", [1]), _e("src/a.py", [9]))])
    code, out, err = _main_with(["check"], json.dumps(manifest))
    assert code == 0 and not err, (code, out, err)
    got = json.loads(out)
    assert [(x["finding"], x["entry"], x["why"]) for x in got["misses"]] == [("[CG#1]", 2, "past-end")], got
    assert tmp not in out, "printed a local path"
    for stdin in ("not json", "[]", json.dumps({"repos": [], "findings": [{"id": "x"}]})):
        code, out, err = _main_with(["check"], stdin)
        assert code == 3 and not out and err.startswith("evidence-check: "), (stdin, code, out, err)
        assert tmp not in err, "printed a local path"


def selftest():
    cases = sorted((name, fn) for name, fn in globals().items() if name.startswith("case_"))
    failed = 0
    for name, fn in cases:
        with tempfile.TemporaryDirectory() as tmp:
            try:
                fn(os.path.realpath(tmp))
                print("ok   " + name)
            except Exception as e:  # any exception is that case failing, and it is named
                failed += 1
                print("FAIL %s: %s: %s" % (name, type(e).__name__, e))
    print("selftest: %d/%d passed" % (len(cases) - failed, len(cases)))
    return 1 if failed else 0


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    parser = argparse.ArgumentParser(prog="evidence-check.py", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check")
    parser.parse_args(argv)
    try:
        stream = getattr(sys.stdin, "buffer", sys.stdin)
        data = stream.read(PART_BYTES + 1)
        if isinstance(data, str):
            data = data.encode("utf-8", "surrogatepass")
        if len(data) > PART_BYTES:
            print("evidence-check: the part is above %d bytes, the most one part may hold; split it" % PART_BYTES,
                  file=sys.stderr)
            return 4
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            raise Refused("the manifest on standard input is not UTF-8")
        print(json.dumps(check(parse_manifest(text))))
    except Refused as e:
        print("evidence-check: %s" % e, file=sys.stderr)
        return 3
    except Exception as e:  # anything else is the script failing, said in one line that names no path
        print("evidence-check: could not run: %s" % type(e).__name__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
