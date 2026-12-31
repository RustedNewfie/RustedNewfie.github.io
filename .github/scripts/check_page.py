#!/usr/bin/env python3
"""Static checks for index.html: i18n parity, fallback, download markers, meta."""

import re
from html.parser import HTMLParser
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "index.html"
DOWNLOAD_KEYS = {
    "apple-silicon", "intel", "universal", "windows-setup",
    "windows-portable", "linux-x86_64", "linux-aarch64",
}
PROJECTS = {"nuflow": "Nuflow", "nufolio": "Nufolio", "nuframe": "Nuframe"}
# Nuflash is a published prerelease: its card carries manual download links
# but must stay out of the atomic release sync (no sync markers) until its
# first stable release, so the prerelease can never block sibling updates.
BETA_PROJECTS = {"nuflash": "Nuflash"}
BETA_VERSION = "0.0.2-beta"
BETA_ASSETS = {
    "apple-silicon": "apple-silicon.dmg",
    "intel": "intel.dmg",
    "universal": "universal.dmg",
    "windows-setup": "windows-x64-setup.exe",
    "windows-portable": "windows-x64-portable.zip",
    "linux-x86_64": "linux-x86_64.AppImage",
    "linux-aarch64": "linux-aarch64.AppImage",
}


def translations(html, lang):
    block = re.search(
        rf"\n      {lang}: \{{(.*?)\n      \}}", html, re.S
    )
    if not block:
        raise ValueError(f"Missing {lang} translations block.")
    return dict(re.findall(r'(\w+): "((?:[^"\\]|\\.)*)"', block.group(1)))


class StructureParser(HTMLParser):
    """Tag-balance and project-card structure signatures.

    A stray closing tag (e.g. an extra </div> closing a card's <aside>
    early) leaves <article> counts balanced while the browser reflows
    stats/release links outside the card, so balance alone is not enough:
    every project card must share the sibling structure, with stats and
    release links inside the aside. The only allowed extra node is the
    beta downloads note inside the downloads box.
    """

    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []
        self.cards = []
        self.card = None

    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get("class", "")
        if tag == "article" and "project-card" in cls.split():
            self.card = []
            self.cards.append(self.card)
        if self.card is not None:
            self.card.append((len(self.stack), tag, cls))
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        if self.card is not None:
            self.card.append((len(self.stack), tag, dict(attrs).get("class", "")))

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        elif tag in self.stack:
            self.errors.append(
                f"Mismatched </{tag}>: open elements are {self.stack[-3:]}."
            )
            while self.stack and self.stack[-1] != tag:
                self.stack.pop()
            if self.stack:
                self.stack.pop()
        else:
            self.errors.append(f"Stray closing </{tag}> with no open element.")
        if tag == "article":
            self.card = None


def check_structure(html):
    parser = StructureParser()
    parser.feed(html)
    parser.close()
    errors = list(parser.errors)
    if parser.stack:
        errors.append(f"Unclosed elements at end of page: {parser.stack}.")
    signatures = []
    for card in parser.cards:
        base = card[0][0]
        signatures.append([
            (depth - base, tag, cls) for depth, tag, cls in card
            if cls != "downloads-note"
        ])
    if len(signatures) != 4:
        errors.append(f"Expected 4 project cards, found {len(signatures)}.")
    elif any(sig != signatures[0] for sig in signatures[1:]):
        errors.append(
            "Project card structure differs from the first card: "
            "stats/release links must stay inside the card aside."
        )
    return errors


