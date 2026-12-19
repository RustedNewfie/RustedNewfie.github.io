import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("sync-nuflow-release.py")
SPEC = importlib.util.spec_from_file_location("sync_nuflow_release", SCRIPT)
SYNC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SYNC)


def release(version="0.9.17"):
    tag = f"v{version}"
    return {
        "tag_name": tag,
        "draft": False,
        "prerelease": False,
        "assets": [
            {
                "name": f"Nuflow-{version}-{architecture}.dmg",
                "browser_download_url": (
                    f"https://github.com/RustedNewfie/Nuflow/releases/download/"
                    f"{tag}/Nuflow-{version}-{architecture}.dmg"
                ),
            }
            for architecture in SYNC.ARCHITECTURES
        ],
    }


class ReleaseSyncTests(unittest.TestCase):
    def setUp(self):
        self.page = Path("index.html").read_text(encoding="utf-8")

    def test_updates_version_labels_and_each_installer_url(self):
        updated = SYNC.update_page(self.page, release())
        self.assertIn("Download for macOS · v0.9.17", updated)
        self.assertIn("Pobierz na macOS · v0.9.17", updated)
        self.assertIn('<div class="stat"><strong>0.9.17</strong>', updated)
        for architecture in SYNC.ARCHITECTURES:
            self.assertIn(
                f"Nuflow-0.9.17-{architecture}.dmg",
                updated,
            )
        self.assertNotIn("0.9.16", updated)

    def test_missing_installer_fails_without_returning_updated_page(self):
        invalid_release = release()
        invalid_release["assets"].pop()
        with self.assertRaisesRegex(ValueError, "missing installer assets"):
            SYNC.update_page(self.page, invalid_release)

    def test_prerelease_is_rejected(self):
        invalid_release = release()
        invalid_release["prerelease"] = True
        with self.assertRaisesRegex(ValueError, "published, stable"):
            SYNC.update_page(self.page, invalid_release)


if __name__ == "__main__":
    unittest.main()
