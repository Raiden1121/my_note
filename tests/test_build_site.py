"""Behavior checks for the static Pages artifact."""

import tempfile
import unittest
from pathlib import Path

from scripts.build_site import build_site


class BuildSiteTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "source"
        self.output = Path(self.temp.name) / "site"
        self.root.mkdir()
        (self.root / "catalog.html").write_text(
            "<main><!-- CATALOG_START --><!-- CATALOG_END --></main>",
            encoding="utf-8",
        )
        (self.root / "index.html").write_text(
            '<meta http-equiv="refresh" content="0; url=catalog.html">',
            encoding="utf-8",
        )

    def write(self, relative_path, text):
        destination = self.root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text, encoding="utf-8")

    def test_build_lists_nested_chinese_notes_and_copies_public_assets(self):
        self.write("大三/OB/小考.html", "<title>小考 &amp; 複習</title>")
        self.write("大四/測驗.html", "<p>No title</p>")
        self.write(".private/secret.html", "<title>Hidden</title>")
        self.write("docs/plan.html", "<title>Plan</title>")
        self.write("大三/OB/圖.svg", "<svg></svg>")

        build_site(self.root, self.output)

        self.assertTrue((self.output / "catalog.html").is_file())
        catalog = (self.output / "catalog.html").read_text(encoding="utf-8")
        self.assertIn("大三 / OB", catalog)
        self.assertIn("小考 &amp; 複習", catalog)
        self.assertIn('href="%E5%A4%A7%E4%B8%89/OB/%E5%B0%8F%E8%80%83.html"', catalog)
        self.assertIn("測驗", catalog)
        self.assertNotIn("Hidden", catalog)
        self.assertNotIn("Plan", catalog)
        self.assertNotIn('href="catalog.html"', catalog)
        self.assertTrue((self.output / "大三/OB/小考.html").is_file())
        self.assertTrue((self.output / "大三/OB/圖.svg").is_file())
        self.assertFalse((self.output / "docs/plan.html").exists())
        self.assertTrue((self.output / "index.html").is_file())

    def test_rebuild_includes_a_new_note_without_editing_catalog(self):
        self.write("大三/OB/第一篇.html", "<title>第一篇</title>")
        build_site(self.root, self.output)
        self.write("大三/OB/第二篇.html", "<title>第二篇</title>")

        build_site(self.root, self.output)

        self.assertTrue((self.output / "catalog.html").is_file())
        catalog = (self.output / "catalog.html").read_text(encoding="utf-8")
        self.assertIn("第一篇", catalog)
        self.assertIn("第二篇", catalog)
        self.assertTrue((self.output / "大三/OB/第二篇.html").is_file())

    def test_nested_index_pages_and_root_assets_are_published(self):
        self.write("大三/docs/index.html", "<title>課程首頁</title>")
        self.write("大三/OB/catalog.html", "<title>OB 清單</title>")
        self.write("styles.css", "body { color: green; }")

        build_site(self.root, self.output)

        catalog = (self.output / "catalog.html").read_text(encoding="utf-8")
        self.assertIn("課程首頁", catalog)
        self.assertIn("OB 清單", catalog)
        self.assertTrue((self.output / "大三/docs/index.html").is_file())
        self.assertTrue((self.output / "大三/OB/catalog.html").is_file())
        self.assertTrue((self.output / "styles.css").is_file())

    def test_build_refuses_an_output_that_contains_the_source(self):
        self.write("大三/筆記.html", "<title>筆記</title>")

        with self.assertRaises(ValueError):
            build_site(self.root, self.root.parent)

        self.assertTrue((self.root / "大三/筆記.html").is_file())


if __name__ == "__main__":
    unittest.main()
