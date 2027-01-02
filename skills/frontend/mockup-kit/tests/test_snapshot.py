#!/usr/bin/env python3
"""Unit tests for scripts/snapshot.py (no browser needed)."""

import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "snapshot.py"
SPEC = importlib.util.spec_from_file_location("snapshot", SCRIPT)
snapshot = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(snapshot)


class FakeResponse:
    def __init__(self, body: bytes, content_type: str = "image/png", ok: bool = True):
        self._body = body
        self.headers = {"content-type": content_type}
        self.ok = ok

    def body(self) -> bytes:
        return self._body


class FakeRequest:
    def __init__(self, mapping: dict[str, FakeResponse]):
        self.mapping = mapping
        self.calls: list[str] = []

    def get(self, url: str) -> FakeResponse:
        self.calls.append(url)
        return self.mapping.get(url, FakeResponse(b"", ok=False))


class FakePage:
    def __init__(self, mapping: dict[str, FakeResponse]):
        self.request = FakeRequest(mapping)


class SnapshotTests(unittest.TestCase):
    def test_inject_into_head_case_insensitive_outside_comments_and_textarea(self):
        html = (
            "<html><!-- </head> --><HEAD><title></head></title>"
            "<textarea></head></textarea></HEAD><body>ok</body></html>"
        )
        out = snapshot.inject_into_head(html, "<style>a{}</style>")
        self.assertEqual(out.count("<style>a{}</style>"), 1)
        self.assertIn("</textarea><style>a{}</style></HEAD>", out)

    def test_escape_style_text_does_not_emit_literal_backslash_slash(self):
        css = '/* </STYLE> */ .a::after { content: "</style>"; }'
        out = snapshot.escape_style_text(css)
        self.assertNotIn(r"<\/style", out.lower())
        self.assertNotIn("</style", out.lower())
        self.assertIn(r"\3c /style", out)

    def test_inline_css_handles_parens_in_unquoted_url_and_blocks_file_scheme(self):
        page = FakePage(
            {
                "https://example.com/assets/bg(1).png": FakeResponse(b"PNG"),
                "file:///etc/passwd": FakeResponse(b"SECRET", "text/plain"),
            }
        )
        missing: list[str] = []
        css = (
            ".a { background: url(assets/bg(1).png); }"
            " .b { background: url(file:///etc/passwd); }"
            " /* url(assets/ignored.png) */"
            ' .c::before { content: "url(assets/str.png)"; }'
        )
        out = snapshot.inline_css(page, css, "https://example.com/", missing)
        self.assertIn('url("data:image/png;base64,', out)
        self.assertNotIn("SECRET", out)
        self.assertEqual(page.request.calls, ["https://example.com/assets/bg(1).png"])
        self.assertIn("file:///etc/passwd", missing)
        self.assertIn("url(assets/ignored.png)", out)
        self.assertIn('content: "url(assets/str.png)"', out)

    def test_data_uri_blocks_file_and_non_http_schemes(self):
        page = FakePage({"file:///etc/passwd": FakeResponse(b"SECRET")})
        self.assertIsNone(snapshot.data_uri(page, "file:///etc/passwd"))
        self.assertIsNone(snapshot.data_uri(page, "ftp://example.com/x"))
        self.assertEqual(page.request.calls, [])
        self.assertEqual(snapshot.data_uri(page, "data:text/plain,ok"), "data:text/plain,ok")

    def test_transform_html_sanitizes_and_inlines_style_attrs_and_svg_style(self):
        page = FakePage(
            {
                "https://example.com/a(2).png": FakeResponse(b"IMG"),
                "https://example.com/s.png": FakeResponse(b"SVG"),
            }
        )
        missing: list[str] = []
        html = (
            '<head><meta http-equiv="Refresh" content="0;url=https://evil.example"></head>'
            '<body>'
            '<a href="javascript:alert(1)" onclick="x()">bad</a>'
            '<a href="&#106;ava&#x09;script:alert(2)">encoded</a>'
            '<form action="JAVASCRIPT:void(0)"></form>'
            '<iframe src="https://evil.example" srcdoc="<p>x</p>"></iframe>'
            '<div style="background: url(a(2).png)">hi</div>'
            '<svg><style>.p { fill: url(s.png); content: "</style>"; }</style></svg>'
            "</body>"
        )
        out = snapshot.transform_html(html, page=page, base="https://example.com/", missing=missing)
        self.assertNotIn("evil.example", out)
        self.assertNotIn("javascript:", out.lower())
        self.assertNotIn("onclick", out.lower())
        self.assertNotIn("srcdoc", out.lower())
        self.assertIn("data:image/png;base64,SU1H", out)
        self.assertIn("data:image/png;base64,U1ZH", out)
        self.assertNotIn(r"<\/style", out.lower())
        self.assertIn(r"\3c /style", out)
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
