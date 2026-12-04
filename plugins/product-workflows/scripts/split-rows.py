#!/usr/bin/env python3
"""split-rows.py — /brd-split's mechanical reads and writes of a BRD's and its slices' rows.

  split-rows.py rows --brd <dir> [--disposition <value>]... [--id <[BR#n]>]... [--ledger-only]
  split-rows.py ranges                                       (the sets, one JSON object, on standard input)
  split-rows.py select              (a set and an answer, one JSON object, on standard input)
  split-rows.py seed --parent <BRD-dir> --child <dir> --key <CHILD-KEY> --parent-key <BRD-KEY>
                     [--document <path>]                     (the claims, one JSON list, on standard input)
  split-rows.py claim --child <dir> --key <CHILD-KEY> --parent-key <BRD-KEY>
                                                             (the ids to add, one JSON list, on standard input)
  split-rows.py reconcile --parent <BRD-dir> --child <dir> --key <CHILD-KEY> --parent-key <BRD-KEY>
  split-rows.py disposition --ledger <coverage-ledger.md> [--expect <disposition>]
                                                             (the map, one JSON object, on standard input)
  split-rows.py check --brd <BRD-dir> --key <BRD-KEY>
  split-rows.py --selftest

A BRD folder's files are <dir>/brd-link.md (a slice's only), <dir>/brd/brd-inventory.md and
<dir>/coverage-ledger.md. Every table row splits into cells by the one rule the plugin's
ledger-evidence.py splits a ledger by, which this script loads from beside it rather than restating:
on every delimiting "|" -- one that opens the row or has a space directly before it -- as the plugin's
brd-format reference, section 2.3, fixes. A cell copied from one file into another is copied as it
stands, never decoded and encoded again; a cell shown or compared is decoded by that section's rule.

rows: prints {"inventory": true|false, "rows": [...]}, one entry per row of <dir>'s ledger, in file
order, whose disposition is one of the --disposition values (every row where none is given) and whose
id is one of the --id values (every id where none is given): {"id", "disposition", "text",
"first_line", "source_anchor", "defects", "evidence", "in_inventory"}. text, source_anchor and defects
are the inventory row's cells, decoded, and evidence the ledger row's; where the inventory holds no
row for the id, or under --ledger-only, which reads no inventory, text and defects are the ledger
row's and source_anchor is null. first_line is text's first line with its leading and trailing
whitespace stripped, then cut where it is longer than 110 characters: to the longest part of it that
ends before a space (U+0020) and is 110 characters or fewer, its trailing spaces dropped, then "…";
where no space falls within its first 110 characters, or none follows them directly, it is cut after
its 110th character, then "…". A disposition matches
as a whole value, never as a prefix. inventory is false where no inventory was read -- under
--ledger-only, or where <dir> holds none.

ranges: reads {"<label>": ["[BR#n]", ...], ...} and prints, in the same order, {"<label>": {"count": N,
"ranges": "<text>"}}: each list's ids by number, a run of two or more consecutive numbers written as
its first and last joined by an en dash ("[BR#3]–[BR#41]"), runs and single ids separated by ", ".

select: reads {"set": ["[BR#n]", ...], "answer": "<what the operator typed>"} and prints {"held":
[...], "count": N, "ranges": "<text>", "unresolved": [...]}. Each entry of the answer is a [BR#n] or a
range of two joined by an en dash, an em dash, a hyphen or "..", the brackets optional; it is resolved
against the set and never read as an id the set does not hold: an id names itself where the set holds
it, a range every id of the set from its lower number to its higher, inclusive. held is what resolved,
in id order, ranges its ranges as ranges prints them, and unresolved each entry that resolved to no id
of the set and each word the answer holds besides its entries, its commas, semicolons and "and".

seed: writes a new slice's three files from its parent's inventory and the claims on standard input,
in /brd-split Phase 3's order: brd-link.md (kind: brd, the slice's key, parent: and the claims list,
each entry a double-quoted [BR#n], one to a line, in id order); brd/brd-inventory.md (kind: brd, key,
parent and source: -- "brd/" before the parent's inventory's document:, or before --document where
that inventory carries none -- the title, the table and each claimed row copied from the parent's
table as the whole line stands, in id order, then each of the parent's "restates" notes whose two ids
the slice claims, as it stands and in the parent's order, under "## Inventory notes"); and
coverage-ledger.md (kind: coverage-ledger, the key, the title, and one row per claimed id: its text and
defects cells as the inventory row's stand, disposition unallocated, evidence empty), making brd/
where it is absent. It refuses a child folder that does not exist or already holds any of the three
files (exit 2), and an empty claims list, a claim the parent's inventory has no row for, and a parent
inventory carrying no document: where no --document is given or carrying one where one is (exit 3).
A write that fails after the first file is written removes every file this run wrote, and brd/ where
this run made it, so no half-made slice is left; a folder holding none of the three is the only one
it seeds, so nothing it removes was there before. Prints {"written": true, "claims": N, "notes": N}.

claim: adds the ids on standard input to the slice's claims list and writes the whole list again in
that spelling, in id order, an entry already there included and every other line of the file kept.
It reads a claims list whole in one of three forms -- claims: [], a flow list closed on the line it
opens, or a block list of "- <entry>" lines -- each entry a quoted "[BR#n]", or [BR#n] or BR#n as an
earlier release wrote it, and refuses any other (exit 2), never writing over it. Prints {"written": true|false, "added": [...], "claims": N}; written is false where every id was
already claimed.

reconcile: brings a standing slice's three files into step with the parent's ledger, as /brd-split
Phase 4 Step 3 does: its claims become exactly the ids the parent's ledger reads covered-by: <the
slice's key> for, whole value. Where the claims list, the inventory's ids and that set already agree,
nothing is written. Every refusal is made, over all three files and both of the parent's, before
anything is written. Otherwise, in this order: the slice's ledger gains a new unallocated row for each
claim it holds no row for -- a row it already holds for a claim, whatever it reads, is left as it
stands -- and each withdrawn id's row still reading unallocated takes the disposition the brd-format
reference's orphan table gives for what the parent's ledger reads (covered-by: <another child> as it
stands, covered-here or deferred-to: <the parent> as covered-by: <the parent>, rejected: [DEF#n] and
superseded-by: [BR#n] verbatim), a withdrawn id's row already terminal left as it stands; then the
inventory keeps the claimed rows it holds as they stand, gains the parent's row for each claim it
lacks and loses each withdrawn row, its notes copied again by seed's test; then the claims list is
written whole. The ledger goes first so that no state an interruption leaves holds a claim with no
ledger row, nor a withdrawn claim whose row still reads unallocated once the claim is gone. Prints
{"written", "added", "withdrawn", "seeded", "orphaned", "left_standing", "conflicts", "claims"}:
left_standing names each added claim whose row already read a terminal disposition, and conflicts each
claim whose own row reads covered-by -- the two ledgers disagreeing about who owns it, which only the
operator can settle; both are reported whether or not anything was written.

disposition: reads {"[BR#n]": "<disposition>", ...} and writes each named row's disposition cell, every
other byte of the file kept. It refuses, writing nothing: a value that is not one of the six
spellings the plugin's coverage-ledger-format reference, section 3, fixes, and unallocated always,
since no command writes a row back to it on a slice's ledger, and the one that may on a root, an
intake rewriting that ledger whole, never comes here; covered-by naming the ledger's own key, or
deferred-to naming another, where its frontmatter carries key:; an id the ledger has no row for, an id
named twice, a key that is not a [BR#n]; and a row whose disposition is not --expect (default
unallocated). --expect is one whole value for every row the map names, so a map whose rows read
different values is refused: /brd-reconcile, putting back a row its own recorded withdrawal rejected,
makes one call per row, --expect the rejected value that withdrawal wrote and the map the value the
row held before it. It writes covered-by naming any key but the ledger's own -- a sibling's on a
slice's ledger -- and a rejected row's put-back must never write one, so that caller refuses
covered-by itself before it calls. Prints {"written", "rows", "set", "before", "after"}: before and
after tally the ledger's rows by disposition kind.

check: verifies a BRD's ledger against its children -- every immediate subdirectory holding a
brd-link.md whose parent: is --key -- and writes nothing: each covered-by key names exactly one such
child; each id the ledger reads covered-by: <K> for is in K's claims and in no other child's; each
child's claims, inventory ids and the ledger's covered-by rows for it agree; each child's ledger holds
a row for every claim, and no row for an id it does not claim still reads unallocated; a child is
reported as unreconcilable -- the plugin's coverage-ledger-format reference, section 3.2, defines the
extent -- where its inventory or ledger is missing, unreadable or refused, or its claims list is one
this script does not read whole. Prints {"in_step",
"children", "mismatches"}; a child is named by its key, and a brd-link.md that cannot be read by its
position among the BRD folder's subdirectories in byte-wise order.

The ledger is written whole to a temporary file beside it, which then replaces it, and so is every
other file this script writes, so a write that fails part-way leaves the file as it was and no
temporary file behind. Where one run writes several files, a write that fails puts back each file it
had already written -- its earlier bytes written again, or, where it did not exist, removed -- and
the refusal names any it could not put back. A frontmatter that opens after a byte-order mark is read
as any other.

Exit 0: it ran -- written or not, in step or not. Exit 3: it refused the caller's own input -- the
JSON on standard input, a --document, --expect or key argument, an argument missing, unknown or
malformed, an id no row holds, a row not reading what the caller expected -- which the caller can
rebuild and send once more. Exit 2: it refused a file -- one missing, unreadable, or not in the
layout its owner fixes, a claims list it cannot read whole, a seed over an existing slice -- or could
not write one. A refusal writes nothing, and a failed write leaves every file as it was, save one it
names as not put back; the cause is one line on stderr. No output names a path. Python standard library only.
"""

import argparse
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INVENTORY_COLUMNS = ["id", "text", "source_anchor", "defects"]
LEDGER_COLUMNS = ["id", "text", "disposition", "defects", "evidence"]
KEY = r"[A-Z][A-Z0-9_]*(?:-[0-9]+)+"
KEY_RE = re.compile(KEY)
ROW_ID_RE = re.compile(r"\[BR#([1-9][0-9]*)\]")
CLAIM_TOKEN_RE = re.compile(r"BR#([1-9][0-9]*)")
RESTATES_RE = re.compile(r"- \[BR#([1-9][0-9]*)\] — restates \[BR#([1-9][0-9]*)\][ \t]*")
DISPOSITION_RES = [
    ("covered-here", re.compile(r"covered-here")),
    ("covered-by", re.compile(r"covered-by: (" + KEY + r")")),
    ("deferred-to", re.compile(r"deferred-to: (" + KEY + r")")),
    ("rejected", re.compile(r"rejected: (?:\[DEF#[1-9][0-9]*\]|" + KEY + r"/\[CD#[1-9][0-9]*\])")),
    ("superseded-by", re.compile(r"superseded-by: \[BR#[1-9][0-9]*\]")),
    ("unallocated", re.compile(r"unallocated")),
]
FIRST_LINE_MAX = 110


