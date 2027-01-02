# RustedNewfie Profile Site

<p align="center">
  <img src="assets/banner.png" alt="RustedNewfie banner" width="100%">
</p>

<p align="center">
  <a href="https://github.com/RustedNewfie/Nuflow"><b>Nuflow</b></a> · <a href="https://github.com/RustedNewfie/Nufolio"><b>Nufolio</b></a> · <a href="https://github.com/RustedNewfie/Nuframe"><b>Nuframe</b></a> · <a href="https://github.com/RustedNewfie/Nuflash"><b>Nuflash</b></a> · <a href="https://rustednewfie.github.io/">Website</a>
</p>

<p align="center">
  <a href="https://github.com/RustedNewfie/RustedNewfie.github.io/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/RustedNewfie/RustedNewfie.github.io/ci.yml?style=flat-square&label=CI&color=black" alt="CI"></a> <a href="https://rustednewfie.github.io/"><img src="https://img.shields.io/badge/GitHub%20Pages-live-black?style=flat-square" alt="GitHub Pages"></a>
</p>

This repository contains the one-page portfolio published as a GitHub Pages site at
<https://rustednewfie.github.io/>.

The page presents four open-source tools for digital books, comics, and e-ink readers:
[Nuflow](https://github.com/RustedNewfie/Nuflow), an EPUB optimizer,
[Nufolio](https://github.com/RustedNewfie/Nufolio), an EPUB metadata and cover editor,
[Nuframe](https://github.com/RustedNewfie/Nuframe), a comic optimizer for CBZ, CBR, CB7 and CBT archives, and
[Nuflash](https://github.com/RustedNewfie/Nuflash), an ESP32 e-ink reader firmware flasher in beta
(v0.0.3-beta prerelease published; real espflash detect/identify/backup and guarded flashing implemented, not yet verified on physical hardware).
It provides direct downloads for currently published macOS, Windows, and Linux builds.
On macOS, installation via Homebrew from the `rustednewfie/tap` tap is recommended
(no Gatekeeper prompt), with DMG downloads as the alternative.

## Features

- English and Polish language selection
- Automatic browser-language detection, with Polish for Polish locales and English for all others
- Saved language and theme preferences
- E-Ink and color themes
- Responsive desktop and mobile layout
- Recommended macOS installation via Homebrew (`brew install --cask rustednewfie/tap/<app>` for each app, no Gatekeeper prompt), with DMGs as the alternative
- Direct macOS Apple Silicon, Intel, and Universal downloads
- Windows x64 installer and portable downloads
- Linux x86_64 and ARM64 AppImage downloads
- Separate project cards, icons, and repository links for Nuflow, Nufolio, Nuframe, and Nuflash (beta card with manual v0.0.3-beta prerelease downloads); release downloads for all four apps
- Recommended download highlighted for the visitor's operating system
- Per-card version, 44-languages and MIT stats, plus release-notes / SHA-256 links
- Developer section with GitHub and email links
- Canonical, Open Graph/Twitter and JSON-LD metadata, `robots.txt`, `sitemap.xml`, and a bilingual 404 page
- Automated visitor analytics through GoatCounter (noted in the footer)
- Automated release synchronization through GitHub Actions

## Repository layout

```text
index.html
404.html
robots.txt
sitemap.xml
README.md
SKILL.md
assets/
  banner.png (README banner, 1280x420)
  icon_lineart_squircle.png / .webp
  nufolio-icon.png / .webp
  nuframe-icon.png / .webp
  nuflash-icon.png / .webp
  og-image.png (1200x630 social preview)
.github/
  scripts/
    check_page.py
    sync-releases.py
    test_sync_releases.py
  workflows/
    ci.yml
    sync-releases.yml
```

## Preview locally

There is no build step. Start a static server from the repository root:

```sh
python3 -m http.server 4173
```

Then open <http://localhost:4173/>.

Pull requests and pushes to `main` run the CI workflow: static page checks
(i18n parity, English fallback, download markers and version/link sync,
head meta, local-asset existence, JavaScript syntax when Node.js is
available) plus the release synchronization tests. Run them locally with:

```sh
python3 .github/scripts/check_page.py
python3 .github/scripts/test_sync_releases.py
```

To run the release synchronization script against the live releases (it
needs network access and rewrites `index.html` in place — check the diff
before committing):

```sh
python3 .github/scripts/sync-releases.py
```

The live sync script reads the latest stable Nuflow, Nufolio, and Nuframe releases (Nuflash is deliberately excluded from the atomic sync until its first stable release — its beta download links are manual, so the prerelease can never block sibling updates) and
verifies that all seven supported assets exist for each project before
changing `index.html`: Apple Silicon, Intel, Universal, Windows setup,
Windows portable, and Linux x86_64 and ARM64 AppImages. Synchronization is
atomic: if any release is incomplete, the page is left unchanged.

## Automatic release updates

The `Sync release links` GitHub Actions workflow:

- runs every six hours at minute 17 UTC (cron `17 */6 * * *`), serialized
  by a concurrency group so runs never overlap
- can be run manually from Actions
- reads the latest stable Nuflow, Nufolio, and Nuframe releases (Nuflash is deliberately excluded from the atomic sync until its first stable release — its beta download links are manual, so the prerelease can never block sibling updates)
- updates all version stats and download URLs in `index.html`
- creates a commit (touching only `index.html`) only when the page changes
- runs the Python regression tests before synchronization

Workflow configuration:

```text
.github/workflows/sync-releases.yml
```

The workflow needs repository `contents: write` permission. It uses the
GitHub Actions bot to commit changes to the `main` branch.

Current version numbers are deliberately not duplicated in this README or
in `SKILL.md`: synchronization updates only `index.html`, so the live page
is the source of truth for the published Nuflow, Nufolio, and Nuframe
versions.

## Analytics

The page includes the GoatCounter tracking script for the
`rustednewfie.goatcounter.com` site, and the footer notes that anonymous
visit statistics are collected via GoatCounter. The statistics themselves
are available only in the GoatCounter dashboard; they are not displayed on
the public page.

## Deployment

GitHub Pages is configured to publish the `main` branch from the repository root.
Changes landing on `main` trigger a Pages rebuild automatically; verify the
Pages build in Actions before claiming a change is live. Human changes go
through pull requests, and this repository allows rebase merges only (the
release-sync bot is the exception: it commits directly to `main`).

The public site is:

<https://rustednewfie.github.io/>

## Maintenance notes

- Keep visible release text and all download links synchronized.
- Run the release-sync unit tests after changing the updater or download list.
- Use stable, published GitHub Releases; drafts and prereleases are excluded.
- Preserve bilingual translation keys used by `data-i18n`.
- Preserve the E-Ink theme as black, white, and 1px borders; keep the color theme separate.
- Do not store API keys or account credentials in this repository.
