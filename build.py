# -*- coding: utf-8 -*-
"""Build the bilingual static site: convert the canonical Privacy Policy and
EULA (markdown, in the app repo) into styled HTML pages, EN at the root and
UK under /uk/, sharing one template with a language switcher.

Source of truth stays in the app repo's docs/. Regenerate after editing any
of the four markdown docs:  python build.py

Default source path assumes the app repo is a sibling folder. Override with
the DOCS env var if your layout differs.
"""
import os
import re
import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.environ.get(
    "DOCS", os.path.join(HERE, "..", "ballistic_calculator_work", "docs"))

ACCENT = "#FF6B35"
BG = "#0E1418"

# Per-language config. `prefix` is the path from a page to the site root.
LANGS = {
    "en": {
        "out": ".", "prefix": "", "label": "EN",
        "nav": {"home": "Home", "about": "About", "privacy": "Privacy", "eula": "EULA"},
        "contact": "Contact",
        "src": {"privacy": "privacy_policy.md", "eula": "eula.md"},
    },
    "uk": {
        "out": "uk", "prefix": "../", "label": "УКР",
        "nav": {"home": "Головна", "about": "Про проєкт", "privacy": "Конфіденційність", "eula": "Ліцензія"},
        "contact": "Контакт",
        "src": {"privacy": "privacy_policy_uk.md", "eula": "eula_uk.md"},
    },
}

TEMPLATE = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — Tactical Ballistics</title>
<meta name="robots" content="index, follow">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="uk" href="{alt_uk}">
<style>
  :root {{ --accent: {accent}; --bg: {bg}; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--bg); color: #e8eaed;
    font: 16px/1.6 -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
  a {{ color: var(--accent); text-decoration: none; }}
  a:hover {{ text-decoration: underline; }}
  header.site {{ border-bottom: 1px solid #1d262d; padding: 16px 0;
    position: sticky; top: 0; background: rgba(14,20,24,.92); backdrop-filter: blur(6px); }}
  header.site .wrap {{ display: flex; align-items: center; gap: 14px; flex-wrap: wrap; }}
  header.site .brand {{ font-weight: 700; color: #fff; letter-spacing: .2px; }}
  header.site nav {{ margin-left: auto; display: flex; flex-wrap: wrap; gap: 18px; row-gap: 8px; font-size: 14px; align-items: center; }}
  header.site nav a.active {{ color: #fff; }}
  .lang {{ border-left: 1px solid #243038; padding-left: 14px; display: flex; gap: 10px; }}
  .lang a {{ font-size: 13px; color: #8b97a1; }}
  .lang a.active {{ color: #fff; font-weight: 600; }}
  .wrap {{ max-width: 760px; margin: 0 auto; padding: 0 20px; }}
  main {{ padding: 36px 0 64px; }}
  h1 {{ font-size: 28px; color: #fff; margin: 0 0 6px; }}
  h2 {{ font-size: 20px; color: #fff; margin: 32px 0 10px; }}
  h3 {{ font-size: 17px; color: #fff; margin: 24px 0 8px; }}
  table {{ border-collapse: collapse; width: 100%; margin: 16px 0; font-size: 14px; }}
  th, td {{ border: 1px solid #243038; padding: 8px 10px; text-align: left; vertical-align: top; }}
  th {{ background: #161e24; color: #fff; }}
  code {{ background: #161e24; padding: 1px 5px; border-radius: 4px; font-size: 90%; }}
  pre {{ background: #161e24; padding: 14px; border-radius: 8px; overflow-x: auto; }}
  blockquote {{ border-left: 3px solid var(--accent); margin: 16px 0; padding: 4px 16px; color: #b9c2c9; }}
  hr {{ border: 0; border-top: 1px solid #1d262d; margin: 28px 0; }}
  footer.site {{ border-top: 1px solid #1d262d; padding: 24px 0; font-size: 13px; color: #8b97a1; }}
  footer.site a {{ color: #b9c2c9; }}
</style>
</head>
<body>
<header class="site"><div class="wrap">
  <span class="brand">Tactical Ballistics</span>
  <nav>
    <a href="index.html"{home_active}>{nav_home}</a>
    <a href="index.html#about">{nav_about}</a>
    <a href="privacy.html"{privacy_active}>{nav_privacy}</a>
    <a href="eula.html"{eula_active}>{nav_eula}</a>
    <span class="lang">
      <a href="{en_href}"{en_active}>EN</a>
      <a href="{uk_href}"{uk_active}>УКР</a>
    </span>
  </nav>
</div></header>
<main><div class="wrap">
{body}
</div></main>
<footer class="site"><div class="wrap">
  © Olexandr Pasichniy · <a href="privacy.html">{nav_privacy}</a> · <a href="eula.html">{nav_eula}</a> ·
  <a href="mailto:support@tacticalballistics.app">{contact}</a>
</div></footer>
</body>
</html>
"""


def strip_md(text):
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"^\s*---\n.*?\n---\n", "", text, flags=re.S)
    return text.strip()


def page_links(lang, page):
    """(en_href, uk_href) pointing at `page` in each language, relative to a
    page rendered in `lang`."""
    # From an EN page (root): EN sibling = "page", UK = "uk/page".
    # From a UK page (uk/):   EN = "../page", UK sibling = "page".
    if lang == "en":
        return (page, "uk/" + page)
    return ("../" + page, page)


def render(lang, key, out_name):
    cfg = LANGS[lang]
    with open(os.path.join(DOCS, cfg["src"][key]), encoding="utf-8") as f:
        raw = strip_md(f.read())
    m = re.search(r"^#\s+(.+)$", raw, flags=re.M)
    title = (m.group(1).strip() if m else out_name).split(" — ")[0].strip()
    body = markdown.markdown(
        raw, extensions=["tables", "fenced_code", "sane_lists", "attr_list"])

    en_href, uk_href = page_links(lang, out_name)
    html = TEMPLATE.format(
        lang=lang, title=title, body=body, accent=ACCENT, bg=BG,
        p=cfg["prefix"],
        nav_home=cfg["nav"]["home"], nav_about=cfg["nav"]["about"],
        nav_privacy=cfg["nav"]["privacy"],
        nav_eula=cfg["nav"]["eula"], contact=cfg["contact"],
        home_active="", privacy_active=' class="active"' if key == "privacy" else "",
        eula_active=' class="active"' if key == "eula" else "",
        en_href=en_href, uk_href=uk_href,
        en_active=' class="active"' if lang == "en" else "",
        uk_active=' class="active"' if lang == "uk" else "",
        alt_en=page_links("en", out_name)[0], alt_uk=page_links("en", out_name)[1],
    )
    out_dir = os.path.join(HERE, cfg["out"])
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, out_name), "w", encoding="utf-8") as f:
        f.write(html)
    print(f"wrote {cfg['out']}/{out_name} ({len(html)} bytes)")


if __name__ == "__main__":
    for lang in ("en", "uk"):
        render(lang, "privacy", "privacy.html")
        render(lang, "eula", "eula.html")
    print("done — landings (index.html, uk/index.html) are hand-maintained")
