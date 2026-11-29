---
name: origin-url
description: Prints a git repository's origin URL with every credential in it stripped, by workflows-core's one redaction rule, for a command in another plugin that records or prints that URL.
user-invocable: false
allowed-tools: Bash
---

# origin-url — a repository's origin URL, with no credential in it

The argument is one repository's absolute path. A command in another plugin that records or prints a repository's `origin` URL takes it from this skill, never from `git remote get-url origin` directly: that URL can carry a credential — a token in its user part, or one a `url.<base>.insteadOf` setting injects, which `get-url` prints expanded — and the rule that strips it is `scripts/specs-git.py`'s `redact-url`, which the command's own `${CLAUDE_PLUGIN_ROOT}` cannot name, since it names the command's own plugin. This text is what your run executes: it reads nothing more.

## The call

Make one Bash call, `<path>` single-quoted, each `'` it holds written `'\''`:

```bash
git -c safe.bareRepository=explicit -C '<path>' remote get-url origin 2>/dev/null | python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specs-git.py" redact-url || printf 'unknown\n'
```

`redact-url` strips everything after a `<scheme>://` URL's `://` through the last `@` it holds, keeps an `ssh://` URL's plain login name where that is its one `@` and an scp-like `<user>@<host>:<path>`'s user where that is a plain login name, each an SSH login name, keeps a path, and prints `none` where `get-url` printed nothing. It is the rule every value of origin's URL this family prints whole, writes, records or commits takes (`workflows-core:session-hygiene` §7), so what this call prints compares equal to what `workflows-core`'s own references print of the same origin.

## What it prints

- **A URL** — the repository's `origin`, redacted. Record it, or print it, as it stands.
- **`none`** — the repository has no `origin`, or git cannot read the path as one. Record no origin, as for a clone without one.
- **`unknown`** — the helper could not run, or refused a URL holding a line break, so the origin could not be read. Record what your command records where this skill cannot run — never `git remote get-url origin`'s output, which can carry the credential.
