"""parser.py testleri."""

import unittest

from mdpeek.parser import escape_html, render_document, render_inline, render_markdown


class InlineTests(unittest.TestCase):
    def test_bold(self):
        self.assertEqual(render_inline("**kalın**"), "<strong>kalın</strong>")

    def test_italic(self):
        self.assertEqual(render_inline("*italik*"), "<em>italik</em>")

    def test_inline_code(self):
        self.assertEqual(render_inline("`kod`"), "<code>kod</code>")

    def test_code_protects_asterisks(self):
        self.assertEqual(render_inline("`a*b*c`"), "<code>a*b*c</code>")

    def test_link(self):
        self.assertEqual(
            render_inline("[site](https://example.com)"),
            '<a href="https://example.com">site</a>',
        )

    def test_html_is_escaped(self):
        self.assertEqual(
            render_inline("<script>alert(1)</script>"),
            "&lt;script&gt;alert(1)&lt;/script&gt;",
        )

    def test_ampersand_escaped(self):
        self.assertEqual(escape_html("a & b"), "a &amp; b")


class HeadingTests(unittest.TestCase):
    def test_heading_levels(self):
        self.assertEqual(render_markdown("# Bir"), "<h1>Bir</h1>")
        self.assertEqual(render_markdown("### Üç"), "<h3>Üç</h3>")
        self.assertEqual(render_markdown("###### Altı"), "<h6>Altı</h6>")

    def test_heading_with_inline(self):
        self.assertEqual(render_markdown("## **Kalın** başlık"), "<h2><strong>Kalın</strong> başlık</h2>")


class BlockTests(unittest.TestCase):
    def test_paragraph(self):
        self.assertEqual(render_markdown("merhaba dünya"), "<p>merhaba dünya</p>")

    def test_multiline_paragraph_is_joined(self):
        self.assertEqual(render_markdown("birinci satır\nikinci satır"), "<p>birinci satır ikinci satır</p>")

    def test_two_paragraphs(self):
        html = render_markdown("bir\n\niki")
        self.assertEqual(html, "<p>bir</p>\n<p>iki</p>")

    def test_fenced_code_block(self):
        source = "```python\nprint('hi')\n```"
        self.assertEqual(
            render_markdown(source),
            '<pre><code class="language-python">print(&#x27;hi&#x27;)</code></pre>',
        )

    def test_code_block_escapes_html(self):
        html = render_markdown("```\n<b>x</b>\n```")
        self.assertIn("&lt;b&gt;x&lt;/b&gt;", html)

    def test_unordered_list(self):
        html = render_markdown("- bir\n- iki")
        self.assertEqual(html, "<ul><li>bir</li><li>iki</li></ul>")

    def test_ordered_list(self):
        html = render_markdown("1. bir\n2. iki")
        self.assertEqual(html, "<ol><li>bir</li><li>iki</li></ol>")

    def test_blockquote(self):
        html = render_markdown("> alıntı")
        self.assertEqual(html, "<blockquote><p>alıntı</p></blockquote>")

    def test_horizontal_rule(self):
        self.assertEqual(render_markdown("---"), "<hr>")

    def test_mixed_document(self):
        html = render_markdown("# Başlık\n\nParagraf\n\n- a\n- b")
        self.assertIn("<h1>Başlık</h1>", html)
        self.assertIn("<p>Paragraf</p>", html)
        self.assertIn("<ul><li>a</li><li>b</li></ul>", html)


class DocumentTests(unittest.TestCase):
    def test_document_has_title_and_body(self):
        html = render_document("# Merhaba", title="Test")
        self.assertTrue(html.startswith("<!doctype html>"))
        self.assertIn("<title>Test</title>", html)
        self.assertIn("<h1>Merhaba</h1>", html)

    def test_title_escaped(self):
        html = render_document("x", title="<b>")
        self.assertIn("&lt;b&gt;", html)


if __name__ == "__main__":
    unittest.main()
