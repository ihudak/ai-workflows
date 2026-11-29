#!/usr/bin/env python3
"""evidence-check.py -- checks that every place an evidence entry cites is there, before /prd-ground writes it.

  evidence-check.py check     (the manifest, one JSON object, on standard input)
  evidence-check.py --selftest

check: reads the manifest --

  {"repos":    [{"commit": "<40 or 64 hex>", "path": "<the clone's absolute path>"}, ...],
   "design":   "<the folder's design/ directory, absolute>",       (required where a [DG#n] is listed)
   "findings": [{"id": "[CG#n]" | "[DG#n]",
                 "commit": "<40 or 64 hex>",       (every [CG#n]; a [DG#n] of class 4 only)
                 "frame_set": "<its frame set's directory name>",   (every [DG#n]; never a [CG#n])
                 "whole": true,                    (the list is the block's whole evidence; omitted: some of it)
                 "evidence": [{"path": "<as the block writes it>", "lines": [<1-based numbers>]}, ...]}, ...]}

-- and checks each evidence entry that names a path, by three tests, none of which reads a note:

  - a [CG#n]'s path, and a class-4 [DG#n]'s path its frame set does not hold, names a regular file at the
    finding's commit, in the clone the repos entry for that commit names (git ls-tree at the commit, never the
    working tree, and never through a link);
  - a [DG#n]'s path names a regular file in its frame set, design/<frame_set>/<path>, reached through no
    symbolic link;
  - an entry carrying lines cites no line past its file's last: a file holds one line per newline, and one more
    where it does not end in one, so an empty file holds none.

A path is one from the root it lies under: a non-empty printable value (UTF-8, no control character, no U+2028
or U+2029, no bidirectional control) that does not open with "/", end with "/", or hold an empty, "." or ".."
component. It reaches git only as one argument after "--", with literal pathspecs, and a frame set's name is held
to the folder-name class of the workflows-core addressing reference, section 2, before any path is built from it.

Prints one JSON object: {"findings": F, "entries": E, "checked": C, "misses": [...], "unchecked": [...],
"emptied": [...]}. E counts every entry listed and C those it checked, an entry with neither a path nor lines -- a statement
of what was searched -- being neither checked nor a miss. A miss is {"finding", "entry" (its position in the finding's evidence, from 1), "path", "lines" (where the
entry has them), "why", "where"}, why being one of not-a-path (no path beside its lines, or not a path
from the root), bad-lines (lines that are not a non-empty list of 1-based numbers), absent, not-a-file, past-end (with "last_line", the file's line count)
and where one of commit, frame-set and frame-set+commit (a class-4 path neither holds), omitted on not-a-path and
bad-lines. An entry is unchecked -- {"finding", "entry", "path", "why"} -- where its source cannot be read: no
repos entry names the finding's commit, the clone is no git work tree or does not hold the commit, git cannot
run, does not answer in time or fails to list or read the path there, or the frame set is no directory; the why
is fixed text naming which. emptied names each finding marked whole whose
entries all missed. No output names a local path: a miss names the evidence path as the manifest gave it.

It refuses, and checks nothing, where the manifest is not one JSON object naming each key once, holds a key or
an entry key it does not define, or a value of the wrong kind: a repos entry whose commit is not 40 or 64
lowercase hex or whose path is not absolute, a commit two repos entries name, an id that is not one [CG#n] or
[DG#n] or that two findings hold, a [CG#n] with no commit or with a frame_set, a [DG#n] with no frame_set or one
outside the class, a [DG#n] listed with no design or a design that is not absolute, a path that is not a string.

Exit 0: it ran. Exit 3: it refused the manifest -- the caller's own input, which it can rebuild and send once
more. Exit 2: it could not run. Nothing is written, ever; the cause is one line on stderr. Python standard
library only.
"""

import argparse
import contextlib
import io
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import unicodedata

ID_RE = re.compile(r"\[(CG|DG)#[1-9][0-9]*\]")
OID_RE = re.compile(r"[0-9a-f]{40}([0-9a-f]{24})?")
FILE_MODES = (b"100644", b"100755", b"100664")
BIDI = set("؜‎‏‪‫‬‭‮⁦⁧⁨⁩")
GIT_SET = {"GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0", "GIT_NO_LAZY_FETCH": "1"}
GIT_TIMEOUT = 120
TOP_KEYS = {"repos", "design", "findings"}
FINDING_KEYS = {"id", "commit", "frame_set", "whole", "evidence"}
ENTRY_KEYS = {"path", "lines"}