def check(html):
    errors = check_structure(html)
    en, pl = translations(html, "en"), translations(html, "pl")
    if set(en) != set(pl):
        errors.append(
            f"i18n key mismatch: en-only={sorted(set(en)-set(pl))} "
            f"pl-only={sorted(set(pl)-set(en))}"
        )
    for key, fallback in re.findall(
        r'data-i18n="(\w+)"[^>]*>(.*?)</', html, re.S
    ):
        if key not in en:
            errors.append(f"data-i18n key {key} has no translation.")
        elif en[key] != fallback.strip():
            errors.append(f"Fallback for {key} differs from English text.")
    for key in re.findall(r'data-i18n-aria="(\w+)"', html):
        if key not in en or key not in pl:
            errors.append(f"data-i18n-aria key {key} missing a translation.")

    versions = {}
    for slug, name in PROJECTS.items():
        stat = re.search(
            rf'data-project-version="{slug}">(\d+\.\d+\.\d+)<', html
        )
        if not stat:
            errors.append(f"Missing version stat for {slug}.")
            continue
        versions[slug] = stat.group(1)
        links = re.findall(
            rf'data-project="{slug}" data-download="([^"]+)" href="([^"]+)"',
            html,
        )
        if {key for key, _ in links} != DOWNLOAD_KEYS or len(links) != 7:
            errors.append(f"{name} download markers incomplete: {links}")
        for key, url in links:
            expected = (
                f"https://github.com/RustedNewfie/{name}/releases/download/"
                f"v{versions[slug]}/{name}-{versions[slug]}-"
            )
            if not url.startswith(expected):
                errors.append(f"{name} {key} link out of sync: {url}")
    for slug, name in BETA_PROJECTS.items():
        if f'id="{slug}-heading"' not in html:
            errors.append(f"Missing beta project card for {name}.")
        if f'data-project="{slug}"' in html or f'data-project-version="{slug}"' in html:
            errors.append(
                f"{name} must not carry sync markers before its first "
                "stable release."
            )
        if f"<strong>{BETA_VERSION}</strong>" not in html:
            errors.append(f"Missing beta version stat for {name}.")
        for key, suffix in BETA_ASSETS.items():
            url = (
                f"https://github.com/RustedNewfie/{name}/releases/download/"
                f"v{BETA_VERSION}/{name}-{BETA_VERSION}-{suffix}"
            )
            marker = f'data-download="{key}" href="{url}"'
            if html.count(marker) != 1:
                errors.append(f"{name} beta {key} download link missing: {url}")
    for slug in list(PROJECTS) + list(BETA_PROJECTS):
        command = f"brew install --cask rustednewfie/tap/{slug}"
        if html.count(command) != 1:
            errors.append(f"Homebrew command missing or duplicated: {command}")
    if html.count('data-i18n="homebrewRecommended"') != 4:
        errors.append("Homebrew recommendation must appear on all four cards.")
    if html.count("<article") != html.count("</article>"):
        errors.append("Unbalanced <article> tags: a project card is unclosed.")
    if re.search(r'(?:Download|Pobierz) · v\d', html):
        errors.append("Download heading must not repeat the version.")

    for marker in (
        'rel="canonical"', 'rel="icon"', 'property="og:title"',
        'property="og:image"', 'name="twitter:card"',
        'name="description"', "<title>",
    ):
        if marker not in html:
            errors.append(f"Missing head marker: {marker}")
    theme = re.search(r'name="theme-color" content="([^"]+)"', html)
    if not theme or theme.group(1) != "#ffffff":
        errors.append("Initial theme-color must match the E-Ink paper (#ffffff).")

    for asset in re.findall(r'(?:src|href)="\./([^"]+)"', html):
        if not (ROOT / asset).is_file():
            errors.append(f"Referenced local asset missing: {asset}")

    script = re.search(r"<script>([\s\S]*?)</script>", html)
    if not script:
        errors.append("Missing inline script.")
    elif shutil.which("node"):
        result = subprocess.run(
            ["node", "-e", "new Function(process.argv[1])", script.group(1)],
            capture_output=True, text=True,
        )
        if result.returncode:
            errors.append(f"JavaScript syntax error: {result.stderr.strip()}")
    return errors


def main():
    errors = check(PAGE.read_text(encoding="utf-8"))
    if errors:
        for error in errors:
            print(f"check_page: {error}", file=sys.stderr)
        raise SystemExit(1)
    print("check_page: all page checks passed.")


if __name__ == "__main__":
    main()
