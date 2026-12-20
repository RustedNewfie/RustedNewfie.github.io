#!/usr/bin/env python3
"""Update the profile page's Nuflow and Nufolio links from GitHub Releases."""

import re
import sys
from pathlib import Path
from urllib.parse import unquote
from urllib.request import Request, urlopen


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
PROJECTS = {
    "nuflow": {
        "name": "Nuflow",
        "repository": "RustedNewfie/Nuflow",
        "heading_id": "downloads-heading",
        "heading_key": "downloadsHeading",
    },
    "nufolio": {
        "name": "Nufolio",
        "repository": "RustedNewfie/Nufolio",
        "heading_id": "nufolio-downloads-heading",
        "heading_key": "nufolioDownloads",
    },
}
VERSION_RE = re.compile(r"^v(?P<version>\d+\.\d+\.\d+)$")


def release_downloads(project, release):
    match = VERSION_RE.fullmatch(release.get("tag_name", ""))
    if not match or release.get("draft") or release.get("prerelease"):
        raise ValueError(
            f"Latest {project['name']} release must be a published, "
            "stable semantic version."
        )
    version = match.group("version")
    tag = release["tag_name"]
    expected_names = {
        f"{project['name']}-{version}-{suffix}": key
        for key, suffix in DOWNLOADS.items()
    }
    found = {}
    for asset in release.get("assets", []):
        name = asset.get("name")
        if name in expected_names:
            url = asset.get("browser_download_url", "")
            expected = (
                f"https://github.com/{project['repository']}"
                f"/releases/download/{tag}/{name}"
            )
            if url != expected:
                raise ValueError(f"Unexpected download URL for {name}.")
            found[expected_names[name]] = (name, url)
    missing = set(DOWNLOADS) - found.keys()
    if missing:
        raise ValueError(
            f"{project['name']} release is missing installer assets: "
            f"{', '.join(sorted(missing))}"
        )
    return version, found


def update_project(html, slug, project, release):
    version, downloads = release_downloads(project, release)
    updated = re.sub(
        rf'(<h2 class="downloads-heading" id="{project["heading_id"]}" '
        rf'data-i18n="{project["heading_key"]}">[^<]* · v?)\d+\.\d+\.\d+(</h2>)',
        rf"\g<1>{version}\g<2>",
        html,
    )
    updated = re.sub(
        rf'(<div class="stat"><strong data-project-version="{slug}">)'
        r'\d+\.\d+\.\d+(</strong><span data-i18n="version">)',
        rf"\g<1>{version}\g<2>",
        updated,
    )
    updated, heading_replacements = re.subn(
        rf'({project["heading_key"]}: "(?:Download|Pobierz) · v?)'
        r'\d+\.\d+\.\d+(")',
        rf"\g<1>{version}\g<2>",
        updated,
    )
    if heading_replacements != 2:
        raise ValueError(
            f"Expected English and Polish {project['name']} download "
            f"headings; found {heading_replacements}."
        )
    for key, (_, url) in downloads.items():
        pattern = re.compile(
            rf'(<a class="download-link" data-project="{slug}" '
            rf'data-download="{re.escape(key)}" href=")[^"]+(" download>)'
        )
        updated, replacements = pattern.subn(rf"\g<1>{url}\g<2>", updated)
        if replacements != 1:
            raise ValueError(
                f"Expected exactly one {project['name']} {key} download "
                f"link; found {replacements}."
            )
    required = (
        f'{project["heading_key"]}: "Download · v{version}"',
        f'{project["heading_key"]}: "Pobierz · v{version}"',
        f'<strong data-project-version="{slug}">{version}</strong>',
    )
    if any(marker not in updated for marker in required):
        raise ValueError(
            f"Could not update every {project['name']} version label."
        )
    return updated


def update_page(html, releases):
    # Validate and apply both projects before returning, so a broken
    # release for one project never publishes a half-updated page.
    updated = html
    for slug, project in PROJECTS.items():
        updated = update_project(updated, slug, project, releases[slug])
    return updated


def fetch_page(url):
    request = Request(
        url, headers={"User-Agent": "RustedNewfie-profile-release-sync"}
    )
    with urlopen(request, timeout=30) as response:
        content = response.read(2_000_001)
    if len(content) > 2_000_000:
        raise ValueError(f"GitHub response was unexpectedly large: {url}")
    return unquote(content.decode("utf-8"))


def fetch_latest_release(project):
    repository = project["repository"]
    latest_html = fetch_page(f"https://github.com/{repository}/releases/latest")
    tag_match = re.search(
        rf'<meta property="og:url" content="/{re.escape(repository)}'
        r'/releases/tag/(v[^"]+)"',
        latest_html,
    )
    if not tag_match:
        raise ValueError(
            f"Could not identify the latest stable {project['name']} "
            "release tag."
        )
    tag = tag_match.group(1)
    match = VERSION_RE.fullmatch(tag)
    if not match:
        raise ValueError(
            f"Latest {project['name']} release tag is not a stable "
            f"semantic version: {tag}"
        )
    version = match.group("version")
    assets_html = fetch_page(
        f"https://github.com/{repository}/releases/expanded_assets/{tag}"
    )
    assets = []
    for suffix in DOWNLOADS.values():
        name = f"{project['name']}-{version}-{suffix}"
        path = f"/{repository}/releases/download/{tag}/{name}"
        if f'href="{path}"' not in assets_html:
            raise ValueError(
                f"Latest {project['name']} release is missing "
                f"installer asset {name}."
            )
        assets.append(
            {"name": name, "browser_download_url": f"https://github.com{path}"}
        )
    return {"tag_name": tag, "draft": False, "prerelease": False, "assets": assets}


def main():
    try:
        original = PAGE.read_text(encoding="utf-8")
        releases = {
            slug: fetch_latest_release(project)
            for slug, project in PROJECTS.items()
        }
        updated = update_page(original, releases)
        if updated == original:
            print("The page already points to the latest releases.")
            return
        PAGE.write_text(updated, encoding="utf-8")
        print("Updated Nuflow and Nufolio versions and download links.")
    except (OSError, ValueError, KeyError, TimeoutError) as error:
        print(f"Release sync failed: {error}", file=sys.stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