# The fixed <why> of an unchecked entry; none carries a value from the manifest.
WHY_NO_REPO = "no repository of the run is pinned at the finding's commit"
WHY_NOT_CLONE = "the clone pinned at the finding's commit is no git work tree"
WHY_NO_COMMIT = "the clone does not hold the finding's commit"
WHY_NO_GIT = "git could not run"
WHY_GIT_SLOW = "git did not answer in time"
WHY_GIT_FAILED = "git could not list or read the file at the commit"
WHY_NO_SET = "the frame set is no directory"

GIT = "git"


class Refused(Exception):
    """The manifest is not one the check can read; main() prints the message and exits 3."""


class GitFailed(Exception):
    """One git call failed for a reason outside the entry; carries the entry's fixed why."""


def parse_manifest(text):
    """The manifest on standard input: one JSON object, each key of every object once."""
    def pairs(items):
        seen = {}
        for key, value in items:
            if key in seen:
                raise Refused("the manifest names the key %s twice in one object" % json.dumps(key))
            seen[key] = value
        return seen

    try:
        return json.loads(text, object_pairs_hook=pairs)
    except ValueError as e:
        raise Refused("the manifest on standard input is not JSON: %s" % e)


def frame_set_name_ok(name):
    """workflows-core addressing section 2's class of a folder's name, as /prd-ground's frame-set program tests it."""
    return (isinstance(name, str) and name != "" and ".." not in name and (name[0] == "_" or name[0].isalnum())
            and all(c.isalnum() or c in "._@+-" or unicodedata.category(c).startswith("M") for c in name))


def path_ok(path):
    """A path from the root it lies under, and a printable value."""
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
    if not isinstance(manifest, dict):
        raise Refused("the manifest is not one JSON object of repos, design and findings")
    extra = sorted(set(manifest) - TOP_KEYS)
    if extra:
        raise Refused("the manifest holds the key %s, which it does not define" % json.dumps(extra[0]))
    for key in ("repos", "findings"):
        if not isinstance(manifest.get(key), list):
            raise Refused("the manifest's %s is not a list" % key)
    repos = {}
    for n, repo in enumerate(manifest["repos"], 1):
        if not isinstance(repo, dict) or set(repo) != {"commit", "path"}:
            raise Refused("repos entry %d is not an object of exactly commit and path" % n)
        commit, path = repo["commit"], repo["path"]
        if not isinstance(commit, str) or not OID_RE.fullmatch(commit):
            raise Refused("repos entry %d's commit is not 40 or 64 lowercase hex" % n)
        if not isinstance(path, str) or not os.path.isabs(path):
            raise Refused("repos entry %d's path is not absolute" % n)
        if commit in repos:
            raise Refused("the commit %s is named twice in repos" % commit)
        repos[commit] = path
    design = manifest.get("design")
    if design is not None and (not isinstance(design, str) or not os.path.isabs(design)):
        raise Refused("the manifest's design is not an absolute path")
    seen = set()
    for n, f in enumerate(manifest["findings"], 1):
        if not isinstance(f, dict) or not isinstance(f.get("id"), str) or not ID_RE.fullmatch(f["id"]):
            raise Refused("findings entry %d has no id that is one [CG#n] or [DG#n]" % n)
        fid = f["id"]
        extra = sorted(set(f) - FINDING_KEYS)
        if extra:
            raise Refused("%s holds the key %s, which the manifest does not define" % (fid, json.dumps(extra[0])))
        if fid in seen:
            raise Refused("%s is listed twice" % fid)
        seen.add(fid)
        if "whole" in f and not isinstance(f["whole"], bool):
            raise Refused("%s's whole is not true or false" % fid)
        if "commit" in f and (not isinstance(f["commit"], str) or not OID_RE.fullmatch(f["commit"])):
            raise Refused("%s's commit is not 40 or 64 lowercase hex" % fid)
        if fid.startswith("[CG"):
            if "commit" not in f:
                raise Refused("%s has no commit" % fid)
            if "frame_set" in f:
                raise Refused("%s is a [CG#n] and carries a frame_set" % fid)
        else:
            if "frame_set" not in f:
                raise Refused("%s has no frame_set" % fid)
            if not frame_set_name_ok(f["frame_set"]):
                raise Refused("%s's frame_set is not a frame set's name in the folder-name class" % fid)
            if design is None:
                raise Refused("%s is a [DG#n] and the manifest names no design" % fid)
        if not isinstance(f.get("evidence"), list):
            raise Refused("%s's evidence is not a list" % fid)
        for k, entry in enumerate(f["evidence"], 1):
            if not isinstance(entry, dict):
                raise Refused("%s's evidence entry %d is not an object" % (fid, k))
            extra = sorted(set(entry) - ENTRY_KEYS)
            if extra:
                raise Refused("%s's evidence entry %d holds the key %s, which the manifest does not define"
                              % (fid, k, json.dumps(extra[0])))
            if "path" in entry and not isinstance(entry["path"], str):
                raise Refused("%s's evidence entry %d has a path that is not a string" % (fid, k))
    return repos, design


