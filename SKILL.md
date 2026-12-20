---
name: rustednewfie-profile-maintainer
description: maintain RustedNewfie's one-page GitHub Pages portfolio, bilingual EN/PL translations, E-Ink and color themes, Nuflow and Nufolio project cards, download links, GoatCounter analytics, and Nuflow release synchronization.
---
# RustedNewfie profile-site maintenance

## Read first

Read `README.md`, `index.html`, `.github/workflows/sync-nuflow-release.yml`,
and `.github/scripts/sync-nuflow-release.py` before making changes.

This repository is a static GitHub Pages site. It has no package manifest,
frontend build, or server-side runtime.

## Product structure

- `index.html` contains HTML, CSS, translations, theme logic, language logic,
  release download buttons, and GoatCounter integration.
- `assets/icon_lineart_squircle.png` and `assets/nufolio-icon.png` are the Nuflow and Nufolio project icons.
- `.github/scripts/sync-nuflow-release.py` reads the latest stable Nuflow
  release and updates the version and installer links.
- `.github/scripts/test_sync_nuflow_release.py` verifies synchronization behavior.
- `.github/workflows/sync-nuflow-release.yml` runs synchronization every six
  hours and supports manual runs.

## Product invariants

- Keep English and Polish content complete.
- Polish browser locales should use Polish; every other locale should use English.
- Preserve manual language choice after it is selected.
- Preserve the E-Ink and color theme controls and persisted theme preference.
- Keep the Nuflow project, developer, download, and external repository links intact.
- Keep both project cards and their bilingual descriptions; Nufolio's version and assets currently reflect its latest published release.
- Keep download links as direct assets from
  `RustedNewfie/Nuflow/releases/download`.
- Keep Nuflow download keys synchronized for all targets: Apple Silicon, Intel,
  Universal, Windows setup, Windows portable, Linux x86_64 AppImage, and Linux
  ARM64 AppImage.
- Keep Nufolio download links tied to published assets from
  `RustedNewfie/Nufolio/releases/download`; its release links are currently maintained manually.
- Do not display GoatCounter or other analytics data on the public page.
- Keep the canonical link, favicon, and Open Graph/Twitter meta in the page head; the static HTML fallback text must match the English translations, since crawlers see it before JavaScript runs.
- Do not commit secrets or tracking credentials.
- Keep Nuflow's links and visible version synced with its latest stable release; keep Nufolio's card synced with its latest published release.

## Page maintenance

1. Make focused edits in `index.html`.
2. Add matching English and Polish values for every new `data-i18n` key.
3. Preserve responsive behavior at desktop and mobile widths.
4. Use the existing square 1px E-Ink visual system for the E-Ink theme.
5. Keep color-theme styling isolated under `body[data-theme="color"]`.

Validate local HTML and JavaScript before publishing:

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
   python3 .github/scripts/test_sync_nuflow_release.py
   ```

2. Run it against the live latest release:

   ```sh
   python3 .github/scripts/sync-nuflow-release.py
   ```

3. Verify `index.html` only changes expected version labels and download URLs.

The updater must exclude drafts and prereleases, require stable semantic
versions, and require every supported installer asset. Never publish partial
download sections if an asset is missing.

GitHub Actions runs the tests before the live synchronization. The workflow
uses `contents: write` and only creates a commit when `index.html` differs.

## Deployment

GitHub Pages publishes `main` from the repository root. Push changes to `main`
and verify the Pages build in repository Actions.

Public site:

- <https://rustednewfie.github.io/>

Source repository:

- <https://github.com/RustedNewfie/RustedNewfie.github.io>

Nuflow project:

- <https://github.com/RustedNewfie/Nuflow>

Nufolio project:

- <https://github.com/RustedNewfie/Nufolio>

## Handoff

- The public site and repository must stay aligned after content or release changes.
- Report the GitHub Pages build status; do not claim deployment succeeded until
  the Pages workflow reports a completed build.
- Report test results after editing HTML or the release synchronization scripts.
