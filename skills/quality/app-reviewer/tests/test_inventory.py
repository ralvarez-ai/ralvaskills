#!/usr/bin/env python3
"""Tests for the source half of scripts/inventory.py (no browser needed, but the module imports Playwright).

Run with: python3 -m unittest discover -s tests
"""

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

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


@unittest.skipUnless(HAVE_DEPS, "needs Python Playwright")
class LayoutAndMonorepoTest(unittest.TestCase):
    def test_non_src_layout_and_hoisted_node_modules(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            app = ws / "apps" / "web"
            write(ws, "node_modules/hoistedkit/tokens.css", ":root { --ws-accent: #09f; }\n")
            write(app, "app/page.tsx", "import 'hoistedkit';\nexport default () => <button>go</button>;\n")
            write(app, "app/globals.css", ".x { color: var(--ws-accent); border-color: var(--nope); }\n")
            write(app, "components/Widget.vue", "<template><input /></template>\n")
            write(app, "components/Panel.svelte", "<select></select>\n")
            code = inventory.source(app)
            names = [name for name, _ in code["undefined"]]
            self.assertNotIn("--ws-accent", names)
            self.assertIn("--nope", names)
            self.assertEqual(code["missing_packages"], [])
            self.assertEqual(code["raw"]["button"], 1)
            self.assertEqual(code["raw"]["input"], 1)
            self.assertEqual(code["raw"]["select"], 1)
            self.assertEqual(code["files"], 4)


@unittest.skipUnless(HAVE_DEPS, "needs Python Playwright")
class RenderedManifestTest(unittest.TestCase):
    def test_storage_state_themes_theme_key_and_networkidle(self):
        page = MagicMock()
        page.evaluate.return_value = {
            "family": [], "size": [], "weight": [], "color": [],
            "background": [], "radius": [], "shadow": [], "controls": [], "headings": [],
        }
        ctx = MagicMock()
        ctx.new_page.return_value = page
        browser = MagicMock()
        browser.new_context.return_value = ctx
        pw = MagicMock()
        pw.chromium.launch.return_value = browser
        cm = MagicMock()
        cm.__enter__.return_value = pw
        cm.__exit__.return_value = False

        manifest = {
            "base": "http://localhost:3000",
            "themes": ["light", "dark"],
            "theme_key": "ui-theme",
            "storage_state": "auth.json",
            "routes": [{"name": "home", "path": "/"}],
        }
        with patch.object(inventory, "sync_playwright", return_value=cm):
            _, _, _, failed = inventory.rendered(manifest, 320, Path("/tmp/app"))

        self.assertEqual(failed, [])
        self.assertEqual(browser.new_context.call_count, 2)
        first_kwargs = browser.new_context.call_args_list[0].kwargs
        second_kwargs = browser.new_context.call_args_list[1].kwargs
        self.assertEqual(first_kwargs["viewport"], {"width": 320, "height": 568})
        self.assertEqual(first_kwargs["storage_state"], "/tmp/app/auth.json")
        self.assertEqual(first_kwargs["color_scheme"], "light")
        self.assertEqual(second_kwargs["color_scheme"], "dark")
        init_scripts = [c.args[0] for c in ctx.add_init_script.call_args_list]
        self.assertTrue(any("try {" in s and "localStorage.setItem" in s and "dark" in s for s in init_scripts))
        page.wait_for_load_state.assert_called_with("networkidle", timeout=15000)


if __name__ == "__main__":
    unittest.main()
