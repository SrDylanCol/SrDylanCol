"""Offline regression checks for the generated profile panels."""

import importlib.util
from pathlib import Path
import re
import tempfile
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("panels", ROOT / "scripts/panels.py")
panels = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(panels)
NS = {"s": "http://www.w3.org/2000/svg"}


class PanelTests(unittest.TestCase):
    def test_readme_images_and_project_links(self):
        class Images(HTMLParser):
            def __init__(self):
                super().__init__()
                self.links = []
                self.stack = []

            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if tag not in ("img", "source", "br"):
                    self.stack.append(tag)
                if tag == "a":
                    self.links.append(attrs["href"])
                if tag in ("img", "source"):
                    path = attrs.get("src", attrs.get("srcset"))
                    if not path or (not path.startswith("https://") and not (ROOT / path).is_file()):
                        raise AssertionError(f"Missing image: {path}")
                    if tag == "img" and not attrs.get("alt"):
                        raise AssertionError("Missing image alt text")

            def handle_endtag(self, tag):
                if not self.stack or self.stack.pop() != tag:
                    raise AssertionError(f"Mismatched tag: {tag}")

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        parser = Images()
        parser.feed(readme)
        parser.links += re.findall(r"\]\(([^)\s]+)\)", readme)
        self.assertFalse(parser.stack)
        self.assertIn("https://github.com/SrDylanCol", parser.links)
        for name in ("Jobdevs", "PPTMaps", "RestoOs"):
            self.assertIn(f"https://github.com/SrDylanCol/{name}", parser.links)
        self.assertIn("assets/banner.v14.svg", readme)
        self.assertNotIn("MrDylanDev", readme)
        banner = (ROOT / "assets/banner.v14.svg").read_text(encoding="utf-8")
        ET.fromstring(banner)
        self.assertIn("SrDylanCol", banner)
        for line in ("React · JavaScript · HTML · CSS",
                     "Available for Full Stack roles"):
            self.assertIn(line, banner)
        # Bone terminal with a black portrait panel; bone dots keep it positive.
        self.assertIn('<rect x="13" y="13" width="1154" height="734" rx="13" '
                      'fill="#EFE6D2"', banner)
        self.assertIn('<rect x="35" y="88" width="418" height="622" rx="6" '
                      'fill="#14120E"', banner)
        # The GNU head licence requires attribution to travel with the image.
        for credit in ("Aurélio A. Heckert", "CC BY-SA 2.0"):
            self.assertIn(credit, banner)
        description = ET.fromstring(banner).find("s:desc", NS).text
        for figure in ("Tux", "GNU", "Docker", "Python", "Rust", "PostgreSQL",
                       "Kubernetes"):
            self.assertIn(figure, description)
        # Profile lines must stay readable once GitHub scales the banner down.
        sizes = [int(n) for n in re.findall(
            r'font-size="(\d+)"><tspan', banner)]
        self.assertEqual(len(sizes), 12)
        self.assertGreaterEqual(min(sizes), 22)
        for removed in ("MrDylanDev", "learning:", "contact:", "#00FF41"):
            self.assertNotIn(removed, banner)
        self.assertFalse(any(0x1F000 <= ord(c) <= 0x1FAFF
                             or 0x2600 <= ord(c) <= 0x27BF
                             for c in readme))

    def test_cli_generates_assets_in_selected_directory(self):
        with tempfile.TemporaryDirectory(prefix="profile-cli-") as tmp:
            result = subprocess.run(
                [sys.executable, "-B", str(ROOT / "scripts/panels.py"), "--output-dir", tmp],
                capture_output=True, text=True, cwd=tmp,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")
            self.assertIn("wrote 20 panels", result.stdout)
            self.assertEqual(len(list(Path(tmp).glob("*.svg"))), 20)

    def test_complete_themed_animated_set_is_reproducible(self):
        with tempfile.TemporaryDirectory(prefix="profile-panels-") as tmp:
            out = Path(tmp)
            banner = out / "banner-dark.v10.svg"
            banner.write_text("unchanged banner", encoding="utf-8")
            panels.generate(out)
            first = {p.name: p.read_bytes() for p in out.glob("*.svg")}
            panels.generate(out)
            self.assertEqual(first, {p.name: p.read_bytes() for p in out.glob("*.svg")})
            self.assertEqual(banner.read_text(), "unchanged banner")
            expected = {f"{name}-{theme}.svg" for name in panels.NAMES
                        for theme in ("dark", "light")}
            self.assertEqual(set(first) - {banner.name}, expected)
            for name in expected:
                with self.subTest(name=name):
                    root = ET.fromstring(first[name])
                    self.assertIsNotNone(root.find("s:title", NS))
                    self.assertIsNotNone(root.find("s:desc", NS))
                    self.assertIsNotNone(root.find(".//s:animate", NS))
                    self.assertIn("prefers-reduced-motion", first[name].decode())
                    self.assertLess(len(first[name]), 25_000)
                    self.assertFalse(root.findall(".//s:script", NS))
                    self.assertFalse(root.findall(".//s:foreignObject", NS))
                    self.assertFalse(root.findall(".//s:image", NS))
                    self.assertFalse(any(0x1F000 <= ord(c) <= 0x1FAFF
                                         or 0x2600 <= ord(c) <= 0x27BF
                                         for c in first[name].decode()))

    def test_project_facts_and_static_content_survive_without_animation(self):
        with tempfile.TemporaryDirectory(prefix="profile-facts-") as tmp:
            out = Path(tmp)
            panels.generate(out)
            for theme in ("dark", "light"):
                private = ET.parse(out / f"finca-{theme}.svg")
                text = " ".join(private.getroot().itertext())
                self.assertIn("EN PRODUCCIÓN", text)
                self.assertIn("WhatsApp", text)
                robot = ET.parse(out / f"mrrobot-{theme}.svg")
                text = " ".join(robot.getroot().itertext())
                self.assertIn("NO INICIADO", text)
                self.assertIn("Pentesting con IA", text)
                self.assertIn("Idea de sistema RAG", text)
                for name in panels.NAMES:
                    root = ET.parse(out / f"{name}-{theme}.svg").getroot()
                    for node in root.findall(".//s:text", NS):
                        self.assertNotEqual(node.get("opacity"), "0")
                        self.assertNotIn("motion", node.get("class", ""))


if __name__ == "__main__":
    unittest.main()
