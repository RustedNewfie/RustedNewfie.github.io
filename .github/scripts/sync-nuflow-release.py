#!/usr/bin/env python3
"""Update the profile page's Nuflow version and installer links from GitHub Releases."""

import re
import sys
from pathlib import Path
from urllib.parse import unquote
from urllib.request import Request, urlopen


REPOSITORY = "RustedNewfie/Nuflow"
LATEST_RELEASE_PAGE = f"https://github.com/{REPOSITORY}/releases/latest"
PAGE = Path("index.html")
DOWNLOADS = {
    "apple-silicon": "apple-silicon.dmg",
    "intel": "intel.dmg",
    "universal": "universal.dmg",
    "windows-setup": "windows-x64-setup.exe",
    "windows-portable": "windows-x64-portable.zip",
    "linux-x86_64": "linux-x86_64.AppImage",
    "linux-aarch64": "linux-aarch64.AppImage",
}
VERSION_RE = re.compile(r"^v(?P<version>\d+\.\d+\.\d+)$")


def release_downloads(release):
    match = VERSION_RE.fullmatch(release.get("tag_name", ""))
    if not match or release.get("draft") or release.get("prerelease"):
        raise ValueError("Latest release must be a published, stable semantic version.")

    version = match.group("version")
    tag = release["tag_name"]
    expected_names = {
        f"Nuflow-{version}-{suffix}": key
        for key, suffix in DOWNLOADS.items()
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

    missing = set(DOWNLOADS) - found.keys()
    if missing:
        raise ValueError(f"Release is missing installer assets: {', '.join(sorted(missing))}")
    return version, found


def update_page(html, release):
    version, downloads = release_downloads(release)
    updated = re.sub(
        r'(<h2 class="downloads-heading" id="downloads-heading" '
        r'data-i18n="downloadsHeading">[^<]* · v?)\d+\.\d+\.\d+(</h2>)',
        rf"\g<1>{version}\g<2>",
        html,
    )
    updated = re.sub(
        r'(<div class="stat"><strong data-project-version="nuflow">)\d+\.\d+\.\d+'
        r'(</strong><span data-i18n="version">)',
        rf"\g<1>{version}\g<2>",
        updated,
    )
    updated, heading_replacements = re.subn(
        r'(downloadsHeading: "(?:Download|Pobierz) · v?)'
        r'\d+\.\d+\.\d+(")',
        rf"\g<1>{version}\g<2>",
        updated,
    )
    if heading_replacements != 2:
        raise ValueError(
            f"Expected English and Polish download headings; found {heading_replacements}."
        )

    for key, (_, url) in downloads.items():
        pattern = re.compile(
            rf'(<a class="download-link" data-download="{re.escape(key)}" href=")'
            rf'[^"]+(" download>)'
        )
        updated, replacements = pattern.subn(rf"\g<1>{url}\g<2>", updated)
        if replacements != 1:
            raise ValueError(
                f"Expected exactly one {key} download link; found {replacements}."
            )

    required = (
        f"Download · v{version}",
        f"Pobierz · v{version}",
        f'downloadsHeading: "Download · v{version}"',
        f'downloadsHeading: "Pobierz · v{version}"',
        f"<div class=\"stat\"><strong data-project-version=\"nuflow\">{version}</strong>"
        f"<span data-i18n=\"version\">",
    )
    if any(marker not in updated for marker in required):
        raise ValueError("Could not update every version label on the page.")
    return updated


def fetch_page(url):
    request = Request(
        url,
        headers={"User-Agent": "RustedNewfie-profile-release-sync"},
    )
    with urlopen(request, timeout=30) as response:
        content = response.read(2_000_001)
    if len(content) > 2_000_000:
        raise ValueError(f"GitHub response was unexpectedly large: {url}")
    return unquote(content.decode("utf-8"))


def fetch_latest_release():
    latest_html = fetch_page(LATEST_RELEASE_PAGE)
    tag_match = re.search(
        rf'<meta property="og:url" content="/{re.escape(REPOSITORY)}'
        r'/releases/tag/(v[^"]+)"',
        latest_html,
    )
    if not tag_match:
        raise ValueError("Could not identify the latest stable Nuflow release tag.")

    tag = tag_match.group(1)
    match = VERSION_RE.fullmatch(tag)
    if not match:
        raise ValueError(f"Latest release tag is not a stable semantic version: {tag}")
    version = match.group("version")
    assets_html = fetch_page(
        f"https://github.com/{REPOSITORY}/releases/expanded_assets/{tag}"
    )

    assets = []
    for key, suffix in DOWNLOADS.items():
        name = f"Nuflow-{version}-{suffix}"
        path = f"/{REPOSITORY}/releases/download/{tag}/{name}"
        if f'href="{path}"' not in assets_html:
            raise ValueError(f"Latest release is missing installer asset {name}.")
        assets.append(
            {
                "name": name,
                "browser_download_url": f"https://github.com{path}",
            }
        )

    return {
        "tag_name": tag,
        "draft": False,
        "prerelease": False,
        "assets": assets,
    }


def main():
    try:
        original = PAGE.read_text(encoding="utf-8")
        updated = update_page(original, fetch_latest_release())
        if updated == original:
            print("The page already points to the latest Nuflow release.")
            return
        PAGE.write_text(updated, encoding="utf-8")
        print("Updated the Nuflow version and all seven platform download links.")
    except (OSError, ValueError, KeyError, TimeoutError) as error:
        print(f"Release sync failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
