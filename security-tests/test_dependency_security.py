"""Check dependency floors without installing packages or importing the application."""
from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def version(value):
    match = re.fullmatch(r"[~^]?(\d+(?:\.\d+)*)(?:\.Final|\.RELEASE)?", value)
    if not match:
        raise ValueError(f"Expected a numeric release, got {value!r}")
    return tuple(map(int, match[1].split(".")))


def check_lock(path, package, previous, floor):
    # Match every selector group, including scoped and nested dependencies.
    text = (ROOT / path).read_text(encoding="utf-8")
    pattern = rf'^"?{re.escape(package)}@[^\n]+:\n  version "([^"]+)"'
    releases = re.findall(pattern, text, re.MULTILINE)
    if previous in releases:
        raise AssertionError(f"{path} still resolves {package}@{previous}")
    return [v for v in releases if version(v) >= version(floor)]


def declared(path, package):
    manifest = json.loads((ROOT / path).read_text(encoding="utf-8"))
    return [manifest[group][package] for group in
            ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies")
            if package in manifest.get(group, {})]


class DependencySecurity(unittest.TestCase):
    def test_yarn_lock_gatsby_transformer_remark(self):
        values = check_lock("yarn.lock", "gatsby-transformer-remark", "2.6.10", "5.25.1")
        self.assertTrue(values, "Missing yarn.lock gatsby-transformer-remark")
        for value in values:
            self.assertGreaterEqual(version(value), version("5.25.1"))

    def test_yarn_lock_gatsby_plugin_sharp(self):
        values = check_lock("yarn.lock", "gatsby-plugin-sharp", "2.2.9", "4.25.1")
        self.assertTrue(values, "Missing yarn.lock gatsby-plugin-sharp")
        for value in values:
            self.assertGreaterEqual(version(value), version("4.25.1"))

    def test_yarn_lock_ua_parser_js(self):
        values = check_lock("yarn.lock", "ua-parser-js", "0.7.20", "0.7.35")
        self.assertTrue(values, "Missing yarn.lock ua-parser-js")
        for value in values:
            self.assertGreaterEqual(version(value), version("0.7.35"))

    def test_jsdom(self):
        values = declared("package.json", "jsdom")
        self.assertTrue(values, "Missing jsdom")
        for value in values:
            self.assertGreaterEqual(version(value), version("16.5.0"))

    def test_yarn_lock_codecov(self):
        values = check_lock("yarn.lock", "codecov", "2.3.1", "3.8.3")
        self.assertTrue(values, "Missing yarn.lock codecov")
        for value in values:
            self.assertGreaterEqual(version(value), version("3.8.3"))


if __name__ == "__main__":
    unittest.main()
