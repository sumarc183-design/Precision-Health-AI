"""Contrôle hors ligne des liens Markdown internes du dépôt."""
import posixpath
import re
import subprocess
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def anchors(markdown):
    titles = re.findall(r"^#{1,6} (.+)$", markdown, re.MULTILINE)
    return {re.sub(r"[^\w -]", "", t.strip().lower()).replace(" ", "-") for t in titles}


def broken_links(page, content, tracked):
    for link in re.findall(r"\]\(([^)\s]+)\)", content):
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue
        path = unquote(url.path)
        dest = posixpath.normpath(posixpath.join(posixpath.dirname(page), path)) if path else page
        if dest not in tracked:
            yield link
        elif url.fragment and dest.endswith(".md"):
            if unquote(url.fragment) not in anchors((ROOT / dest).read_text(encoding="utf-8")):
                yield link


class DocumentationTests(unittest.TestCase):
    def test_internal_links(self):
        if not (ROOT / ".git").exists():
            self.skipTest("Inventaire Git indisponible dans une archive")
        tracked = set(subprocess.check_output(
            ["git", "ls-files", "-z"], cwd=ROOT).decode("utf-8").split("\0"))
        for page in sorted(tracked):
            if page == "README.md" or (page.startswith("docs/") and page.endswith(".md")):
                with self.subTest(page=page):
                    text = (ROOT / page).read_text(encoding="utf-8")
                    self.assertEqual(list(broken_links(page, text, tracked)), [])

    def test_missing_file_case_and_heading(self):
        text = "[a](readme.md) [b](docs/absent.md) [c](#absent) [d](https://example.org)"
        self.assertEqual(list(broken_links("README.md", text, {"README.md"})),
                         ["readme.md", "docs/absent.md", "#absent"])
