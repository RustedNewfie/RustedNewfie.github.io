#!/usr/bin/env python3
"""Update the profile page's Nuflow version and installer links from GitHub Releases."""

import json
import re
import sys
from pathlib import Path
from urllib.request import Request, urlopen


REPOSITORY = "RustedNewfie/Nuflow"
RELEASES_API = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
PAGE = Path("index.html")
ARCHITECTURES = ("apple-silicon", "intel", "universal")
VERSION_RE = re.compile(r"^v(?P<version>\d+\.\d+\.\d+)$")


def release_downloads(release):
    match = VERSION_RE.fullmatch(release.get("tag_name", ""))
    if not match or release.get("draft") or release.get("prerelease"):
        raise ValueError("Latest release must be a published, stable semantic version.")

    version = match.group("version")
    tag = release["tag_name"]
    expected_names = {
        f"Nuflow-{version}-{architecture}.dmg": architecture
        for architecture in ARCHITECTURES
    }
    found = {}
    for asset in release.get("assets", []):
        name = asset.get("name")
        if name in expected_names:
            url = asset.get("browser_download_url", "")
            expected_prefix = (
                f"https://github.com/{REPOSITORY}/releases/download/{tag}/{name}"
            )
            if url != expected_prefix:
                raise ValueError(f"Unexpected download URL for {name}.")
            found[expected_names[name]] = (name, url)

    missing = set(ARCHITECTURES) - found.keys()
    if missing:
        raise ValueError(f"Release is missing installer assets: {', '.join(sorted(missing))}")
    return version, found


def update_page(html, release):
    version, downloads = release_downloads(release)
    updated = re.sub(
        r'(<h2 class="downloads-heading" id="downloads-heading" '
        r'data-i18n="downloadsHeading">[^<]* · v)\d+\.\d+\.\d+(</h2>)',
        rf"\g<1>{version}\g<2>",
        html,
    )
    updated = re.sub(
        r'(<div class="stat"><strong>)\d+\.\d+\.\d+'
        r'(</strong><span data-i18n="version">)',
        rf"\g<1>{version}\g<2>",
        updated,
    )
    updated, heading_replacements = re.subn(
        r'(downloadsHeading: "(?:Download for macOS|Pobierz na macOS) · v)'
        r'\d+\.\d+\.\d+(")',
        rf"\g<1>{version}\g<2>",
        updated,
    )
    if heading_replacements != 2:
        raise ValueError(
            f"Expected English and Polish download headings; found {heading_replacements}."
        )

    for architecture, (_, url) in downloads.items():
        pattern = re.compile(
            rf'(<a class="download-link" href=")'
            rf'https://github\.com/{re.escape(REPOSITORY)}'
            rf'/releases/download/v\d+\.\d+\.\d+/'
            rf'Nuflow-\d+\.\d+\.\d+-{re.escape(architecture)}\.dmg(" download>)'
        )
        updated, replacements = pattern.subn(rf"\g<1>{url}\g<2>", updated)
        if replacements != 1:
            raise ValueError(
                f"Expected exactly one {architecture} download link; found {replacements}."
            )

    required = (
        f"Download for macOS · v{version}",
        f"Pobierz na macOS · v{version}",
        f'downloadsHeading: "Download for macOS · v{version}"',
        f'downloadsHeading: "Pobierz na macOS · v{version}"',
        f"<div class=\"stat\"><strong>{version}</strong>"
        f"<span data-i18n=\"version\">",
    )
    if any(marker not in updated for marker in required):
        raise ValueError("Could not update every version label on the page.")
    return updated


def fetch_latest_release():
    request = Request(
        RELEASES_API,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "RustedNewfie-profile-release-sync",
        },
    )
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def main():
    try:
        original = PAGE.read_text(encoding="utf-8")
        updated = update_page(original, fetch_latest_release())
        if updated == original:
            print("The page already points to the latest Nuflow release.")
            return
        PAGE.write_text(updated, encoding="utf-8")
        print("Updated the Nuflow version and all three installer links.")
    except (OSError, ValueError, KeyError, TimeoutError) as error:
        print(f"Release sync failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
