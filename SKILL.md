---
name: rustednewfie-profile-maintainer
description: maintain RustedNewfie's one-page GitHub Pages portfolio, bilingual EN/PL translations, E-Ink and color themes, Nuflow, Nufolio, Nuframe, and Nuflash project cards, download links, GoatCounter analytics, and release synchronization for all three projects.
---
# RustedNewfie profile-site maintenance

## Read first

Read `README.md`, `index.html`, `.github/workflows/sync-releases.yml`,
`.github/workflows/ci.yml`, `.github/scripts/sync-releases.py`,
`.github/scripts/check_page.py`, and `.github/scripts/test_sync_releases.py`
before making changes.

This repository is a static GitHub Pages site. It has no package manifest,
frontend build, or server-side runtime.

## Product structure

- `index.html` contains HTML, CSS, translations, theme logic, language logic,
  release download buttons, and GoatCounter integration.
- `assets/icon_lineart_squircle.png`, `assets/nufolio-icon.png`, and `assets/nuframe-icon.png` are the Nuflow, Nufolio, and Nuframe project icons, each with a 460px WebP variant served via `<picture>`; `assets/nuflash-icon.png` (Nuflash, beta) likewise has a 460px WebP variant; `assets/og-image.png` is the 1200x630 social preview with all four icons. Regenerate WebP/OG assets when icons change. Nuframe icon is mirrored horizontally (2026-12-26) to distinguish it from Nuflow.
- `.github/scripts/sync-releases.py` reads the latest stable Nuflow,
  Nufolio, and Nuframe releases and updates all version stats and installer links.
- `.github/scripts/test_sync_releases.py` verifies synchronization behavior.
- `.github/workflows/sync-releases.yml` runs synchronization every six
  hours and supports manual runs.
- `.github/scripts/check_page.py` validates i18n parity, the English
  fallback, download markers and version/link sync (including that download
  headings carry no version), head meta and the initial `theme-color`,
  local-asset existence, and JavaScript syntax when Node.js is available;
  `.github/workflows/ci.yml` runs it and the sync tests on pull requests
  and pushes to `main`.
- `assets/banner.png` (1280x420) is the README banner only; it is not
  referenced by `index.html`. `404.html` (bilingual notice), `robots.txt`,
  and `sitemap.xml` complete the published site.

## Product invariants

- Keep English and Polish content complete.
- Polish browser locales should use Polish; every other locale should use English.
- Preserve manual language choice after it is selected.
- Keep aria labels translated via `data-i18n-aria`, the skip link, and the recommended-download highlight for the visitor's OS.
- Preserve the E-Ink and color theme controls and persisted theme preference.
- Keep all three project cards and their bilingual descriptions, the
  developer section (GitHub and email links), and every external repository
  link intact; versions and assets reflect the latest published releases.
- Each card recommends macOS installation via Homebrew
  (`brew install --cask rustednewfie/tap/<slug>`, no Gatekeeper prompt,
  EN/PL `homebrewRecommended`/`homebrewDmgAlternative`) above the macOS
  DMG links, which stay as the alternative; the block structure is
  identical on all four cards and `check_page.py` asserts each command
  appears exactly once.
- Keep download links as direct assets from each project's
  `RustedNewfie/<Project>/releases/download` path, with all seven download
  keys synchronized per project: Apple Silicon, Intel, Universal, Windows
  setup, Windows portable, Linux x86_64 AppImage, and Linux ARM64 AppImage.
- Keep the per-card stats (version, 44 languages, MIT) and the
  release-notes / SHA-256 links; do not duplicate current version numbers
  in `README.md` or this file — synchronization updates only `index.html`,
  so the live page is the source of truth for published versions.
- Preserve the legacy `nuflow-language` / `nuflow-theme` localStorage
  fallbacks alongside the current `rustednewfie-*` keys, the E-Ink default
  theme, and the `prefers-reduced-motion` handling.
- Do not display GoatCounter or other analytics data on the public page
  (the bilingual footer note about anonymous GoatCounter statistics stays).
- Keep the canonical link, favicon/apple-touch-icon, Open Graph/Twitter
  meta, and JSON-LD `SoftwareApplication` entries for all three projects in
  the page head; the static HTML fallback text must match the English
  translations, since crawlers see it before JavaScript runs.