def _git_env():
    """The environment the script was given, less every GIT_ variable -- so a stray GIT_DIR or GIT_WORK_TREE never
    points git away from the clone -- plus GIT_SET, which forbids a prompt, an optional lock and a lazy fetch."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_SET)
    return env


def _git(clone, *args):
    """git's stdout for `git -C <clone> <args>`, an argument list and no shell; GitFailed on a non-zero exit, a
    git that cannot start or one that does not answer in time. Its stderr is discarded: it can echo a path."""
    try:
        r = subprocess.run([GIT, "-c", "safe.bareRepository=explicit", "--literal-pathspecs", "-C", clone] + list(args),
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           env=_git_env(), timeout=GIT_TIMEOUT)
    except OSError:
        raise GitFailed(WHY_NO_GIT)
    except subprocess.TimeoutExpired:
        raise GitFailed(WHY_GIT_SLOW)
    if r.returncode != 0:
        raise GitFailed(WHY_GIT_FAILED)
    return r.stdout


def _count_lines(chunks):
    """The line count of the bytes `chunks` yields: one per newline, one more where the last byte is not one."""
    count, last = 0, b""
    for chunk in chunks:
        if chunk:
            count += chunk.count(b"\n")
            last = chunk[-1:]
    return count + (1 if last and last != b"\n" else 0)


def _blob_lines(clone, oid):
    """The line count of the blob `oid`, read by its id with no filter, streamed; GitFailed where git cannot."""
    try:
        p = subprocess.Popen([GIT, "-c", "safe.bareRepository=explicit", "-C", clone, "cat-file", "blob", oid],
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             env=_git_env())
    except OSError:
        raise GitFailed(WHY_NO_GIT)
    with p:
        try:
            count = _count_lines(iter(lambda: p.stdout.read(1 << 20), b""))
            p.wait(timeout=GIT_TIMEOUT)
        except subprocess.TimeoutExpired:
            p.kill()
            raise GitFailed(WHY_GIT_SLOW)
    if p.returncode != 0:
        raise GitFailed(WHY_GIT_FAILED)
    return count


class Clone:
    """One clone at one commit: whether it can be read, and each path's (mode, type, oid) there, listed once."""

    def __init__(self, path, commit):
        self.path, self.commit, self.why, self.tree, self.lines = path, commit, None, {}, {}
        if not os.path.isdir(path) or not os.path.lexists(os.path.join(path, ".git")):
            self.why = WHY_NOT_CLONE
            return
        try:
            _git(path, "cat-file", "-e", commit + "^{commit}")
        except GitFailed as e:
            self.why = WHY_NO_COMMIT if str(e) == WHY_GIT_FAILED else str(e)

    def entry(self, path):
        """(mode, type, oid) of the path at the commit, or None where the commit holds nothing there: one ls-tree call
        per path, never several paths to one call, whose pathspecs interact -- a file under a directory one names
        lists the file in place of the directory. GitFailed where git cannot list it."""
        if path not in self.tree:
            out = _git(self.path, "ls-tree", "-z", "--full-tree", self.commit, "--", path)
            self.tree[path] = None
            for item in out.split(b"\0"):
                head, tab, name = item.partition(b"\t")
                fields = head.split()
                if tab and len(fields) == 3 and name.decode("utf-8", "surrogateescape") == path:
                    self.tree[path] = (fields[0], fields[1], fields[2].decode("ascii", "replace"))
        return self.tree[path]

    def test(self, path, lines):
        """(why, last_line) of a path at the commit: why None where it holds, absent, not-a-file or past-end."""
        found = self.entry(path)
        if found is None:
            return "absent", None
        mode, kind, oid = found
        if kind != b"blob" or mode not in FILE_MODES:
            return "not-a-file", None
        if lines is None:
            return None, None
        if oid not in self.lines:
            self.lines[oid] = _blob_lines(self.path, oid)
        last = self.lines[oid]
        return ("past-end", last) if max(lines) > last else (None, last)


