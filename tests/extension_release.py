"""Check browser-specific versions, reproducibility and release packaging."""
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import package


class ExtensionReleaseTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.dist = self.root / "dist"
        self.dist.mkdir()
        source = self.root / "extension"
        shutil.copytree(ROOT / "extension", source)
        for name, version in [("manifest.json", "1.2.3"), ("manifest.firefox.json", "1.2.4")]:
            path = source / name
            doc = json.loads(path.read_bytes())
            doc["version"] = version
            path.write_text(json.dumps(doc), encoding="utf8")
        self.browser = "Rivulo-1.2.3-browser-extension.zip"
        self.firefox = "Rivulo-1.2.4-firefox-extension.zip"

    def bundle(self, store=False):
        with patch.object(package, "ROOT", self.root):
            archives = package.extensions(self.dist, store=store)
        return {p.name: package.digest(p) for p in archives}

    def test_packages(self):
        for store in (False, True):
            with self.subTest(store=store):
                first = self.bundle(store)
                self.assertEqual(set(first), {self.browser, self.firefox})
                os.utime(self.root / "extension/background.js", (946684800, 946684800))
                self.assertEqual(first, self.bundle(store))
                with zipfile.ZipFile(self.dist / self.browser) as z:
                    self.assertEqual("key" in json.loads(z.read("manifest.json")), not store)
                    self.assertNotIn("manifest.firefox.json", z.namelist())
                with zipfile.ZipFile(self.dist / self.firefox) as z:
                    doc = json.loads(z.read("manifest.json"))
                    self.assertEqual(doc["browser_specific_settings"]["gecko"]["id"], "rivulo@farnaherry.github.io")
                if not store:
                    sums = (self.dist / "SHA256SUMS").read_text().splitlines()
                    self.assertEqual({name: sha for sha, name in map(str.split, sums)}, first)

    def test_tag_matches_newest_manifest(self):
        with patch.object(package, "ROOT", self.root):
            package.check_tag("v1.2.4")
            for tag in ("v1.2.3", "v1.2.5", "v1.2.4-beta"):
                with self.assertRaises(ValueError):
                    package.check_tag(tag)

    def test_mislabeled_firefox_package(self):
        source = self.root / "extension"
        shutil.copyfile(source / "manifest.json", source / "manifest.firefox.json")
        with self.assertRaisesRegex(ValueError, "Unexpected browser"):
            self.bundle()


if __name__ == "__main__":
    unittest.main()
