# RustedNewfie Profile Site

This repository contains the one-page portfolio published as a GitHub Pages site at
<https://rustednewfie.github.io/>.

The page presents two open-source EPUB tools:
[Nuflow](https://github.com/RustedNewfie/Nuflow), an EPUB optimizer, and
[Nufolio](https://github.com/RustedNewfie/Nufolio), an EPUB metadata and cover editor.
It provides direct downloads for currently published macOS, Windows, and Linux builds.

## Features

- English and Polish language selection
- Automatic browser-language detection, with Polish for Polish locales and English for all others
- Saved language and theme preferences
- E-Ink and color themes
- Responsive desktop and mobile layout
- Direct macOS Apple Silicon, Intel, and Universal downloads
- Windows x64 installer and portable downloads
- Linux x86_64 and ARM64 AppImage downloads
- Separate project cards, icons, repository links, and release downloads for Nuflow and Nufolio
- Automated visitor analytics through GoatCounter
- Automated release synchronization through GitHub Actions

## Repository layout

```text
index.html
assets/
  icon_lineart_squircle.png
  nufolio-icon.png
.github/
  scripts/
    sync-nuflow-release.py
    test_sync_nuflow_release.py
  workflows/
    sync-nuflow-release.yml
```

## Preview locally

There is no build step. Start a static server from the repository root:

```sh
python3 -m http.server 4173
```

Then open <http://localhost:4173/>.

To test the release synchronization script:

```sh
python3 .github/scripts/test_sync_nuflow_release.py
python3 .github/scripts/sync-nuflow-release.py
```

The live sync script reads the latest stable release and verifies that all
seven supported assets exist before changing `index.html`: Apple Silicon,
Intel, Universal, Windows setup, Windows portable, and Linux x86_64 and ARM64
AppImages.

## Automatic release updates

The `Sync Nuflow release` GitHub Actions workflow:

- runs every six hours
- can be run manually from Actions
- reads the latest stable Nuflow release
- updates the version label and download URLs in `index.html`
- creates a commit only when the page changes
- runs the Python regression tests before synchronization

Workflow configuration:

```text
.github/workflows/sync-nuflow-release.yml
```

The workflow needs repository `contents: write` permission. It uses the
GitHub Actions bot to commit changes to the `main` branch.

Nufolio's card currently links to the assets in its latest published release.
Its version and download links are not yet synchronized automatically.

## Analytics

The page includes the GoatCounter tracking script for the
`rustednewfie.goatcounter.com` site. Statistics are available in the
GoatCounter dashboard; they are not displayed on the public page.

## Deployment

GitHub Pages is configured to publish the `main` branch from the repository root.
Changes pushed to `main` trigger a Pages rebuild automatically.

The public site is:

<https://rustednewfie.github.io/>

## Maintenance notes

- Keep visible release text and all download links synchronized.
- Run the release-sync unit tests after changing the updater or download list.
- Use stable, published GitHub Releases; drafts and prereleases are excluded.
- Preserve bilingual translation keys used by `data-i18n`.
- Preserve the E-Ink theme as black, white, and 1px borders; keep the color theme separate.
- Do not store API keys or account credentials in this repository.
