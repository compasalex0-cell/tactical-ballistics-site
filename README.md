# Tactical Ballistics — public site

Static site for the **Tactical Ballistics** Android app: a small landing page
plus the legal pages Google Play requires (Privacy Policy, EULA). Plain HTML,
no build step at serve time, no trackers. Served by **GitHub Pages**.

This repo is intentionally **public** and contains **no app source code** —
only the marketing/legal pages.

Bilingual: **English** at the root, **Ukrainian** under `/uk/`, with an
EN | УКР switcher in the header of every page.

## Pages

- `index.html` / `uk/index.html` — landing
- `privacy.html` / `uk/privacy.html` — Privacy Policy  ← the URL to paste into Play Console
- `eula.html` / `uk/eula.html` — End User License Agreement

## Regenerating the legal pages

The four legal pages are generated from the canonical markdown in the **app
repo** (single source of truth):

- EN: `docs/privacy_policy.md`, `docs/eula.md`
- UK: `docs/privacy_policy_uk.md`, `docs/eula_uk.md`

After editing any of them there, regenerate:

```bash
pip install markdown
python build.py            # assumes the app repo is a sibling folder
# or point at the docs explicitly:
DOCS=/path/to/app/docs python build.py
```

`index.html` is hand-maintained (not generated).

## Custom domain (later)

GitHub Pages serves this at `https://<user>.github.io/<repo>/` immediately —
that URL already works as the Play privacy-policy link. To attach a custom
domain (e.g. `tacticalballistics.app`) once registered:

1. Add a file named `CNAME` containing just the domain, e.g. `tacticalballistics.app`.
2. At the registrar, point DNS at GitHub Pages (apex `A`/`AAAA` records to
   GitHub's IPs, or a `CNAME` for `www` to `<user>.github.io`).
3. In the repo: **Settings → Pages → Custom domain**, enter the domain, and
   enable **Enforce HTTPS** (required for `.app`).

`.nojekyll` is present so GitHub Pages serves the files as-is (no Jekyll).
