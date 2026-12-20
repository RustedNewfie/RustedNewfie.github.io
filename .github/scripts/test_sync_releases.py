import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("sync-releases.py")
SPEC = importlib.util.spec_from_file_location("sync_releases", SCRIPT)
SYNC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SYNC)


def release(slug, version):
    project = SYNC.PROJECTS[slug]
    tag = f"v{version}"
    return {
        "tag_name": tag,
        "draft": False,
        "prerelease": False,
        "assets": [
            {
                "name": f"{project['name']}-{version}-{suffix}",
                "browser_download_url": (
                    f"https://github.com/{project['repository']}"
                    f"/releases/download/{tag}/"
                    f"{project['name']}-{version}-{suffix}"
                ),
            }
            for suffix in SYNC.DOWNLOADS.values()
        ],
    }


def releases(nuflow="0.10.4", nufolio="0.0.4"):
    return {
        "nuflow": release("nuflow", nuflow),
        "nufolio": release("nufolio", nufolio),
    }


class ReleaseSyncTests(unittest.TestCase):
    def setUp(self):
        self.page = Path("index.html").read_text(encoding="utf-8")

    def test_updates_both_projects(self):
        updated = SYNC.update_page(self.page, releases())
        for slug, version in (("nuflow", "0.10.4"), ("nufolio", "0.0.4")):
            project = SYNC.PROJECTS[slug]
            self.assertIn(
                f'{project["heading_key"]}: "Download · v{version}"', updated
            )
            self.assertIn(
                f'{project["heading_key"]}: "Pobierz · v{version}"', updated
            )
            self.assertIn(
                f'<strong data-project-version="{slug}">{version}</strong>',
                updated,
            )
            for key, suffix in SYNC.DOWNLOADS.items():
                self.assertIn(
                    f'data-project="{slug}" data-download="{key}" '
                    f'href="https://github.com/{project["repository"]}'
                    f"/releases/download/v{version}/"
                    f'{project["name"]}-{version}-{suffix}"',
                    updated,
                )

    def test_missing_asset_in_either_project_fails(self):
        for slug in SYNC.PROJECTS:
            invalid = releases()
            invalid[slug]["assets"].pop()
            with self.assertRaisesRegex(ValueError, "missing installer assets"):
                SYNC.update_page(self.page, invalid)

    def test_prerelease_is_rejected(self):
        invalid = releases()
        invalid["nufolio"]["prerelease"] = True
        with self.assertRaisesRegex(ValueError, "published, stable"):
            SYNC.update_page(self.page, invalid)


if __name__ == "__main__":
    unittest.main()
