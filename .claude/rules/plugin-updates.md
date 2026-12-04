---
paths:
  - "**"
---

# Plugin updates

Loaded when any file is read (`paths: "**"`), as near to always-on as a rules file comes: it was always-on in `CLAUDE.md`. Moved out of `CLAUDE.md` to keep it under its 36,000-character warning; evidence is in `docs/maintainers/rationale.md`.

## Updating installed plugins after editing

After pushing an edit, update the affected plugin on each machine so Claude Code picks up the new content:

```bash
claude plugin update dev-workflows@shipwright
claude plugin update product-workflows@shipwright
claude plugin update docs-workflows@shipwright
claude plugin update workflows-core@shipwright
claude plugin update security-workflows@shipwright
```

- **`claude plugin update` requires a restart to apply** — the CLI says so itself.
- **There is no `claude plugin reinstall`.** The verb is `update`. Verify a command against `claude plugin --help` before writing it into `CLAUDE.md` or `.claude/rules/` — agents run what those files say, and a command that does not exist fails in a way that looks like a broken plugin. ([why](../../docs/maintainers/rationale.md#plugin-update-cli))
- **Which plugins must be updated together is in `.claude/rules/plugin-updates-coupling.md` and, for releases up to `workflows-core` 1.107.5, `.claude/rules/plugin-updates-coupling-history-9.md` (1.107.5), `.claude/rules/plugin-updates-coupling-history-8.md` (1.106.0 to 1.107.4), `.claude/rules/plugin-updates-coupling-history-7.md` (1.101.0 to 1.105.0), `.claude/rules/plugin-updates-coupling-history-6.md` (1.98.0 to 1.100.6), `.claude/rules/plugin-updates-coupling-history-5.md` (1.92.0 to 1.97.0), `.claude/rules/plugin-updates-coupling-history-4.md` (1.84.0 to 1.91.1), `.claude/rules/plugin-updates-coupling-history-3.md` (1.75.0 to 1.83.1), `.claude/rules/plugin-updates-coupling-history-2.md` (1.59.0 to 1.74.0) and `.claude/rules/plugin-updates-coupling-history.md` (up to 1.58.0)** — one bullet per release pair, saying what breaks when one side is older. **Read all ten before writing an update command for someone to run**, and name every plugin a bullet couples to the one you update; all ten also load when a `plugin.json`, `.claude-plugin/marketplace.json` or plugin `CHANGELOG.md` is read, where a version is bumped and its bullet written.
- **Update the plugin that holds the file you edited — not the one whose workflow you were thinking about.** An update re-fetches exactly one plugin: the shared references, shared agents and family-meta commands are `workflows-core`'s, the product-definition commands and their agents and references `product-workflows`'s, the documentation commands `docs-workflows`'s, the security scan and its `register.py` `security-workflows`'s. Otherwise the run picks up the old content and the change looks like it did not land.
- **`claude plugin marketplace update <marketplace>` does NOT update installed plugins.** It refreshes the *catalogue* — what the marketplace advertises — which is what makes a newly added plugin installable. An already-installed plugin stays at the version it was installed at. Use `claude plugin update` per plugin, or the `/plugins` interface (next bullet). ([why](../../docs/maintainers/rationale.md#plugin-update-cli))
- **The `/plugins` interface inside Claude Code upgrades what is already installed**, and **AutoUpdate** is settable per plugin there, after which nothing above is needed. This is a human step: an agent cannot drive that interface, so it uses the per-plugin `update` command.
- **A renamed plugin blocks marketplace update entirely** — not just its own, but every plugin from that marketplace. The remedy is to remove the marketplace and its plugins and reinstall from scratch (`claude plugin marketplace remove`, then `add`, then install each plugin), and the cost lands on every user, so weigh it before renaming one.
- `claude plugin validate <path>` validates a plugin or marketplace manifest, or the skills, agents and commands in a directory — a local pre-flight cheaper than a failed install. `claude plugin tag [path]` creates a `{name}--v{version}` git tag for a plugin release, **validating that `plugin.json` and any enclosing marketplace entry agree**, as `scripts/validate-catalog.py` also asserts — the last place to catch a disagreement.