def _frame_test(set_dir, path, lines):
    """(why, last_line) of a path in a frame set: absent, not-a-file or past-end, each component tested with lstat
    so no symbolic link is followed, and the file opened without following one or waiting on a FIFO."""
    here = set_dir
    parts = path.split("/")
    for n, part in enumerate(parts):
        here = os.path.join(here, part)
        try:
            st = os.lstat(here)
        except OSError:
            return "absent", None
        last_part = n == len(parts) - 1
        if not last_part and not stat.S_ISDIR(st.st_mode):
            return ("absent", None) if stat.S_ISREG(st.st_mode) else ("not-a-file", None)
        if last_part and not stat.S_ISREG(st.st_mode):
            return "not-a-file", None
    if lines is None:
        return None, None
    try:
        fd = os.open(here, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    except OSError:
        return "not-a-file", None
    with os.fdopen(fd, "rb") as fh:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            return "not-a-file", None
        last = _count_lines(iter(lambda: fh.read(1 << 20), b""))
    return ("past-end", last) if max(lines) > last else (None, last)


def check(manifest):
    """Checks every entry of the manifest; raises Refused, checking nothing, on a manifest it cannot read."""
    repos, design = _validate(manifest)
    clones = {commit: Clone(path, commit) for commit, path in repos.items()}
    result = {"findings": len(manifest["findings"]), "entries": 0, "checked": 0, "misses": [], "unchecked": [],
              "emptied": []}
    for f in manifest["findings"]:
        fid, missed, total = f["id"], 0, 0
        set_dir = os.path.join(design, f["frame_set"]) if "frame_set" in f else None
        for k, entry in enumerate(f["evidence"], 1):
            result["entries"] += 1
            path, lines = entry.get("path"), entry.get("lines")
            if path is None and lines is None:
                continue
            total += 1
            miss = {"finding": fid, "entry": k, "path": path}
            if lines is not None:
                miss["lines"] = lines
            if path is None or not path_ok(path):
                result["checked"] += 1
                missed += 1
                result["misses"].append(dict(miss, path=path, why="not-a-path"))
                continue
            if lines is not None and not lines_ok(lines):
                result["checked"] += 1
                missed += 1
                result["misses"].append(dict(miss, why="bad-lines"))
                continue
            why, last, where = None, None, None
            try:
                if set_dir is not None:
                    st = os.lstat(set_dir) if os.path.lexists(set_dir) else None
                    if st is None or not stat.S_ISDIR(st.st_mode):
                        raise GitFailed(WHY_NO_SET)
                    why, last = _frame_test(set_dir, path, lines)
                    where = "frame-set"
                    if why == "absent" and "commit" in f:
                        clone = clones.get(f["commit"])
                        if clone is None:
                            raise GitFailed(WHY_NO_REPO)
                        if clone.why is not None:
                            raise GitFailed(clone.why)
                        why, last = clone.test(path, lines)
                        where = "commit" if why != "absent" else "frame-set+commit"
                else:
                    clone = clones.get(f["commit"])
                    if clone is None:
                        raise GitFailed(WHY_NO_REPO)
                    if clone.why is not None:
                        raise GitFailed(clone.why)
                    why, last = clone.test(path, lines)
                    where = "commit"
            except GitFailed as e:
                result["unchecked"].append({"finding": fid, "entry": k, "path": path, "why": str(e)})
                continue
            result["checked"] += 1
            if why is not None:
                missed += 1
                miss.update(why=why, where=where)
                if why == "past-end":
                    miss["last_line"] = last
                result["misses"].append(miss)
        if f.get("whole") and total and missed == total and total == len(f["evidence"]):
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


def case_a_directory_a_link_or_a_submodule_is_no_file(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(3), "pkg/mod/x.py": _lines_text(2)})
    os.symlink("a.py", os.path.join(path, "src", "link.py"))
    _run_git(path, "add", "-A")
    _run_git(path, "commit", "-q", "-m", "link")
    sha = _run_git(path, "rev-parse", "HEAD")
    got = check(_manifest(repos=[(path, sha)], findings=[
        _cg("[CG#1]", sha, _e("src", [1]), _e("pkg/mod"), _e("src/link.py", [1]), _e("src/link.py"))]))
    m = _misses(got)
    assert set(m) == {("[CG#1]", i) for i in (1, 2, 3, 4)}, got
    assert all(x["why"] == "not-a-file" for x in got["misses"]), got


