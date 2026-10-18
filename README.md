> **Archived October 17, 2026.** Canonical copy: `skills/visitor-audit-lite/` in [dev-rigor-stack-lite](https://github.com/scottconverse/dev-rigor-stack-lite), which is a newer and longer rewrite of this skill and its `check_links.py`. Eight sentences from this repo's rule text have no counterpart in the rewrite (the must-be-200 final status, the GitHub Pages `/docs` publish-root trap, the adversarial-auditor line, and the trigger phrases among them); they remain readable here and are not lost. Install from -lite. This repository is read-only; history and issues are preserved.

# visitor-audit

**A Claude skill that checks your project's public pages the way a real first-time
visitor experiences them — before you announce anything.**

[Install](#install) · [User manual](https://scottconverse.github.io/visitor-audit/manual.html) · [Landing page](https://scottconverse.github.io/visitor-audit/) · [Discussions](https://github.com/scottconverse/visitor-audit/discussions)

---

## For everyone (the plain-English version)

You finish a website, a README, or a release page. Your tests pass. Everything looks
done from where you sit. Then a stranger clicks through it and hits a dead link, an old
version number, or a sentence only your team understands.

That happens because developers verify work with *developer* checks: "did my change
land?", "is the build green?". Those checks never answer the question a visitor cares
about: **does the thing actually work for the person it's for?**

`visitor-audit` makes Claude act like that stranger. Point it at your project and it:

1. **Reads every public page top to bottom, as published** — not the source files, the
   real live pages — and flags stale claims, leftover placeholders, insider jargon,
   garbled characters, and links that don't look like links.
2. **Clicks every single link and counts them** — so "I checked the links" becomes
   "138 links checked, 135 OK, 3 broken", with the broken ones listed.

You get a findings report ranked by severity: what would stop a visitor cold, what
looks broken, what's just polish. Fix things, redeploy, and it re-checks the *live*
site — because until the published page is clean, the job isn't done.

**Origin story:** this skill exists because a real project shipped a landing page with
seven dead documentation links while the automated checks were green the whole time. A
human visitor caught it. Now this catches it first.

## For developers (the technical version)

`visitor-audit` is an [Agent Skill](https://code.claude.com/docs/en/skills) for Claude
Code / Cowork. It packages an audit protocol (SKILL.md) plus a stdlib-only Python link
checker (`scripts/check_links.py`).

### Architecture

```mermaid
flowchart TD
    A[User: 'visitor audit' / 'is this actually done?'] --> B[Claude loads SKILL.md]
    B --> C[Discover public surfaces:<br/>site, README, releases, docs, posts]
    C --> D{One auditor per surface,<br/>in parallel}
    D --> E[Job 1: full rendered read<br/>stale claims, jargon, mojibake,<br/>placeholders, invisible links]
    D --> F[Job 2: check_links.py<br/>every link, counted,<br/>publish-root-aware]
    E --> G[Findings: blocker / major / minor / nit<br/>confirmed vs suspected]
    F --> G
    G --> H[Fix loop: patch, deploy,<br/>re-audit the LIVE surface]
```

### The link checker

```
python scripts/check_links.py <URL | file.md | file.html> [--base PUBLISH_ROOT] [--json]
```

- Extracts links from rendered HTML (`<a href>`) or markdown, dedupes, skips
  `mailto:`/`#anchors`/`javascript:`.
- Resolves relative links against `--base` — **the publish root, not the repo root**.
  This is the classic GitHub Pages trap: the site publishes `/docs`, so `../FILE.md`
  on a published page escapes the site root and 404s even though the same link works
  when browsing the repo.
- HEAD with GET fallback, parallel (8 workers), follows redirects, treats HTTP 429 as
  "rate-limited/unconfirmed" (one polite retry) rather than broken.
- Exit code 0 = no broken links; `--json` for machine-readable output;
  `--self-test` runs the built-in offline checks.

No dependencies beyond Python 3.8+ stdlib.

### What the model does that the script can't

The script proves reachability. The model does the judgment half: establishing the
canonical facts first (current version, features — from the release page/changelog) and
auditing claims against them; catching bug history dressed up as marketing copy;
flagging links that resolve but land somewhere unhelpful; spotting affordance problems
(a link styled like body text is a dead link to a visitor, whatever curl says).

## Install

**Claude Code / Cowork (Windows PowerShell):**

```powershell
iwr -useb https://raw.githubusercontent.com/scottconverse/visitor-audit/main/install.ps1 | iex
```

**Claude Code (macOS / Linux):**

```bash
curl -fsSL https://raw.githubusercontent.com/scottconverse/visitor-audit/main/install.sh | bash
```

Both copy `SKILL.md` + `scripts/check_links.py` into `~/.claude/skills/visitor-audit/`.
Re-run to update. Uninstall by deleting that folder.

**Manual:** clone this repo and copy `SKILL.md` and `scripts/` into
`~/.claude/skills/visitor-audit/`.

**claude.ai:** download `visitor-audit.skill` from the
[latest release](https://github.com/scottconverse/visitor-audit/releases/latest) and
upload it in Settings → Capabilities → Skills.

## Use

Say any of these to Claude:

- `/visitor-audit` or "run a visitor audit"
- "audit the public surfaces"
- "click through everything"
- "is this actually done?"

Point it at a repo, a site, a release, or a draft file plus the URL where it will be
published. It discovers the surfaces, audits all of them, and reports findings with
per-surface link counts.

## License

[MIT](LICENSE) © 2026 Scott Converse