class Refused(Exception):
    """A file cannot be read or written by the rule; main() prints the message and exits 2."""


class InputRefused(Refused):
    """The caller's own input is not one the rule can act on; main() prints the message and exits 3."""


def _load_split():
    """The cell split ledger-evidence.py defines, loaded from beside this script."""
    spec = importlib.util.spec_from_file_location("ledger_evidence", os.path.join(HERE, "ledger-evidence.py"))
    if spec is None or spec.loader is None:
        raise ImportError("ledger-evidence.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


try:
    _LE = _load_split()
    _lines, _split, _name = _LE._lines, _LE._split, _LE._name
    SEPARATOR_RE, TABLE_LINE_RE = _LE.SEPARATOR_RE, _LE.TABLE_LINE_RE
    LOAD_ERROR = None
except (ImportError, OSError, SyntaxError, AttributeError) as _e:  # reported once, by main()
    LOAD_ERROR = "cannot load the cell split from ledger-evidence.py beside this script: %s" % type(_e).__name__


# ---- reading ----

def _read(path, what):
    try:
        with open(path, encoding="utf-8", newline="") as fh:
            return fh.read()
    except FileNotFoundError:
        raise Refused("%s is missing" % what)
    except UnicodeDecodeError:
        raise Refused("%s is not UTF-8 text" % what)
    except OSError as e:
        raise Refused("cannot read %s: %s" % (what, e.strerror or type(e).__name__))


def _num(rid):
    return int(ROW_ID_RE.fullmatch(rid).group(1))


def _decode(cell):
    """A cell's text by brd-format section 2.3: one space each side dropped, an escaped | and <br> read back."""
    if cell.startswith(" "):
        cell = cell[1:]
    if cell.endswith(" "):
        cell = cell[:-1]
    cell = re.sub(r"(\\+)\|", lambda m: "\\" * (len(m.group(1)) // 2) + "|", cell)
    return cell.replace("<br>", "\n")


def first_line(text):
    """text's first line, its leading and trailing whitespace stripped, cut at 110 characters on a word
    boundary with an ellipsis (see the docstring)."""
    line = text.split("\n", 1)[0].strip()
    if len(line) <= FIRST_LINE_MAX:
        return line
    cut = line[:FIRST_LINE_MAX + 1].rfind(" ")
    if cut <= 0:
        return line[:FIRST_LINE_MAX] + "…"
    return line[:cut].rstrip(" ") + "…"


def _frontmatter_end(lines):
    """Index of the first line after a --- frontmatter, or 0 where the file opens with none."""
    if lines and lines[0][0].lstrip("\ufeff") == "---":
        for i in range(1, len(lines)):
            if lines[i][0] in ("---", "..."):
                return i + 1
        raise Refused("its frontmatter opens with --- and never closes")
    return 0


def _field(lines, name):
    """A top-level scalar of the frontmatter, its quotes dropped, or None."""
    end = _frontmatter_end(lines)
    for content, _ in lines[1:max(end - 1, 1)]:
        m = re.match(re.escape(name) + r":[ \t]*(.*?)[ \t]*$", content)
        if m:
            v = m.group(1)
            if len(v) >= 2 and v[0] == v[-1] == '"':
                return re.sub(r'\\(["\\])', r"\1", v[1:-1])
            if len(v) >= 2 and v[0] == v[-1] == "'":
                return v[1:-1].replace("''", "'")
            return v
    return None


class Table:
    """One owner-layout table: its header and row line indexes, each row's raw cells, by id."""

    def __init__(self, text, columns, what):
        self.text, self.what, self.columns = text, what, columns
        self.lines = _lines(text)
        lines = self.lines
        try:
            start = _frontmatter_end(lines)
        except Refused as e:
            raise Refused("%s: %s" % (what, e))
        header = next((i for i in range(start, len(lines)) if TABLE_LINE_RE.match(lines[i][0])), None)
        if header is None:
            raise Refused("%s holds no table" % what)
        _d, cells, rest = _split(lines[header][0])
        names = [_name(c) for c in cells]
        if names != columns or rest.strip():
            raise Refused("%s: the header at line %d reads %s, not the columns %s in that order"
                          % (what, header + 1, json.dumps(names), " | ".join(columns)))
        if header + 1 >= len(lines) or not SEPARATOR_RE.fullmatch(lines[header + 1][0]):
            raise Refused("%s: the header at line %d has no separator line under it" % (what, header + 1))
        self.header = header
        self.row_lines, self.cells, self.by_id, self.order = [], {}, {}, []
        i = header + 2
        while i < len(lines) and TABLE_LINE_RE.match(lines[i][0]):
            delims, cells, rest = _split(lines[i][0])
            if len(cells) != len(columns):
                raise Refused("%s: the row at line %d has %d cells; the header has %d"
                              % (what, i + 1, len(cells), len(columns)))
            if rest.strip():
                raise Refused("%s: the row at line %d has text after its last delimiting |" % (what, i + 1))
            rid = _name(cells[0])
            if not ROW_ID_RE.fullmatch(rid):
                raise Refused("%s: the row at line %d has the id %s, which is not a [BR#n]"
                              % (what, i + 1, json.dumps(rid)))
            if rid in self.by_id:
                raise Refused("%s: %s is the id of two rows, at lines %d and %d"
                              % (what, rid, self.by_id[rid] + 1, i + 1))
            self.by_id[rid] = i
            self.order.append(rid)
            self.cells[rid] = (delims, cells)
            self.row_lines.append(i)
            i += 1
        self.end = i
        for j in range(i, len(lines)):
            if TABLE_LINE_RE.match(lines[j][0]):
                raise Refused("%s: line %d is a table row after the table ended at line %d" % (what, j + 1, i))

    def cell(self, rid, column):
        return self.cells[rid][1][self.columns.index(column)]

    def value(self, rid, column):
        return _name(self.cell(rid, column))

    def eol(self):
        for _, end in self.lines:
            if end:
                return end
        return "\n"


def _inventory(d, what):
    return Table(_read(os.path.join(d, "brd", "brd-inventory.md"), what), INVENTORY_COLUMNS, what)


def _ledger(path, what):
    return Table(_read(path, what), LEDGER_COLUMNS, what)


def _notes(table):
    """The restates notes of an inventory, as (n, m, the line as it stands), in file order."""
    out, inside = [], False
    for content, _ in table.lines[table.end:]:
        if content.startswith("## "):
            inside = content.rstrip() == "## Inventory notes"
            continue
        m = RESTATES_RE.fullmatch(content) if inside else None
        if m:
            out.append((int(m.group(1)), int(m.group(2)), content))
    return out


CLAIM_ITEM_RE = re.compile(r'"\[BR#([1-9][0-9]*)\]"|\'\[BR#([1-9][0-9]*)\]\'|\[BR#([1-9][0-9]*)\]|BR#([1-9][0-9]*)')


def _claims_block(lines):
    """(start, end, ids) of the frontmatter's claims: entry -- its line and the lines of its list.

    Read whole in one of three forms, or refused: claims: [], a flow list closed on the line it opens,
    or a block list of "- <entry>" lines; each entry "[BR#n]" quoted, or as an earlier release wrote
    it, [BR#n] or BR#n unquoted; and the line after it the frontmatter's close or another key."""
    end = _frontmatter_end(lines)
    if end == 0:
        raise Refused("the slice's brd-link.md opens with no frontmatter")
    bad = "the slice's brd-link.md: its claims: list is in a form this script does not read whole (%s);" \
          " write it as brd-format section 2.1 spells it"
    for i in range(1, end - 1):
        m = re.match(r"claims:[ \t]*(.*?)[ \t]*$", lines[i][0])
        if not m:
            continue
        inline, j = m.group(1), i + 1
        if inline:
            if not (inline.startswith("[") and inline.endswith("]")) or inline.count("[") - inline.count("]"):
                raise Refused(bad % "a flow list not closed on its own line")
            body = inline[1:-1].strip()
            items = [x.strip() for x in body.split(",")] if body else []
        else:
            items = []
            while j < end - 1 and lines[j][0][:1] in (" ", "\t", "-"):
                item = re.fullmatch(r"[ \t]*-[ \t]+(\S(?:.*\S)?)[ \t]*", lines[j][0])
                if not item:
                    raise Refused(bad % "a line of its list is no entry")
                items.append(item.group(1))
                j += 1
            if not items:
                raise Refused(bad % "it names no list; a slice claiming nothing writes claims: []")
        if j < end - 1 and not re.match(r"[A-Za-z_][\w-]*[ \t]*:", lines[j][0]):
            raise Refused(bad % "a line after it continues it")
        ids = []
        for item in items:
            got = CLAIM_ITEM_RE.fullmatch(item)
            if not got:
                raise Refused("the slice's brd-link.md: its claims: list holds an entry that is not a [BR#n]")
            ids.append("[BR#%s]" % next(g for g in got.groups() if g))
        dupes = sorted({x for x in ids if ids.count(x) > 1}, key=_num)
        if dupes:
            raise Refused("the slice's brd-link.md: its claims: list names %s twice" % ", ".join(dupes))
        return i, j, ids
    raise Refused("the slice's brd-link.md carries no claims: list")


def _claims_text(ids, eol):
    if not ids:
        return "claims: []" + eol
    return "claims:" + eol + "".join('  - "%s"%s' % (x, eol) for x in sorted(ids, key=_num))


def _link(d, key, parent_key):
    """(lines, claims block) of a slice's brd-link.md, its key: and parent: held to the caller's."""
    text = _read(os.path.join(d, "brd-link.md"), "the slice's brd-link.md")
    lines = _lines(text)
    got_key, got_parent = _field(lines, "key"), _field(lines, "parent")
    if got_key != key or got_parent != parent_key:
        raise Refused("the slice's brd-link.md names key %s and parent %s, not %s and %s"
                      % (json.dumps(got_key), json.dumps(got_parent), key, parent_key))
    return lines, _claims_block(lines)


# ---- writing ----

_replace = os.replace


def _write_body(fh, text):
    fh.write(text)


def _write_text(path, text, what, raw=False):
    """Writes a whole file to a temporary file in its own directory, then renames it over the target;
    raw writes bytes as they are, which is how a file is put back."""
    target = os.path.realpath(path)
    existed = os.path.exists(target)
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(target), prefix=".split-rows.", suffix=".tmp")
        with (os.fdopen(fd, "wb") if raw else os.fdopen(fd, "w", encoding="utf-8", newline="")) as fh:
            if raw:
                fh.write(text)
            else:
                _write_body(fh, text)
        if existed:
            shutil.copymode(target, tmp)
        else:
            os.chmod(tmp, 0o666 & ~_umask())
        _replace(tmp, target)
        tmp = None
    except OSError as e:
        raise Refused("cannot write %s: %s" % (what, e.strerror or type(e).__name__))
    finally:
        if tmp is not None:
            with contextlib.suppress(OSError):
                os.remove(tmp)


def _write_all(writes):
    """Writes each (path, text, what) whole, in order. Where one fails, every file this call already
    wrote is put back -- its earlier text written again, or, where it did not exist, removed -- with
    each directory in made (path, what, created) -- and the failure is raised, naming any file it could
    not put back."""
    done = []
    try:
        for path, text, what in writes:
            before = None
            if os.path.lexists(path):
                try:
                    with open(path, "rb") as fh:
                        before = fh.read()
                except OSError as e:
                    raise Refused("cannot read %s: %s" % (what, e.strerror or type(e).__name__))
            _write_text(path, text, what)
            done.append((path, before, what))
    except Refused as e:
        stuck = []
        for path, before, what in reversed(done):
            try:
                if before is None:
                    os.remove(path)
                else:
                    _write_text(path, before, what, raw=True)
            except (OSError, Refused):
                stuck.append(what)
        if stuck:
            raise Refused("%s, and could not put back %s" % (e, ", ".join(stuck)))
        raise


def _umask():
    mask = os.umask(0)
    os.umask(mask)
    return mask


def _join(lines):
    return "".join(c + e for c, e in lines)


# ---- input ----

def _json(text, kind):
    def pairs(items):
        seen = {}
        for k, v in items:
            if k in seen:
                raise InputRefused("the %s names %s twice" % (kind, k))
            seen[k] = v
        return seen
    try:
        return json.loads(text, object_pairs_hook=pairs)
    except ValueError as e:
        raise InputRefused("the %s on standard input is not JSON: %s" % (kind, e))


def _id_list(value, kind, allow_empty=True):
    if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
        raise InputRefused("the %s is not one JSON list of [BR#n] ids" % kind)
    bad = [x for x in value if not ROW_ID_RE.fullmatch(x)]
    if bad:
        raise InputRefused("the %s holds %s, which is not a [BR#n]" % (kind, json.dumps(bad[0])))
    dupes = sorted({x for x in value if value.count(x) > 1}, key=_num)
    if dupes:
        raise InputRefused("the %s names %s more than once" % (kind, ", ".join(dupes)))
    if not value and not allow_empty:
        raise InputRefused("the %s is empty" % kind)
    return value


def _key(value, what):
    if not KEY_RE.fullmatch(value or ""):
        raise InputRefused("%s %s is not a key" % (what, json.dumps(value)))
    return value


def kind_of(value):
    for kind, rx in DISPOSITION_RES:
        if rx.fullmatch(value):
            return kind
    return "other"


def _tally(table):
    out = {}
    for rid in table.by_id:
        k = kind_of(table.value(rid, "disposition"))
        out[k] = out.get(k, 0) + 1
    return dict(sorted(out.items()))


# ---- rows and ranges ----

def rows(d, dispositions=(), ids=(), ledger_only=False):
    ledger = _ledger(os.path.join(d, "coverage-ledger.md"), "the ledger")
    inv, have = None, False
    if not ledger_only:
        if os.path.exists(os.path.join(d, "brd", "brd-inventory.md")):
            inv, have = _inventory(d, "the inventory"), True
    out = []
    for rid in ledger.order:
        disp = ledger.value(rid, "disposition")
        if dispositions and disp not in dispositions:
            continue
        if ids and rid not in ids:
            continue
        held = inv is not None and rid in inv.by_id
        src = inv if held else ledger
        text = _decode(src.cell(rid, "text"))
        defects = _decode(src.cell(rid, "defects"))
        out.append({"id": rid, "disposition": disp, "text": text, "first_line": first_line(text),
                    "source_anchor": _decode(inv.cell(rid, "source_anchor")) if held else None,
                    "defects": defects, "evidence": _decode(ledger.cell(rid, "evidence")), "in_inventory": held})
    return {"inventory": have, "rows": out}


def ranges(sets):
    if not isinstance(sets, dict):
        raise InputRefused("the sets on standard input are not one JSON object of a label to a list of [BR#n]")
    out = {}
    for label, value in sets.items():
        nums = sorted(_num(x) for x in _id_list(value, "list for %s" % json.dumps(label)))
        parts, k = [], 0
        while k < len(nums):
            j = k
            while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
                j += 1
            parts.append("[BR#%d]" % nums[k] if j == k else "[BR#%d]–[BR#%d]" % (nums[k], nums[j]))
            k = j + 1
        out[label] = {"count": len(nums), "ranges": ", ".join(parts)}
    return out


SELECT_ENTRY_RE = re.compile(r"\[?BR#([1-9][0-9]*)\]?(?:[ \t]*(?:–|—|-|\.\.)[ \t]*\[?BR#([1-9][0-9]*)\]?)?")


def select(value):
    """Resolves a typed answer against a set: {"set": [...], "answer": "..."} -> the ids it names."""
    if not isinstance(value, dict) or set(value) != {"set", "answer"} or not isinstance(value["answer"], str):
        raise InputRefused("the input on standard input is not one JSON object of a set and an answer")
    have = {_num(x) for x in _id_list(value["set"], "set")}
    answer, held, unresolved, at = value["answer"], set(), [], 0
    for m in SELECT_ENTRY_RE.finditer(answer):
        unresolved += [w for w in re.split(r"[\s,;]+", answer[at:m.start()]) if w and w.lower() != "and"]
        at = m.end()
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        lo, hi = min(a, b), max(a, b)
        found = {n for n in have if lo <= n <= hi}
        if found:
            held |= found
        else:
            unresolved.append(m.group(0))
    unresolved += [w for w in re.split(r"[\s,;]+", answer[at:]) if w and w.lower() != "and"]
    ids = ["[BR#%d]" % n for n in sorted(held)]
    return {"held": ids, "count": len(ids), "ranges": ranges({"held": ids})["held"]["ranges"],
            "unresolved": unresolved}


# ---- seed, claim and reconcile ----

def _yaml_quote(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _inventory_rows(table, ids, parent):
    """The table rows for ids, in id order: the slice's own row where it holds one, else the parent's line."""
    out = []
    for rid in sorted(ids, key=_num):
        src = table if table is not None and rid in table.by_id else parent
        out.append(src.lines[src.by_id[rid]][0])
    return out


def _notes_lines(parent, ids):
    nums = {_num(x) for x in ids}
    return [line for n, m, line in _notes(parent) if n in nums and m in nums]


def _notes_section(notes, eol):
    if not notes:
        return []
    return [("", eol), ("## Inventory notes", eol), ("", eol)] + [(n, eol) for n in notes]


def _ledger_row(inv_line, rid):
    _d, cells, _r = _split(inv_line)
    return "| %s |%s| unallocated |%s| |" % (rid, cells[1], cells[3])


def seed(parent_dir, child_dir, key, parent_key, claims, document=None):
    _key(key, "the slice's key")
    _key(parent_key, "the parent's key")
    claims = _id_list(claims, "claims list", allow_empty=False)
    if not os.path.isdir(child_dir):
        raise Refused("the slice's folder does not exist")
    names = (("brd-link.md",), ("brd", "brd-inventory.md"), ("coverage-ledger.md",))
    if any(os.path.lexists(os.path.join(child_dir, *n)) for n in names):
        raise Refused("the slice's folder already holds a brd-link.md, brd/brd-inventory.md or coverage-ledger.md;"
                      " a slice is seeded once, and reconciled after")
    parent = _inventory(parent_dir, "the parent's inventory")
    missing = sorted((x for x in claims if x not in parent.by_id), key=_num)
    if missing:
        raise InputRefused("the claims name %s, which the parent's inventory holds no row for" % ", ".join(missing))
    doc = _field(parent.lines, "document")
    if document is not None:
        if doc is not None:
            raise InputRefused("--document is given, but the parent's inventory carries document:, which names it")
        doc = document
    if not doc:
        raise InputRefused("the parent's inventory carries no document:; give --document, naming the document"
                           " relative to the parent's brd/ as document: would")
    eol = "\n"
    link = ["---", "kind: brd", "key: " + key, "parent: " + parent_key]
    link_text = eol.join(link) + eol + _claims_text(claims, eol) + "---" + eol
    inv_lines = ["---", "kind: brd", "key: " + key, "parent: " + parent_key, "source: " + _yaml_quote("brd/" + doc),
                 "---", "", "# Inventory: " + key, "", "| id | text | source_anchor | defects |", "|---|---|---|---|"]
    inv_lines += _inventory_rows(None, claims, parent)
    notes = _notes_lines(parent, claims)
    inv_lines += [c for c, _ in _notes_section(notes, eol)]
    led_lines = ["---", "kind: coverage-ledger", "key: " + key, "---", "", "# Coverage ledger: " + key, "",
                 "| id | text | disposition | defects | evidence |", "|---|---|---|---|---|"]
    led_lines += [_ledger_row(parent.lines[parent.by_id[x]][0], x) for x in sorted(claims, key=_num)]
    brd = os.path.join(child_dir, "brd")
    made = not os.path.isdir(brd)
    try:
        if made:
            os.mkdir(brd)
    except OSError as e:
        raise Refused("cannot make the slice's brd/: %s" % (e.strerror or type(e).__name__))
    try:
        _write_all([(os.path.join(child_dir, "brd-link.md"), link_text, "the slice's brd-link.md"),
                    (os.path.join(brd, "brd-inventory.md"), eol.join(inv_lines) + eol, "the slice's inventory"),
                    (os.path.join(child_dir, "coverage-ledger.md"), eol.join(led_lines) + eol, "the slice's ledger")])
    except Refused:
        if made:
            with contextlib.suppress(OSError):
                os.rmdir(brd)
        raise
    return {"written": True, "claims": len(claims), "notes": len(notes)}


def claim(child_dir, key, parent_key, ids):
    _key(key, "the slice's key")
    _key(parent_key, "the parent's key")
    ids = _id_list(ids, "id list")
    lines, (start, end, have) = _link(child_dir, key, parent_key)
    added = sorted((x for x in ids if x not in have), key=_num)
    if not added:
        return {"written": False, "added": [], "claims": len(have)}
    eol = lines[start][1] or "\n"
    block = [(c, eol) for c in _claims_text(have + added, eol).split(eol)[:-1]]
    _write_text(os.path.join(child_dir, "brd-link.md"), _join(lines[:start] + block + lines[end:]),
                "the slice's brd-link.md")
    return {"written": True, "added": added, "claims": len(have) + len(added)}


def _orphan_value(parent_disp, key, parent_key):
    """What a withdrawn claim's row takes, by the orphan table, from the parent's disposition for it."""
    kind = kind_of(parent_disp)
    if kind == "covered-by" and parent_disp != "covered-by: " + key:
        return parent_disp
    if kind == "covered-here" or parent_disp == "deferred-to: " + parent_key:
        return "covered-by: " + parent_key
    if kind == "superseded-by" or re.fullmatch(r"rejected: \[DEF#[1-9][0-9]*\]", parent_disp):
        return parent_disp
    return None


def reconcile(parent_dir, child_dir, key, parent_key):
    _key(key, "the slice's key")
    _key(parent_key, "the parent's key")
    pledger = _ledger(os.path.join(parent_dir, "coverage-ledger.md"), "the parent's ledger")
    pinv = _inventory(parent_dir, "the parent's inventory")
    lines, (start, end, have) = _link(child_dir, key, parent_key)
    cinv = _inventory(child_dir, "the slice's inventory")
    cled_path = os.path.join(child_dir, "coverage-ledger.md")
    cled = _ledger(cled_path, "the slice's ledger")
    target = sorted((r for r in pledger.by_id if pledger.value(r, "disposition") == "covered-by: " + key), key=_num)
    tset, hset, iset = set(target), set(have), set(cinv.by_id)
    conflicts = [{"id": r, "disposition": cled.value(r, "disposition")} for r in target
                 if r in cled.by_id and kind_of(cled.value(r, "disposition")) == "covered-by"]
    out = {"written": False, "added": [], "withdrawn": [], "seeded": [], "orphaned": [], "left_standing": [],
           "conflicts": conflicts, "claims": len(target)}
    if tset == hset == iset:
        return out
    missing = sorted((r for r in target if r not in cinv.by_id and r not in pinv.by_id), key=_num)
    if missing:
        raise Refused("the parent's ledger gives %s to the slice, which the parent's inventory holds no row for"
                      % ", ".join(missing))
    added = sorted((tset - hset) | (tset - iset), key=_num)
    withdrawn = sorted((hset | iset) - tset, key=_num)
    # the ledger: a new row for each claim it holds none for, an orphan disposition for each withdrawn row
    led_lines = list(cled.lines)
    eol = cled.eol()
    new_rows, orphaned, left = [], [], []
    for r in target:
        if r not in cled.by_id:
            src = cinv if r in cinv.by_id else pinv
            new_rows.append((r, _ledger_row(src.lines[src.by_id[r]][0], r)))
        elif r in added and cled.value(r, "disposition") != "unallocated":
            left.append({"id": r, "disposition": cled.value(r, "disposition")})
    for r in withdrawn:
        if r not in cled.by_id or cled.value(r, "disposition") != "unallocated":
            continue
        if r not in pledger.by_id:
            raise Refused("the slice's claim on %s is withdrawn, and the parent's ledger holds no row for it" % r)
        value = _orphan_value(pledger.value(r, "disposition"), key, parent_key)
        if value is None:
            raise Refused("the slice's claim on %s is withdrawn, and the parent's ledger reads %s for it, which the"
                          " orphan table gives no disposition for" % (r, json.dumps(pledger.value(r, "disposition"))))
        i = cled.by_id[r]
        delims = cled.cells[r][0]
        k = LEDGER_COLUMNS.index("disposition")
        content = led_lines[i][0]
        led_lines[i] = (content[:delims[k] + 1] + " %s " % value + content[delims[k + 1]:], led_lines[i][1])
        orphaned.append({"id": r, "disposition": value})
    if new_rows:
        rows_at = {cled.by_id[r]: _num(r) for r in cled.by_id}
        merged = [(n, ("row", i)) for i, n in rows_at.items()] + [(_num(r), ("new", t)) for r, t in new_rows]
        merged.sort(key=lambda x: (x[0], 0 if x[1][0] == "row" else 1))
        body = [(led_lines[x[1][1]][0], led_lines[x[1][1]][1] or eol) if x[1][0] == "row" else (x[1][1], eol)
                for x in merged]
        first = cled.header + 2
        led_lines = led_lines[:first] + body + led_lines[cled.end:]
    # the inventory: the claimed rows, in id order, and their notes
    ieol = cinv.eol()
    tail = cinv.lines[cinv.end:]
    rest = [c for c, _ in tail if c.strip()]
    if rest and (rest[0].rstrip() != "## Inventory notes"
                 or any(not (RESTATES_RE.fullmatch(c) or re.fullmatch(r"- \[BR#[1-9][0-9]*\] — .*", c))
                        for c in rest[1:])):
        raise Refused("the slice's inventory holds lines after its table that are not its notes")
    inv_rows = [(c, ieol) for c in _inventory_rows(cinv, target, pinv)]
    notes = _notes_section(_notes_lines(pinv, target), ieol)
    inv_lines = [(c, e or ieol) for c, e in cinv.lines[:cinv.header + 2]] + inv_rows + notes
    # the claims list, whole -- and only now, every check made, is anything written: ledger, inventory, claims
    writes = []
    if led_lines != cled.lines:
        writes.append((cled_path, _join(led_lines), "the slice's ledger"))
    if inv_lines != cinv.lines:
        writes.append((os.path.join(child_dir, "brd", "brd-inventory.md"), _join(inv_lines), "the slice's inventory"))
    if hset != tset:
        leol = lines[start][1] or "\n"
        block = [(c, leol) for c in _claims_text(target, leol).split(leol)[:-1]]
        writes.append((os.path.join(child_dir, "brd-link.md"), _join(lines[:start] + block + lines[end:]),
                       "the slice's brd-link.md"))
    _write_all(writes)
    out.update({"written": True, "added": added, "withdrawn": withdrawn, "seeded": [r for r, _ in new_rows],
                "orphaned": orphaned, "left_standing": left})
    return out


# ---- disposition ----

def _check_value(value, what, allow_unallocated):
    if not isinstance(value, str) or kind_of(value) == "other":
        raise InputRefused("%s %s is not one of the six dispositions the coverage-ledger-format reference spells"
                           % (what, json.dumps(value)))
    if value == "unallocated" and not allow_unallocated:
        raise InputRefused("%s is unallocated, which no command writes a row back to on a slice's ledger, and which"
                           " the one command that may on a root writes only by rewriting that ledger whole" % what)
    return value


def disposition(ledger_path, mapping, expect="unallocated"):
    _check_value(expect, "--expect", True)
    if not isinstance(mapping, dict):
        raise InputRefused("the map on standard input is not one JSON object of [BR#n] to a disposition")
    for rid, value in mapping.items():
        if not ROW_ID_RE.fullmatch(rid):
            raise InputRefused("the map key %s is not a [BR#n]" % json.dumps(rid))
        _check_value(value, "the value for %s" % rid, False)
    table = _ledger(ledger_path, "the ledger")
    own = _field(table.lines, "key")
    for rid, value in mapping.items():
        if own and value == "covered-by: " + own:
            raise InputRefused("the value for %s names the ledger's own key, %s" % (rid, own))
        if own and kind_of(value) == "deferred-to" and value != "deferred-to: " + own:
            raise InputRefused("the value for %s defers it to %s, not to the ledger's own key, %s"
                               % (rid, value[len("deferred-to: "):], own))
    missing = sorted((r for r in mapping if r not in table.by_id), key=_num)
    if missing:
        raise InputRefused("the map names %s, which no row of the ledger holds" % ", ".join(missing))
    wrong = [(r, table.value(r, "disposition")) for r in sorted(mapping, key=_num)
             if table.value(r, "disposition") != expect]
    if wrong:
        raise InputRefused("%s reads %s, not %s as expected; nothing was written"
                           % (wrong[0][0], json.dumps(wrong[0][1]), json.dumps(expect))
                           + ("" if len(wrong) == 1 else " (%d rows in all)" % len(wrong)))
    before = _tally(table)
    lines = list(table.lines)
    k = LEDGER_COLUMNS.index("disposition")
    for rid, value in mapping.items():
        i = table.by_id[rid]
        delims = table.cells[rid][0]
        content = lines[i][0]
        lines[i] = (content[:delims[k] + 1] + " %s " % value + content[delims[k + 1]:], lines[i][1])
    new = _join(lines)
    written = new != table.text
    if written:
        _write_text(ledger_path, new, "the ledger")
    after = _tally(Table(new, LEDGER_COLUMNS, "the ledger"))
    return {"written": written, "rows": len(table.by_id), "set": len(mapping), "before": before, "after": after}


# ---- check ----

def check(brd_dir, key):
    _key(key, "the BRD's key")
    pledger = _ledger(os.path.join(brd_dir, "coverage-ledger.md"), "the BRD's ledger")
    try:
        subdirs = sorted(n for n in os.listdir(brd_dir) if os.path.isdir(os.path.join(brd_dir, n)))
    except OSError as e:
        raise Refused("cannot list the BRD's folder: %s" % (e.strerror or type(e).__name__))
    mismatches, children = [], {}
    for pos, n in enumerate(subdirs, 1):
        d = os.path.join(brd_dir, n)
        if not os.path.isfile(os.path.join(d, "brd-link.md")):
            continue
        try:
            lines = _lines(_read(os.path.join(d, "brd-link.md"), "a brd-link.md"))
            ckey, cparent = _field(lines, "key"), _field(lines, "parent")
        except Refused as e:
            mismatches.append({"child": None, "position": pos, "what": "a brd-link.md cannot be read: %s" % e})
            continue
        if cparent != key:
            continue
        if not ckey:
            mismatches.append({"child": None, "position": pos, "what": "a brd-link.md naming this BRD carries no key:"})
            continue
        if ckey in children:
            mismatches.append({"child": ckey, "what": "two folders under this BRD name the key %s" % ckey})
            continue
        children[ckey] = (d, lines)
    target = {}
    for rid in pledger.by_id:
        disp = pledger.value(rid, "disposition")
        if kind_of(disp) == "covered-by":
            k = disp[len("covered-by: "):]
            target.setdefault(k, set()).add(rid)
            if k not in children:
                mismatches.append({"child": k, "id": rid, "what": "this BRD's ledger reads covered-by: %s for %s,"
                                   " and no folder under it carries a brd-link.md naming that key and this BRD" % (k, rid)})
    report = []
    claimed_by = {}
    for ckey in sorted(children):
        d, lines = children[ckey]
        entry = {"key": ckey, "claims": None, "inventory": None, "ledger": None, "orphans": None,
                 "unreconcilable": None}
        report.append(entry)
        before = len(mismatches)
        try:
            _s, _e, claims = _claims_block(lines)
        except Refused as e:
            entry["unreconcilable"] = str(e)
            mismatches.append({"child": ckey, "what": "unreconcilable: %s" % e})
            entry["in_step"] = False
            continue
        entry["claims"] = len(claims)
        for r in claims:
            claimed_by.setdefault(r, []).append(ckey)
        mine = target.get(ckey, set())
        for r in sorted(set(claims) - mine, key=_num):
            held = ("reads %s for it" % json.dumps(pledger.value(r, "disposition")) if r in pledger.by_id
                    else "holds no row for it")
            mismatches.append({"child": ckey, "id": r, "what": "%s claims %s, and this BRD's ledger %s" % (ckey, r, held)})
        for r in sorted(mine - set(claims), key=_num):
            mismatches.append({"child": ckey, "id": r, "what": "this BRD's ledger reads covered-by: %s for %s, which"
                               " %s's claims: does not name" % (ckey, r, ckey)})
        try:
            inv = _inventory(d, "%s's inventory" % ckey)
            led = _ledger(os.path.join(d, "coverage-ledger.md"), "%s's ledger" % ckey)
        except Refused as e:
            entry["unreconcilable"] = str(e)
            mismatches.append({"child": ckey, "what": "unreconcilable: %s" % e})
            entry["in_step"] = False
            continue
        entry["inventory"], entry["ledger"] = len(inv.by_id), len(led.by_id)
        cset, iset = set(claims), set(inv.by_id)
        for r in sorted(cset - iset, key=_num):
            mismatches.append({"child": ckey, "id": r, "what": "%s claims %s, and its inventory holds no row for it"
                               % (ckey, r)})
        for r in sorted(iset - cset, key=_num):
            mismatches.append({"child": ckey, "id": r, "what": "%s's inventory holds %s, which its claims: does not"
                               " name" % (ckey, r)})
        for r in sorted(cset - set(led.by_id), key=_num):
            mismatches.append({"child": ckey, "id": r, "what": "%s claims %s, and its ledger holds no row for it"
                               % (ckey, r)})
        orphans = [r for r in led.by_id if r not in cset]
        entry["orphans"] = len(orphans)
        for r in sorted(orphans, key=_num):
            if led.value(r, "disposition") == "unallocated":
                mismatches.append({"child": ckey, "id": r, "what": "%s's ledger holds %s, which it does not claim,"
                                   " still unallocated" % (ckey, r)})
        entry["in_step"] = len(mismatches) == before
    for r, owners in sorted(claimed_by.items(), key=lambda x: _num(x[0])):
        if len(owners) > 1:
            mismatches.append({"child": None, "id": r, "what": "%s is claimed by %s" % (r, ", ".join(owners))})
    return {"in_step": not mismatches, "children": report, "mismatches": mismatches}


# ---- self-test ----

def _put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def _get(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


LEDGER_HEAD = "| id | text | disposition | defects | evidence |\n|---|---|---|---|---|\n"
INV_HEAD = "| id | text | source_anchor | defects |\n|---|---|---|---|\n"


def _parent(tmp, rows, notes=(), document='"source/brd.md"', dispositions=None):
    """A BRD folder at tmp/BRD-K-1-x: its inventory and its ledger, every row unallocated unless given."""
    d = os.path.join(tmp, "BRD-K-1-x")
    fm = "---\nkind: brd\nkey: K-1\n" + ("document: %s\n" % document if document else "") + "---\n\n# Inventory: K-1\n\n"
    inv = fm + INV_HEAD + "".join("|" + "|".join(" %s " % c if c else " " for c in r) + "|\n" for r in rows)
    if notes:
        inv += "\n## Inventory notes\n\n" + "".join(n + "\n" for n in notes)
    _put(os.path.join(d, "brd", "brd-inventory.md"), inv)
    disp = dispositions or {}
    led = "---\nkind: coverage-ledger\nkey: K-1\n---\n\n# Coverage ledger: K-1\n\n" + LEDGER_HEAD + "".join(
        "|" + "|".join(" %s " % c if c else " " for c in (r[0], r[1], disp.get(r[0], "unallocated"), r[3], ""))
        + "|\n" for r in rows)
    _put(os.path.join(d, "coverage-ledger.md"), led)
    return d


ROWS = [
    ("[BR#1]", "The report lists every invoice.", "2. Monthly report", "[DEF#1]"),
    ("[BR#2]", r"Columns: a \| b, and C:\reports\ too", "source/appendix/fields.md › Fields", ""),
    ("[BR#3]", "Fields:<br>- Invoice number<br>- Date", "3. Delivery", "[DEF#2], [DEF#3]"),
    ("[BR#4]", "The monthly report lists all invoices.", "5. Summary", ""),
    ("[BR#5]", "The page shows the count.", "6. Page", ""),
]
NOTES = ["- [BR#2] — split from \"Columns:\"", "- [BR#4] — restates [BR#1]", "- [BR#5] — restates [BR#3]"]


def _refused(fn, *args, want, exc=Refused, **kw):
    try:
        fn(*args, **kw)
    except exc as e:
        assert want in str(e), "refusal %r does not say %r" % (str(e), want)
        return type(e)
    raise AssertionError("not refused; wanted a refusal saying %r" % want)


def _main_with(argv, stdin=""):
    out, err = io.StringIO(), io.StringIO()
    real = sys.stdin
    sys.stdin = io.StringIO(stdin)
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(argv)
    finally:
        sys.stdin = real
    return code, out.getvalue(), err.getvalue()


def _child(tmp, parent, claims, key="K-1-01"):
    d = os.path.join(parent, "PRD-%s-a" % key)
    os.makedirs(d)
    seed(parent, d, key, "K-1", claims)
    return d


def case_rows_reads_decoded_cells_by_disposition_and_cuts_the_first_line(tmp):
    long = "word " * 30 + "end"
    rows_ = ROWS + [("[BR#6]", long, "7. Long", ""), ("[BR#7]", "x" * 130, "8. One word", "")]
    p = _parent(tmp, rows_, dispositions={"[BR#5]": "covered-by: K-1-01"})
    got = rows(p, dispositions=["unallocated"])
    assert [r["id"] for r in got["rows"]] == ["[BR#1]", "[BR#2]", "[BR#3]", "[BR#4]", "[BR#6]", "[BR#7]"], got
    r2 = got["rows"][1]
    assert r2["text"] == r"Columns: a | b, and C:\reports\ too" and r2["source_anchor"] == "source/appendix/fields.md › Fields"
    r3 = got["rows"][2]
    assert r3["text"] == "Fields:\n- Invoice number\n- Date" and r3["first_line"] == "Fields:", r3
    r6 = got["rows"][4]["first_line"]
    assert r6.endswith("…") and len(r6) <= 111 and r6[:-1] == r6[:-1].rstrip() and long.startswith(r6[:-1]), r6
    assert len(r6[:-1]) == 109 and long[109] == " ", (len(r6), r6)
    assert got["rows"][5]["first_line"] == "x" * 110 + "…"
    assert first_line("y" * 110) == "y" * 110 and first_line("a " + "b" * 120) == "a…"
    assert [r["id"] for r in rows(p, dispositions=["covered-by: K-1-0"])["rows"]] == [], "a prefix matched"
    assert [r["id"] for r in rows(p, ids=["[BR#5]"])["rows"]] == ["[BR#5]"]


def case_rows_falls_back_to_the_ledger_for_an_orphan_and_under_ledger_only(tmp):
    p = _parent(tmp, ROWS)
    c = _child(tmp, p, ["[BR#1]", "[BR#2]"])
    inv = os.path.join(c, "brd", "brd-inventory.md")
    _put(inv, "".join(l for l in _get(inv).splitlines(True) if not l.startswith("| [BR#2] |")))
    got = rows(c)
    assert [(r["id"], r["in_inventory"], r["source_anchor"]) for r in got["rows"]] == [
        ("[BR#1]", True, "2. Monthly report"), ("[BR#2]", False, None)], got
    lo = rows(c, ledger_only=True)
    assert lo["inventory"] is False and all(r["source_anchor"] is None for r in lo["rows"])
    os.remove(os.path.join(c, "brd", "brd-inventory.md"))
    assert rows(c)["inventory"] is False


def case_ranges_collapse_consecutive_numbers(tmp):
    got = ranges({"K-1-01": ["[BR#41]", "[BR#3]", "[BR#4]", "[BR#5]", "[BR#45]", "[BR#46]", "[BR#9]"], "K-1-02": []})
    assert got == {"K-1-01": {"count": 7, "ranges": "[BR#3]–[BR#5], [BR#9], [BR#41], [BR#45]–[BR#46]"},
                   "K-1-02": {"count": 0, "ranges": ""}}, got
    for bad, want in (([], "JSON object"), ({"a": ["BR#1"]}, "not a [BR#n]"), ({"a": ["[BR#1]", "[BR#1]"]}, "more than once")):
        _refused(ranges, bad, want=want, exc=InputRefused)


def case_seed_copies_rows_byte_for_byte_with_their_notes_and_seeds_the_ledger(tmp):
    p = _parent(tmp, ROWS, notes=NOTES)
    c = os.path.join(p, "PRD-K-1-01-a")
    os.makedirs(c)
    got = seed(p, c, "K-1-01", "K-1", ["[BR#4]", "[BR#2]", "[BR#1]"])
    assert got == {"written": True, "claims": 3, "notes": 1}, got
    assert _get(os.path.join(c, "brd-link.md")) == (
        '---\nkind: brd\nkey: K-1-01\nparent: K-1\nclaims:\n  - "[BR#1]"\n  - "[BR#2]"\n  - "[BR#4]"\n---\n')
    inv = _get(os.path.join(c, "brd", "brd-inventory.md"))
    pinv = _get(os.path.join(p, "brd", "brd-inventory.md"))
    assert inv.startswith('---\nkind: brd\nkey: K-1-01\nparent: K-1\nsource: "brd/source/brd.md"\n---\n\n# Inventory: K-1-01\n\n')
    for rid in ("[BR#1]", "[BR#2]", "[BR#4]"):
        line = [l for l in pinv.split("\n") if l.startswith("| %s |" % rid)][0]
        assert line + "\n" in inv, rid
    assert "[BR#3]" not in inv.split("## Inventory notes")[0]
    assert inv.endswith("\n## Inventory notes\n\n- [BR#4] — restates [BR#1]\n"), inv
    led = _get(os.path.join(c, "coverage-ledger.md"))
    assert "| [BR#2] | " + ROWS[1][1] + " | unallocated | | |\n" in led, led
    assert "| [BR#1] | The report lists every invoice. | unallocated | [DEF#1] | |\n" in led
    assert led.startswith("---\nkind: coverage-ledger\nkey: K-1-01\n---\n\n# Coverage ledger: K-1-01\n\n")


def case_seed_refuses_an_existing_slice_an_unknown_claim_and_a_missing_document(tmp):
    p = _parent(tmp, ROWS)
    c = _child(tmp, p, ["[BR#1]"])
    before = _get(os.path.join(c, "coverage-ledger.md"))
    assert _refused(seed, p, c, "K-1-01", "K-1", ["[BR#2]"], want="already holds") is Refused
    assert _get(os.path.join(c, "coverage-ledger.md")) == before
    d = os.path.join(p, "PRD-K-1-02-b")
    os.makedirs(d)
    assert _refused(seed, p, d, "K-1-02", "K-1", ["[BR#9]"], want="[BR#9]") is InputRefused
    assert _refused(seed, p, d, "K-1-02", "K-1", [], want="empty") is InputRefused
    assert _refused(seed, p, os.path.join(p, "absent"), "K-1-02", "K-1", ["[BR#1]"], want="does not exist") is Refused
    assert os.listdir(d) == []
    q = _parent(os.path.join(tmp, "q"), ROWS, document=None)
    e = os.path.join(q, "PRD-K-1-03-c")
    os.makedirs(e)
    assert _refused(seed, q, e, "K-1-03", "K-1", ["[BR#1]"], want="--document") is InputRefused
    seed(q, e, "K-1-03", "K-1", ["[BR#1]"], document="source/Customer BRD.md")
    assert 'source: "brd/source/Customer BRD.md"\n' in _get(os.path.join(e, "brd", "brd-inventory.md"))


def case_claim_writes_the_whole_list_in_its_spelling_and_keeps_every_other_line(tmp):
    p = _parent(tmp, ROWS)
    c = _child(tmp, p, ["[BR#1]"])
    link = os.path.join(c, "brd-link.md")
    _put(link, "---\nkind: brd\nkey: K-1-01\nparent: K-1\nclaims: [BR#3, BR#1]\ndepends-on: [K-1-02]\n---\n")
    got = claim(c, "K-1-01", "K-1", ["[BR#2]", "[BR#1]"])
    assert got == {"written": True, "added": ["[BR#2]"], "claims": 3}, got
    assert _get(link) == ('---\nkind: brd\nkey: K-1-01\nparent: K-1\nclaims:\n  - "[BR#1]"\n  - "[BR#2]"\n'
                          '  - "[BR#3]"\ndepends-on: [K-1-02]\n---\n'), _get(link)
    assert claim(c, "K-1-01", "K-1", ["[BR#2]"])["written"] is False
    _put(link, "---\nkind: brd\nkey: K-1-01\nparent: K-1\nclaims:\n- BR#1\n- \"[BR#2]\"\n---\n")
    claim(c, "K-1-01", "K-1", ["[BR#5]"])
    assert '  - "[BR#1]"\n  - "[BR#2]"\n  - "[BR#5]"\n' in _get(link)
    _put(link, "---\nkind: brd\nkey: K-1-01\nparent: K-1\nclaims:\n  - \"[BR#1]\"\n  - notes\n---\n")
    _refused(claim, c, "K-1-01", "K-1", ["[BR#2]"], want="not a [BR#n]")
    _put(link, "---\nkind: brd\nkey: K-1-02\nparent: K-1\nclaims: []\n---\n")
    _refused(claim, c, "K-1-01", "K-1", ["[BR#2]"], want="names key")


def case_disposition_sets_cells_by_id_and_tallies(tmp):
    p = _parent(tmp, ROWS)
    path = os.path.join(p, "coverage-ledger.md")
    before = _get(path)
    got = disposition(path, {"[BR#2]": "covered-by: K-1-01", "[BR#3]": "rejected: [DEF#2]"})
    assert got == {"written": True, "rows": 5, "set": 2, "before": {"unallocated": 5},
                   "after": {"covered-by": 1, "rejected": 1, "unallocated": 3}}, got
    after = _get(path)
    assert after == before.replace("| " + ROWS[1][1] + " | unallocated |", "| " + ROWS[1][1] + " | covered-by: K-1-01 |") \
        .replace("| Fields:<br>- Invoice number<br>- Date | unallocated |", "| Fields:<br>- Invoice number<br>- Date | rejected: [DEF#2] |"), after


def case_disposition_refuses_an_unexpected_row_and_writes_nothing(tmp):
    p = _parent(tmp, ROWS, dispositions={"[BR#1]": "deferred-to: K-1"})
    path = os.path.join(p, "coverage-ledger.md")
    before = _get(path)
    _refused(disposition, path, {"[BR#1]": "covered-by: K-1-01", "[BR#2]": "covered-by: K-1-01"},
             want="[BR#1] reads \"deferred-to: K-1\"", exc=InputRefused)
    assert _get(path) == before
    got = disposition(path, {"[BR#1]": "covered-by: K-1-02"}, expect="deferred-to: K-1")
    assert got["after"] == {"covered-by": 1, "unallocated": 4}, got


def case_disposition_refuses_unallocated_a_bad_value_an_unknown_or_repeated_id(tmp):
    p = _parent(tmp, ROWS)
    path = os.path.join(p, "coverage-ledger.md")
    before = _get(path)
    for mapping, want in (({"[BR#1]": "unallocated"}, "no command writes a row back"),
                          ({"[BR#1]": "covered-by: k-1"}, "not one of the six"),
                          ({"[BR#1]": "covered-by:K-1-01"}, "not one of the six"),
                          ({"[BR#1]": "covered-by: K-1"}, "own key"),
                          ({"[BR#1]": "deferred-to: K-1-01"}, "not to the ledger's own key"),
                          ({"[BR#9]": "covered-here"}, "[BR#9]"),
                          ({"BR#1": "covered-here"}, "not a [BR#n]"),
                          ([], "JSON object")):
        _refused(disposition, path, mapping, want=want, exc=InputRefused)
    _refused(_json, '{"[BR#1]": "covered-here", "[BR#1]": "covered-here"}', "map", want="twice", exc=InputRefused)
    _refused(disposition, path, {}, expect="pending", want="not one of the six", exc=InputRefused)
    assert _get(path) == before
    ok = ["covered-here", "covered-by: K-1-02", "deferred-to: K-1", "rejected: [DEF#4]", "rejected: K-1-02/[CD#3]",
          "superseded-by: [BR#4]"]
    disposition(path, {"[BR#%d]" % (i + 1): v for i, v in enumerate(ok[:5])})
    assert kind_of("superseded-by: [BR#4]") == "superseded-by"


def case_disposition_keeps_every_other_byte_and_an_empty_cell_its_column(tmp):
    p = _parent(tmp, ROWS)
    path = os.path.join(p, "coverage-ledger.md")
    text = _get(path).replace("\n", "\r\n")
    _put(path, text)
    disposition(path, {"[BR#5]": "covered-by: K-1-01"})
    assert _get(path) == text.replace("| The page shows the count. | unallocated | | |",
                                      "| The page shows the count. | covered-by: K-1-01 | | |")


def case_disposition_puts_back_a_withdrawn_row_by_its_recorded_value(tmp):
    p = _parent(tmp, ROWS, dispositions={"[BR#1]": "rejected: [DEF#1]", "[BR#3]": "rejected: K-1/[CD#4]"})
    path = os.path.join(p, "coverage-ledger.md")
    before = _get(path)
    _refused(disposition, path, {"[BR#1]": "covered-here", "[BR#3]": "covered-here"}, expect="rejected: [DEF#1]",
             want="[BR#3] reads \"rejected: K-1/[CD#4]\"", exc=InputRefused)
    _refused(disposition, path, {"[BR#2]": "covered-here"}, expect="rejected: [DEF#1]",
             want="[BR#2] reads \"unallocated\"", exc=InputRefused)
    assert _get(path) == before
    got = disposition(path, {"[BR#1]": "covered-here"}, expect="rejected: [DEF#1]")
    assert got["written"] and got["after"] == {"covered-here": 1, "rejected": 1, "unallocated": 3}, got
    got = disposition(path, {"[BR#3]": "superseded-by: [BR#4]"}, expect="rejected: K-1/[CD#4]")
    assert got["after"] == {"covered-here": 1, "superseded-by": 1, "unallocated": 3}, got
    code, out, err = _main_with(["disposition", "--ledger", path, "--expect", "rejected: [DEF#1]"],
                                '{"[BR#1]": "covered-here"}')
    assert code == 3 and "[BR#1] reads" in err and not out, (code, out, err)


def case_disposition_writes_covered_by_a_sibling_over_a_rejected_row(tmp):
    p = _parent(tmp, ROWS, dispositions={"[BR#1]": "rejected: [DEF#1]"})
    path = os.path.join(p, "coverage-ledger.md")
    _put(path, _get(path).replace("key: K-1\n", "key: K-1-01\n", 1))
    got = disposition(path, {"[BR#1]": "covered-by: K-1-02"}, expect="rejected: [DEF#1]")
    assert got["written"] and got["after"] == {"covered-by": 1, "unallocated": 4}, got
    assert "| covered-by: K-1-02 |" in _get(path)


def case_reconcile_adds_and_withdraws_and_writes_the_orphan_disposition(tmp):
    p = _parent(tmp, ROWS, notes=NOTES)
    c = _child(tmp, p, ["[BR#1]", "[BR#2]", "[BR#3]"])
    b = _child(tmp, p, ["[BR#5]"], key="K-1-02")
    disposition(os.path.join(p, "coverage-ledger.md"),
                {"[BR#1]": "covered-by: K-1-01", "[BR#4]": "covered-by: K-1-01", "[BR#2]": "covered-by: K-1-02",
                 "[BR#3]": "deferred-to: K-1", "[BR#5]": "covered-by: K-1-02"})
    got = reconcile(p, c, "K-1-01", "K-1")
    assert got["written"] and got["added"] == ["[BR#4]"] and got["withdrawn"] == ["[BR#2]", "[BR#3]"], got
    assert got["seeded"] == ["[BR#4]"] and got["orphaned"] == [
        {"id": "[BR#2]", "disposition": "covered-by: K-1-02"}, {"id": "[BR#3]", "disposition": "covered-by: K-1"}], got
    link = _get(os.path.join(c, "brd-link.md"))
    assert 'claims:\n  - "[BR#1]"\n  - "[BR#4]"\n---\n' in link, link
    inv = _get(os.path.join(c, "brd", "brd-inventory.md"))
    assert "| [BR#2] |" not in inv and "| [BR#4] | The monthly report lists all invoices. |" in inv
    assert inv.endswith("## Inventory notes\n\n- [BR#4] — restates [BR#1]\n"), inv
    led = _get(os.path.join(c, "coverage-ledger.md"))
    ids = [l.split(" | ")[0][2:] for l in led.split("\n") if l.startswith("| [BR#")]
    assert ids == ["[BR#1]", "[BR#2]", "[BR#3]", "[BR#4]"], ids
    assert "| covered-by: K-1-02 |" in led and "| covered-by: K-1 |" in led
    again = reconcile(p, c, "K-1-01", "K-1")
    assert again["written"] is False and again["added"] == [], again
    assert check(p, "K-1")["in_step"] is False, "the sibling is still out of step"
    got = reconcile(p, b, "K-1-02", "K-1")
    assert got["added"] == ["[BR#2]"] and got["seeded"] == ["[BR#2]"] and got["withdrawn"] == [], got
    assert check(p, "K-1")["in_step"] is True, check(p, "K-1")


def case_reconcile_leaves_a_terminal_row_standing_and_reports_it(tmp):
    p = _parent(tmp, ROWS)
    c = _child(tmp, p, ["[BR#1]", "[BR#2]"])
    cled = os.path.join(c, "coverage-ledger.md")
    disposition(cled, {"[BR#1]": "deferred-to: K-1-01"})
    _put(cled, _get(cled).replace("| [DEF#1] | |\n", "| [DEF#1] | |\n| [BR#4] | x | covered-here | | |\n"))
    disposition(os.path.join(p, "coverage-ledger.md"), {"[BR#1]": "covered-by: K-1-02", "[BR#2]": "covered-by: K-1-01",
                                                         "[BR#4]": "covered-by: K-1-01"})
    got = reconcile(p, c, "K-1-01", "K-1")
    assert got["withdrawn"] == ["[BR#1]"] and got["orphaned"] == [], got
    assert got["left_standing"] == [{"id": "[BR#4]", "disposition": "covered-here"}] and got["seeded"] == [], got
    assert "| deferred-to: K-1-01 |" in _get(cled)


def case_reconcile_reports_a_claimed_row_its_own_ledger_gives_away(tmp):
    p = _parent(tmp, ROWS)
    c = _child(tmp, p, ["[BR#1]"])
    disposition(os.path.join(c, "coverage-ledger.md"), {"[BR#1]": "covered-by: K-1-02"})
    disposition(os.path.join(p, "coverage-ledger.md"), {"[BR#1]": "covered-by: K-1-01"})
    got = reconcile(p, c, "K-1-01", "K-1")
    assert got["written"] is False and got["conflicts"] == [{"id": "[BR#1]", "disposition": "covered-by: K-1-02"}], got


def case_reconcile_refuses_a_parent_row_the_orphan_table_has_no_entry_for(tmp):
    p = _parent(tmp, ROWS)
    c = _child(tmp, p, ["[BR#1]"])
    before = [_get(os.path.join(c, f)) for f in ("brd-link.md", "coverage-ledger.md")]
    _refused(reconcile, p, c, "K-1-01", "K-1", want="orphan table")
    assert [_get(os.path.join(c, f)) for f in ("brd-link.md", "coverage-ledger.md")] == before
    os.remove(os.path.join(c, "coverage-ledger.md"))
    _refused(reconcile, p, c, "K-1-01", "K-1", want="missing")


def case_check_reports_every_mismatch_and_writes_nothing(tmp):
    p = _parent(tmp, ROWS)
    a = _child(tmp, p, ["[BR#1]", "[BR#2]"])
    b = _child(tmp, p, ["[BR#2]", "[BR#3]"], key="K-1-02")
    disposition(os.path.join(p, "coverage-ledger.md"),
                {"[BR#1]": "covered-by: K-1-01", "[BR#2]": "covered-by: K-1-01", "[BR#3]": "covered-by: K-1-02",
                 "[BR#4]": "covered-by: K-1-09"})
    files = [os.path.join(dp, *fn) for dp in (p, a, b)
             for fn in (("brd-link.md",), ("coverage-ledger.md",), ("brd", "brd-inventory.md"))
             if os.path.exists(os.path.join(dp, *fn))]
    snapshot = {f: _get(f) for f in files}
    got = check(p, "K-1")
    whats = [m["what"] for m in got["mismatches"]]
    assert got["in_step"] is False
    assert any("covered-by: K-1-09" in w for w in whats), whats
    assert any("K-1-02 claims [BR#2]" in w for w in whats), whats
    assert any("[BR#2] is claimed by K-1-01, K-1-02" in w for w in whats), whats
    assert {f: _get(f) for f in files} == snapshot, "check wrote a file"
    os.remove(os.path.join(b, "brd", "brd-inventory.md"))
    got = check(p, "K-1")
    assert [c["unreconcilable"] is not None for c in got["children"]] == [False, True], got["children"]
    _put(os.path.join(p, "PRD-K-1-05-z", "brd-link.md"), "---\nkind: brd\nkey: K-1-05\n")
    got = check(p, "K-1")
    assert any(m.get("position") == 3 for m in got["mismatches"]), got["mismatches"]
    _put(os.path.join(p, "PRD-K-1-07-x", "brd-link.md"),
         '---\nkind: brd\nkey: K-1-07\nparent: K-1\nclaims: ["[BR#1]",\n  "[BR#2]"]\n---\n')
    got = check(p, "K-1")
    seven = [c for c in got["children"] if c["key"] == "K-1-07"]
    assert seven and seven[0]["unreconcilable"] and "does not read whole" in seven[0]["unreconcilable"], seven
    _put(os.path.join(p, "PRD-K-1-06-y", "brd-link.md"), "---\nkind: brd\nparent: K-1\nclaims: []\n---\n")
    got = check(p, "K-1")
    assert any(m.get("position") == 4 and "no key" in m["what"] for m in got["mismatches"]), got["mismatches"]


def case_check_reports_an_orphan_row_left_unallocated(tmp):
    p = _parent(tmp, ROWS)
    c = _child(tmp, p, ["[BR#1]", "[BR#2]"])
    disposition(os.path.join(p, "coverage-ledger.md"), {"[BR#1]": "covered-by: K-1-01", "[BR#2]": "deferred-to: K-1"})
    claim_path = os.path.join(c, "brd-link.md")
    _put(claim_path, _get(claim_path).replace('  - "[BR#2]"\n', ""))
    inv = os.path.join(c, "brd", "brd-inventory.md")
    _put(inv, "".join(l for l in _get(inv).splitlines(True) if not l.startswith("| [BR#2] |")))
    got = check(p, "K-1")
    assert [m["what"] for m in got["mismatches"]] == ["K-1-01's ledger holds [BR#2], which it does not claim, still"
                                                      " unallocated"], got


def case_the_cli_reports_refuses_and_names_no_path(tmp):
    p = _parent(tmp, ROWS)
    path = os.path.join(p, "coverage-ledger.md")
    code, out, err = _main_with(["disposition", "--ledger", path], '{"[BR#1]": "covered-by: K-1-01"}')
    assert code == 0 and json.loads(out)["after"] == {"covered-by": 1, "unallocated": 4}, (code, out, err)
    for argv, stdin, want_code, want in (
        (["disposition", "--ledger", path], '{"[BR#1]": "covered-by: K-1-01"}', 3, "split-rows: [BR#1] reads"),
        (["disposition", "--ledger", path], '{"[BR#2]": "unallocated"}', 3, "split-rows: the value"),
        (["disposition", "--ledger", path], "not json", 3, "split-rows: the map"),
        (["disposition", "--ledger", os.path.join(tmp, "absent.md")], "{}", 2, "split-rows: the ledger is missing"),
        (["rows", "--brd", os.path.join(tmp, "absent")], "", 2, "split-rows: the ledger is missing"),
        (["ranges"], '{"a": ["[BR#2]", "[BR#1]"]}', 0, ""),
        (["seed", "--parent", p, "--child", os.path.join(p, "none"), "--key", "K-1-01", "--parent-key", "K-1"],
         '["[BR#1]"]', 2, "does not exist"),
        (["check", "--brd", p, "--key", "k-1"], "", 3, "not a key"),
    ):
        code, out, err = _main_with(argv, stdin)
        assert code == want_code and want in err, (argv, code, out, err)
        assert tmp not in out + err, "printed a path"
        if code:
            assert not out and err.count("\n") == 1, (out, err)
    code, out, err = _main_with(["ranges"], '{"a": ["[BR#2]", "[BR#1]"]}')
    assert json.loads(out) == {"a": {"count": 2, "ranges": "[BR#1]–[BR#2]"}}, out


def case_a_failed_write_leaves_the_file_untouched(tmp):
    p = _parent(tmp, ROWS)
    path = os.path.join(p, "coverage-ledger.md")
    os.chmod(path, 0o640)
    before = _get(path)
    names = sorted(os.listdir(p))

    def fails_midway(fh, text):
        fh.write(text[: len(text) // 2])
        raise OSError(28, "No space left on device")

    def fails_on_replace(src, dst):
        raise OSError(5, "Input/output error")

    for name, broken in (("_write_body", fails_midway), ("_replace", fails_on_replace)):
        real = globals()[name]
        globals()[name] = broken
        try:
            code, out, err = _main_with(["disposition", "--ledger", path], '{"[BR#1]": "covered-here"}')
        finally:
            globals()[name] = real
        assert code == 2 and "cannot write the ledger" in err and tmp not in err, (name, code, err)
        assert _get(path) == before and sorted(os.listdir(p)) == names, name
    disposition(path, {"[BR#1]": "covered-here"})
    assert os.stat(path).st_mode & 0o777 == 0o640


def _tree(*dirs):
    """{path: bytes} of every file under the given folders."""
    out = {}
    for d in dirs:
        for r, _ds, names in os.walk(d):
            for n in names:
                with open(os.path.join(r, n), "rb") as fh:
                    out[os.path.join(r, n)] = fh.read()
    return out


def _fail_once(endswith):
    """A stand-in for _replace that fails the first rename onto a path ending so, and no other."""
    state = {"left": 1}

    def replace(src, dst):
        if dst.endswith(endswith) and state["left"]:
            state["left"] -= 1
            raise OSError(5, "Input/output error")
        return os.replace(src, dst)
    return replace


def case_every_refusal_of_reconcile_seed_and_claim_leaves_every_file_byte_identical(tmp):
    p = _parent(tmp, ROWS, notes=NOTES)
    c = _child(tmp, p, ["[BR#1]", "[BR#2]"])
    disposition(os.path.join(p, "coverage-ledger.md"), {"[BR#1]": "covered-by: K-1-01", "[BR#4]": "covered-by: K-1-01",
                                                         "[BR#2]": "deferred-to: K-1"})
    inv = os.path.join(c, "brd", "brd-inventory.md")
    good = _get(inv)
    rc = ["reconcile", "--parent", p, "--child", c, "--key", "K-1-01", "--parent-key", "K-1"]
    # a check that used to run after the ledger was written: lines after the table that are not notes
    _put(inv, good + "\nA hand note.\n")
    before = _tree(p)
    code, out, err = _main_with(rc)
    assert code == 2 and "not its notes" in err and _tree(p) == before, (code, err)
    _put(inv, good)
    before = _tree(p)
    for argv, want in ((rc[:-1] + ["k-1"], 3),):
        code, out, err = _main_with(argv)
        assert code == want and _tree(p) == before, (argv, code, err)
    # a write that fails after the ledger is written puts the ledger back
    real = globals()["_replace"]
    globals()["_replace"] = _fail_once("brd-inventory.md")
    try:
        code, out, err = _main_with(rc)
    finally:
        globals()["_replace"] = real
    assert code == 2 and "cannot write the slice's inventory" in err and _tree(p) == before, (code, err)
    assert reconcile(p, c, "K-1-01", "K-1")["written"] is True
    # seed: an existing slice, an unknown claim, and a write that fails on its second file
    d = os.path.join(p, "PRD-K-1-02-b")
    os.makedirs(d)
    sd = ["seed", "--parent", p, "--child", d, "--key", "K-1-02", "--parent-key", "K-1"]
    before = _tree(p)
    for argv, stdin, want in ((sd, '["[BR#9]"]', 3), (sd, '"[BR#1]"', 3), (sd[:-2] + ["--parent-key", "k"], '["[BR#1]"]', 3),
                              (["seed", "--parent", p, "--child", c, "--key", "K-1-01", "--parent-key", "K-1"],
                               '["[BR#1]"]', 2)):
        code, out, err = _main_with(argv, stdin)
        assert code == want and _tree(p) == before and os.listdir(d) == [], (argv, code, err)
    globals()["_replace"] = _fail_once("brd-inventory.md")
    try:
        code, out, err = _main_with(sd, '["[BR#3]"]')
    finally:
        globals()["_replace"] = real
    assert code == 2 and _tree(p) == before and os.listdir(d) == [], (code, err, os.listdir(d))
    # claim: a list it cannot read whole, and an id list that is not one
    cl = ["claim", "--child", c, "--key", "K-1-01", "--parent-key", "K-1"]
    for stdin in ('["BR#2"]', '{"[BR#2]": 1}', "not json"):
        code, out, err = _main_with(cl, stdin)
        assert code == 3 and _tree(p) == before, (stdin, code, err)
    link = os.path.join(c, "brd-link.md")
    _put(link, '---\nkind: brd\nkey: K-1-01\nparent: K-1\nclaims: ["[BR#1]",\n  "[BR#4]"]\n---\n')
    before = _tree(p)
    code, out, err = _main_with(cl, '["[BR#5]"]')
    assert code == 2 and _tree(p) == before, (code, err)


def case_seed_on_an_unwritable_brd_leaves_no_half_made_slice(tmp):
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        return  # root writes through any mode, so the case cannot be made here
    p = _parent(tmp, ROWS)
    d = os.path.join(p, "PRD-K-1-01-a")
    os.makedirs(os.path.join(d, "brd"))
    os.chmod(os.path.join(d, "brd"), 0o500)
    try:
        code, out, err = _main_with(["seed", "--parent", p, "--child", d, "--key", "K-1-01", "--parent-key", "K-1"],
                                    '["[BR#1]"]')
        assert code == 2 and "cannot write the slice's inventory" in err, (code, err)
        assert sorted(os.listdir(d)) == ["brd"] and os.listdir(os.path.join(d, "brd")) == [], os.listdir(d)
    finally:
        os.chmod(os.path.join(d, "brd"), 0o700)


def case_a_claims_list_not_read_whole_is_refused_and_never_written(tmp):
    p = _parent(tmp, ROWS)
    c = _child(tmp, p, ["[BR#1]"])
    link = os.path.join(c, "brd-link.md")
    head = "---\nkind: brd\nkey: K-1-01\nparent: K-1\n"
    for body, want in (('claims: [\n  "[BR#1]",\n  "[BR#2]"\n]\n', "not closed"),
                       ('claims: ["[BR#1]",\n  "[BR#2]"]\n', "not closed"),
                       ('claims:\n  - "[BR#1]"\n  # a comment\n', "no entry"),
                       ('claims:\n  - "[BR#1]"\n]\n', "continues it"),
                       ("claims:\n", "names no list"),
                       ('claims: [] # none\n', "not closed"),
                       ('claims:\n  - "[BR#1]", "[BR#2]"\n', "not a [BR#n]")):
        _put(link, head + body + "---\n")
        before = _get(link)
        _refused(claim, c, "K-1-01", "K-1", ["[BR#3]"], want=want)
        assert _get(link) == before, body
    for body, ids in (('claims: [BR#2, BR#1]\n', ["[BR#1]", "[BR#2]", "[BR#3]"]),
                      ("claims: []\n", ["[BR#3]"]),
                      ("claims:\n- BR#1\n- '[BR#2]'\n- [BR#4]\n", ["[BR#1]", "[BR#2]", "[BR#3]", "[BR#4]"])):
        _put(link, head + body + "depends-on: [K-1-02]\n---\n")
        claim(c, "K-1-01", "K-1", ["[BR#3]"])
        assert _get(link) == head + _claims_text(ids, "\n") + "depends-on: [K-1-02]\n---\n", _get(link)


def case_an_argument_error_is_one_line_on_stderr_and_exit_3(tmp):
    for argv in (["disposition"], ["rows"], ["seed", "--parent", tmp], ["nonesuch"], [], ["check", "--brd", tmp, "--x"]):
        code, out, err = _main_with(argv)
        assert code == 3 and not out and err.startswith("split-rows: ") and err.count("\n") == 1, (argv, code, out, err)


def case_the_first_line_is_stripped_before_it_is_cut(tmp):
    assert first_line("   " + "z" * 120) == "z" * 110 + "…"
    assert first_line("  short line  \nsecond") == "short line"
    assert first_line("\t" + "a " * 60) == ("a " * 55).rstrip() + "…"
    assert first_line("a" * 110 + " b") == "a" * 110 + "…"
    assert first_line("a" * 100 + "     " + "b" * 20) == "a" * 100 + "…"


def case_select_resolves_ids_and_ranges_against_the_set(tmp):
    s = ["[BR#3]", "[BR#4]", "[BR#7]", "[BR#41]", "[BR#45]"]
    got = select({"set": s, "answer": "[BR#3]–[BR#41], [BR#45]"})
    assert got == {"held": s, "count": 5, "ranges": "[BR#3]–[BR#4], [BR#7], [BR#41], [BR#45]", "unresolved": []}, got
    assert select({"set": s, "answer": "[BR#4]-[BR#7] and BR#45"})["held"] == ["[BR#4]", "[BR#7]", "[BR#45]"]
    assert select({"set": s, "answer": "[BR#40]..[BR#3]"})["held"] == ["[BR#3]", "[BR#4]", "[BR#7]"]
    got = select({"set": s, "answer": "[BR#5], [BR#8]–[BR#40], the login rows"})
    assert got["held"] == [] and got["unresolved"] == ["[BR#5]", "[BR#8]–[BR#40]", "the", "login", "rows"], got
    assert select({"set": s, "answer": ""}) == {"held": [], "count": 0, "ranges": "", "unresolved": []}
    for bad in ({"set": s}, {"set": ["BR#1"], "answer": ""}, [], {"set": s, "answer": 3}):
        _refused(select, bad, want="", exc=InputRefused)
    code, out, err = _main_with(["select"], json.dumps({"set": s, "answer": "[BR#41]"}))
    assert code == 0 and json.loads(out)["held"] == ["[BR#41]"], (code, out, err)


def case_a_frontmatter_after_a_byte_order_mark_still_guards_the_ledgers_own_key(tmp):
    p = _parent(tmp, ROWS)
    path = os.path.join(p, "coverage-ledger.md")
    _put(path, "﻿" + _get(path))
    before = _get(path)
    _refused(disposition, path, {"[BR#1]": "covered-by: K-1"}, want="own key", exc=InputRefused)
    assert _get(path) == before
    disposition(path, {"[BR#1]": "covered-by: K-1-01"})
    assert _get(path).startswith("﻿---\n")


def case_claim_with_an_empty_list_reads_the_list_whole_and_writes_nothing(tmp):
    # /brd-split Phase 0 step 9 holds each child's claims: list to the reader this way, before anything is written
    p = _parent(tmp, ROWS)
    c = _child(tmp, p, ["[BR#1]", "[BR#2]"])
    link = os.path.join(c, "brd-link.md")
    before, stat = _get(link), os.stat(link)
    argv = ["claim", "--child", c, "--key", "K-1-01", "--parent-key", "K-1"]
    code, out, err = _main_with(argv, "[]")
    assert code == 0 and json.loads(out) == {"written": False, "added": [], "claims": 2}, (code, out, err)
    assert _get(link) == before and os.stat(link).st_mtime_ns == stat.st_mtime_ns
    _put(link, before.replace('claims:\n  - "[BR#1]"\n  - "[BR#2]"\n', 'claims: ["[BR#1]",\n  "[BR#2]"]\n'))
    before = _get(link)
    code, out, err = _main_with(argv, "[]")
    assert code == 2 and "does not read whole" in err and _get(link) == before, (code, err)


def case_the_split_is_ledger_evidences_own(tmp):
    assert _split is _LE._split and _name is _LE._name, "a second split"
    row = "| [BR#1] | ends \\ | unallocated | | |"
    assert len(_split(row)[1]) == 5


def selftest():
    if LOAD_ERROR:
        print("FAIL " + LOAD_ERROR)
        return 1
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


class _Parser(argparse.ArgumentParser):
    """An argument error is the caller's own input: one line on stderr and exit 3, as every refusal."""

    def error(self, message):
        raise InputRefused(message)


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    parser = _Parser(prog="split-rows.py", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("rows")
    r.add_argument("--brd", required=True)
    r.add_argument("--disposition", action="append", default=[])
    r.add_argument("--id", action="append", default=[])
    r.add_argument("--ledger-only", action="store_true")
    sub.add_parser("ranges")
    sub.add_parser("select")
    for name in ("seed", "reconcile"):
        s = sub.add_parser(name)
        s.add_argument("--parent", required=True)
        s.add_argument("--child", required=True)
        s.add_argument("--key", required=True)
        s.add_argument("--parent-key", required=True)
        if name == "seed":
            s.add_argument("--document")
    c = sub.add_parser("claim")
    c.add_argument("--child", required=True)
    c.add_argument("--key", required=True)
    c.add_argument("--parent-key", required=True)
    d = sub.add_parser("disposition")
    d.add_argument("--ledger", required=True)
    d.add_argument("--expect", default="unallocated")
    k = sub.add_parser("check")
    k.add_argument("--brd", required=True)
    k.add_argument("--key", required=True)
    try:
        args = parser.parse_args(argv)
        if LOAD_ERROR:
            raise Refused(LOAD_ERROR)
        if args.command == "rows":
            for v in args.disposition:
                _check_value(v, "--disposition", True)
            _id_list(args.id, "--id list")
            result = rows(args.brd, args.disposition, args.id, args.ledger_only)
        elif args.command == "ranges":
            result = ranges(_json(sys.stdin.read(), "sets"))
        elif args.command == "select":
            result = select(_json(sys.stdin.read(), "input"))
        elif args.command == "seed":
            result = seed(args.parent, args.child, args.key, args.parent_key, _json(sys.stdin.read(), "claims list"),
                          args.document)
        elif args.command == "claim":
            result = claim(args.child, args.key, args.parent_key, _json(sys.stdin.read(), "id list"))
        elif args.command == "reconcile":
            result = reconcile(args.parent, args.child, args.key, args.parent_key)
        elif args.command == "disposition":
            result = disposition(args.ledger, _json(sys.stdin.read(), "map"), args.expect)
        else:
            result = check(args.brd, args.key)
        print(json.dumps(result, ensure_ascii=False))
    except InputRefused as e:
        print("split-rows: %s" % e, file=sys.stderr)
        return 3
    except Refused as e:
        print("split-rows: %s" % e, file=sys.stderr)
        return 2
    except (OSError, UnicodeError) as e:
        print("split-rows: %s" % type(e).__name__, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