def case_a_path_that_is_not_one_from_the_root_is_a_miss_and_reaches_git_as_data(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(3), "-n": _lines_text(2), ":(glob)x": _lines_text(1),
                            "sp ace/$(x)`y`.py": _lines_text(4)})
    bad = ["/etc/passwd", "../x", "src/../src/a.py", "./src/a.py", "src//a.py", "src/", "", "src/\x07a.py",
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
    assert set(m) == {("[DG#1]", i) for i in (3, 4, 5, 6, 7, 8)}, got
    assert m[("[DG#1]", 3)]["why"] == "past-end" and m[("[DG#1]", 3)]["last_line"] == 4, m
    assert m[("[DG#1]", 4)]["why"] == "not-a-file" and m[("[DG#1]", 5)]["why"] == "not-a-path", m
    assert m[("[DG#1]", 6)]["why"] == "absent" and m[("[DG#1]", 7)]["why"] == "not-a-file", m
    assert m[("[DG#1]", 8)]["why"] == "absent", m
    assert all(x["where"] == "frame-set" for x in got["misses"] if x["why"] != "not-a-path"), got
    assert got["checked"] == 8, got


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
        _cg("[CG#5]", sha)]))
    assert got["emptied"] == ["[CG#1]"], got
    assert len(got["misses"]) == 5, got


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


def case_refuses_a_manifest_it_cannot_read(tmp):
    path, sha = _repo(tmp, {"src/a.py": _lines_text(2)})
    design = _design(tmp, {"web": {"index.md": "# frames\n"}})
    good = _cg("[CG#1]", sha, _e("src/a.py", [1]))
    for manifest, want in (
        ([], "JSON object"),
        ({"repos": []}, "findings"),
        ({"findings": []}, "repos"),
        (_manifest(repos=[(path, sha)], findings=[dict(good, id="CG#1")]), "id"),
        (_manifest(repos=[(path, sha)], findings=[good, good]), "twice"),
        (_manifest(repos=[(path, "abc")], findings=[]), "commit"),
        (_manifest(repos=[(path, sha), (path, sha)], findings=[]), "twice"),
        (_manifest(repos=[("relative/clone", sha)], findings=[]), "absolute"),
        (_manifest(repos=[(path, sha)], findings=[dict(good, commit="HEAD")]), "commit"),
        (_manifest(repos=[(path, sha)], findings=[{"id": "[CG#1]", "evidence": []}]), "commit"),
        (_manifest(repos=[(path, sha)], findings=[dict(good, frame_set="web")]), "frame_set"),
        (_manifest(design=design, findings=[{"id": "[DG#1]", "evidence": []}]), "frame_set"),
        (_manifest(design=design, findings=[_dg("[DG#1]", "../web")]), "frame_set"),
        (_manifest(findings=[_dg("[DG#1]", "web")]), "design"),
        (_manifest(design="relative/design", findings=[_dg("[DG#1]", "web")]), "absolute"),
        (_manifest(repos=[(path, sha)], findings=[_cg("[CG#1]", sha, {"path": "a", "note": "x"})]), "key"),
        (_manifest(repos=[(path, sha)], findings=[_cg("[CG#1]", sha, {"path": 3})]), "path"),
        (_manifest(repos=[(path, sha)], findings=[dict(good, evidence="src/a.py")]), "evidence"),
        (_manifest(repos=[(path, sha)], findings=[dict(good, whole="yes")]), "whole"),
        (dict(_manifest(repos=[(path, sha)], findings=[good]), extra=1), "key"),
    ):
        try:
            check(manifest)
        except Refused as e:
            assert want in str(e), "refusal %r does not say %r" % (str(e), want)
        else:
            raise AssertionError("not refused: %s" % json.dumps(manifest))
    for text in ("not json", "", '{"repos": [], "findings": [], "repos": []}'):
        try:
            parse_manifest(text)
        except Refused:
            pass
        else:
            raise AssertionError("parse_manifest took %r" % text)


def _main_with(argv, stdin):
    out, err = io.StringIO(), io.StringIO()
    real = sys.stdin
    sys.stdin = io.StringIO(stdin)
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(argv)
    finally:
        sys.stdin = real
    return code, out.getvalue(), err.getvalue()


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
        print(json.dumps(check(parse_manifest(sys.stdin.read()))))
    except Refused as e:
        print("evidence-check: %s" % e, file=sys.stderr)
        return 3
    except (OSError, UnicodeError, MemoryError) as e:
        print("evidence-check: could not run: %s" % type(e).__name__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