- Do not commit secrets or tracking credentials.
- Keep all three projects' links and version stats synced with their latest stable releases. The version appears once per card, in the stats row; download headings carry no version.

## Page maintenance

1. Make focused edits in `index.html`.
2. Add matching English and Polish values for every new `data-i18n` key.
3. Preserve responsive behavior at desktop and mobile widths.
4. Use the existing square 1px E-Ink visual system for the E-Ink theme.
5. Keep color-theme styling isolated under `body[data-theme="color"]`.

Run the page checks and sync tests, and validate local HTML and JavaScript
before publishing:

```sh
python3 .github/scripts/check_page.py
python3 .github/scripts/test_sync_releases.py
```

```sh
python3 -m http.server 4173
python3 - <<'PY'
import re
import subprocess

html = open("index.html", encoding="utf-8").read()
script = re.search(r"<script>([\s\S]*?)</script>", html)
assert script
subprocess.run(["node", "-e", "new Function(process.argv[1])", script.group(1)],
               check=True)
PY
```

Open <http://localhost:4173/> and check both languages and themes.

## Release synchronization

The supported download keys are:

- `apple-silicon`
- `intel`
- `universal`
- `windows-setup`
- `windows-portable`
- `linux-x86_64`
- `linux-aarch64`

Before changing the updater:

1. Run unit tests:

   ```sh
   python3 .github/scripts/test_sync_releases.py
   ```

2. Run it against the live latest release:

   ```sh
   python3 .github/scripts/sync-releases.py
   ```

3. Verify `index.html` only changes expected version labels and download URLs.

The updater must exclude drafts and prereleases, require stable semantic
versions, and require every supported installer asset for all three projects.
Synchronization is atomic: never publish a half-updated page if one
project's release is incomplete. Download links carry
`data-project="nuflow|nufolio|nuframe"` and `data-download` markers; version stats
carry `data-project-version`.

GitHub Actions runs the tests before the live synchronization. The workflow
runs at minute 17 UTC every six hours (cron `17 */6 * * *`) plus manual
dispatch, is serialized by a concurrency group, uses `contents: write`, and
only creates a commit (touching only `index.html`) when `index.html` differs.

## Deployment

GitHub Pages publishes `main` from the repository root. Human changes go
through pull requests, and this repository allows rebase merges only (the
release-sync bot commits directly to `main`). After a change lands, verify
the Pages build in repository Actions.

Public site:

- <https://rustednewfie.github.io/>

Source repository:

- <https://github.com/RustedNewfie/RustedNewfie.github.io>

Nuflow project:

- <https://github.com/RustedNewfie/Nuflow>

Nufolio project:

- <https://github.com/RustedNewfie/Nufolio>

Nuframe project:

- <https://github.com/RustedNewfie/Nuframe>

## Handoff

- The public site and repository must stay aligned after content or release changes.
- Report the GitHub Pages build status; do not claim deployment succeeded until
  the Pages workflow reports a completed build.
- Report test results after editing HTML or the release synchronization scripts.


## Nuflash beta card (2026-12-29)

- Card 04 / Nuflash (developer renumbered 05) presents the beta honestly:
  v0.0.3-beta prerelease published 2027-01-02, real espflash
  detect/identify/backup and guarded flashing implemented but not yet
  verified on physical hardware; erase/repair unavailable.
- Nuflash download links are manual (7 companion assets, `data-download`
  only, so recommended-download highlighting works) and it is deliberately
  NOT part of the atomic release sync: no `data-project`/
  `data-project-version` markers; `check_page.py` asserts the exact beta
  links and marker absence. Add it to the sync (script, check_page
  PROJECTS) only with its first stable release.
- The Nuframe card was missing its closing `</article>` when the Nuflash
  card was added, nesting Nuflash inside Nuframe; fixed 2026-12-29 and
  `check_page.py` now asserts balanced `<article>` tags. A stray extra
  `</div>` after the Nuflash beta note then closed its `<aside>` early,
  reflowing stats/release links outside the card (screenshot 2026-12-29
  22:47); the beta note now lives inside the downloads box
  (`.downloads-note`, the one allowed extra node) and `check_page.py`
  asserts full tag balance plus identical project-card structure
  signatures, so stats/release links must stay inside the aside.
