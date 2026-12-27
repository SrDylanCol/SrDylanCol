"""Offline checks for the project cards displayed in the profile README."""

from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
CARDS = ROOT / "assets/cards-v1"
NS = {"s": "http://www.w3.org/2000/svg"}
REPOS = {"jobdevs": "Jobdevs", "pptmaps": "PPTMaps", "restoos": "RestoOs"}


class CardTests(unittest.TestCase):
    def setUp(self):
        self.readme = (ROOT / "README.md").read_text(encoding="utf-8")

    def link_around(self, name):
        match = re.search(
            rf'<a href="([^"]+)">\s*<img src="assets/cards-v1/{name}\.svg"[^>]*>\s*</a>',
            self.readme)
        return match and match[1]

    def test_clicking_a_project_card_opens_its_repository(self):
        for name, repo in REPOS.items():
            with self.subTest(name=name):
                self.assertEqual(self.link_around(name),
                                 f"https://github.com/SrDylanCol/{repo}")

    def test_project_cards_always_fit_in_one_row(self):
        widths = [float(re.search(rf'cards-v1/{name}\.svg" width="([\d.]+)%"',
                                  self.readme)[1]) for name in REPOS]
        self.assertEqual(len(set(widths)), 1)
        self.assertLess(sum(widths), 97)  # leaves room for the gaps on phones

    def test_contact_buttons_are_links(self):
        self.assertTrue(self.link_around("email").startswith("mailto:"))
        self.assertTrue(self.link_around("discord").startswith("https://discord.com/users/"))

    def test_private_project_is_shown_without_a_repository_link(self):
        self.assertIn("assets/cards-v1/finca.svg", self.readme)
        self.assertIsNone(self.link_around("finca"))

    def test_cards_are_accessible_and_self_contained(self):
        for name in ("finca", *REPOS, "email", "discord"):
            with self.subTest(name=name):
                source = (CARDS / f"{name}.svg").read_text(encoding="utf-8")
                root = ET.fromstring(source)
                self.assertTrue(root.find("s:title", NS).text)
                self.assertTrue(root.find("s:desc", NS).text)
                self.assertIn("prefers-reduced-motion", source)
                self.assertLess(len(source), 120_000)
                for tag in ("script", "foreignObject", "image"):
                    self.assertFalse(root.findall(f".//s:{tag}", NS))


if __name__ == "__main__":
    unittest.main()
