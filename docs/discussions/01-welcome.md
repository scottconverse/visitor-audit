# Welcome — what visitor-audit is and how to use it

Hi, I'm Scott. Thanks for stopping by.

**visitor-audit** is a Claude skill that checks a project's public pages the way a
first-time visitor experiences them — every page read in full as published, every link
clicked and counted — before you announce anything.

It exists because of a very specific afternoon: a landing page shipped with **seven dead
documentation links** while CI was green the whole time. The links worked when browsing
the repo; the published site had a different root, so every one of them 404'd for real
visitors. A human caught it. The checks never would have.

## Try it

Windows (PowerShell):

```powershell
iwr -useb https://raw.githubusercontent.com/scottconverse/visitor-audit/main/install.ps1 | iex
```

macOS / Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/scottconverse/visitor-audit/main/install.sh | bash
```

Then tell Claude: **"run a visitor audit"** or **"is this actually done?"** and point it
at a repo, a site, or a draft page plus the URL where it will publish.

Docs: [landing page](https://scottconverse.github.io/visitor-audit/) ·
[user manual](https://scottconverse.github.io/visitor-audit/manual.html) ·
[README](https://github.com/scottconverse/visitor-audit/blob/main/README.md)

## What I'd love to hear

- **Escapes**: a real visitor caught something on your pages that the audit missed.
  That's the most valuable bug report this project can get.
- **False alarms**: it flagged something a reasonable visitor wouldn't care about.
- **Traps I haven't met yet**: the publish-root 404 and rate-limit false-positives are
  handled; what's the equivalent trap on your hosting setup?

Say hello below.
