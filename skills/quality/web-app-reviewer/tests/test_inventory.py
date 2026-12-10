#!/usr/bin/env python3
"""Tests for the source half of scripts/inventory.py (no browser needed, but the module imports Playwright).

Run with: python3 -m unittest discover -s tests
"""

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "scripts", "inventory.py")

try:
    spec = importlib.util.spec_from_file_location("inventory", SCRIPT)
    inventory = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(inventory)
    HAVE_DEPS = True
except ImportError:
    HAVE_DEPS = False


def write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


@unittest.skipUnless(HAVE_DEPS, "needs Python Playwright")
class SourceTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        # A package imported by bare specifier, the way a landing page imports its tokens.
        write(self.root, "node_modules/fakekit/index.css", ":root { --kit-brand: #123; }\n")
        write(self.root, "src/styles/tokens.css", '@import "fakekit";\n.a { color: var(--kit-brand); background: var(--missing-x); }\n')
        write(
            self.root,
            "src/App.tsx",
            "import './styles/tokens.css';\nexport default function App() { return <button>x</button>; }\n"
            "const tint = '#abcdef';\n",
        )
        write(self.root, "src/Other.tsx", "import 'notinstalled';\nexport const x = 1;\n")
        write(self.root, "src/components/Card.tsx", "export const Card = 1;\n")
        write(self.root, "src/features/Card.tsx", "export const Card = 2;\n")
        write(self.root, "src/components/ui/Button.tsx", "export const B = () => <button />;\n")
        self.code = inventory.source(self.root)

    def tearDown(self):
        self._tmp.cleanup()

    def test_variables_a_bare_imported_package_defines_are_not_undefined(self):
        names = [name for name, _ in self.code["undefined"]]
        self.assertNotIn("--kit-brand", names)
        self.assertIn("--missing-x", names)

    def test_imported_packages_that_are_not_installed_are_listed(self):
        self.assertEqual(self.code["missing_packages"], ["notinstalled"])

    def test_raw_controls_outside_components_ui_are_counted(self):
        self.assertEqual(self.code["raw"]["button"], 1)

    def test_color_literals_outside_theme_files_are_counted(self):
        self.assertGreaterEqual(sum(self.code["literals"].values()), 1)

    def test_same_component_name_in_two_folders_is_a_duplicate(self):
        self.assertIn("Card", self.code["duplicates"])


if __name__ == "__main__":
    unittest.main()
