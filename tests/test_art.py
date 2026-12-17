"""The artwork must stay safe and self-contained for GitHub's <img> sandbox."""
import importlib.util
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_art", ROOT / "scripts" / "build_art.py")
art = importlib.util.module_from_spec(spec)
spec.loader.exec_module(art)
SVG = "{http://www.w3.org/2000/svg}"


class ArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = art.build()

    def test_every_svg_is_wellformed_and_titled(self):
        for name, text in self.out.items():
            root = ET.fromstring(text)
            self.assertEqual(root.tag, SVG + "svg", name)
            self.assertTrue(root.find(SVG + "title").text.strip(), name)

    def test_nothing_external_or_executable(self):
        for name, text in self.out.items():
            self.assertNotIn("<script", text, name)
            self.assertNotIn("foreignObject", text, name)
            for ref in re.findall(r'(?:href|src)="([^"]+)"', text):
                self.assertTrue(ref.startswith(("data:image/jpeg;base64,", "#")), (name, ref[:40]))

    def test_motion_respects_reduced_motion(self):
        for name, text in self.out.items():
            if "animation:" in text:
                self.assertIn("prefers-reduced-motion:reduce", text, name)

    def test_ids_are_unique(self):
        for name, text in self.out.items():
            ids = re.findall(r'\sid="([^"]+)"', text)
            self.assertEqual(len(ids), len(set(ids)), name)

    def test_build_is_deterministic(self):
        self.assertEqual(art.build(), self.out)

    def test_pixel_font_glyphs_are_5x7(self):
        for ch, bits in art.FONT.items():
            if ch != " ":
                self.assertEqual(len(bits), 35, ch)

    def test_readme_assets_exist(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for path in re.findall(r'(?:src|srcset)="\./([^"]+)"', readme):
            self.assertTrue((ROOT / path).is_file(), path)


if __name__ == "__main__":
    unittest.main()
