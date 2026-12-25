"""Sıfırdan Markdown → HTML dönüştürücü — bağımlılıksız.

Desteklenenler:
  * başlıklar (# .. ######)
  * paragraflar
  * fenced kod blokları (```dil ... ```)
  * satır içi kod, kalın, italik, bağlantı
  * sıralı/sıralı olmayan listeler
  * alıntılar (>) — iç içe desteklenir
  * yatay çizgi (---, ***, ___)
  * HTML kaçışı (kullanıcı içeriği asla ham HTML olarak geçmez)
"""

from __future__ import annotations

import html
import re

_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
_HR = re.compile(r"^\s*(?:-{3,}|\*{3,}|_{3,})\s*$")
_UL_ITEM = re.compile(r"^\s*[-*+]\s+(.*)$")
_OL_ITEM = re.compile(r"^\s*\d+[.)]\s+(.*)$")
_FENCE = re.compile(r"^```(.*)$")
_INLINE_CODE = re.compile(r"`([^`]+)`")
_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_ITALIC = re.compile(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)")
_PLACEHOLDER = "\x00CODE{}\x00"


def escape_html(text: str) -> str:
    return html.escape(text, quote=True)


def render_inline(text: str) -> str:
    """Satır içi biçimleri HTML'e çevir; önce her şeyi kaçır."""
    # Satır içi kodları yer tutucuyla koru (içindeki * işlenmesin)
    codes: list[str] = []

    def stash(match: re.Match) -> str:
        codes.append(f"<code>{escape_html(match.group(1))}</code>")
        return _PLACEHOLDER.format(len(codes) - 1)

    protected = _INLINE_CODE.sub(stash, text)
    escaped = escape_html(protected)

    escaped = _LINK.sub(lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', escaped)
    escaped = _BOLD.sub(r"<strong>\1</strong>", escaped)
    escaped = _ITALIC.sub(r"<em>\1</em>", escaped)

    for index, code in enumerate(codes):
        escaped = escaped.replace(_PLACEHOLDER.format(index), code)
    return escaped


def _is_block_start(line: str) -> bool:
    return bool(
        _HEADING.match(line)
        or _FENCE.match(line)
        or line.lstrip().startswith(">")
        or _UL_ITEM.match(line)
        or _OL_ITEM.match(line)
        or _HR.match(line)
    )


def render_markdown(text: str) -> str:
    """Markdown metnini HTML parçasına çevir."""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = []
    index = 0

    while index < len(lines):
        line = lines[index]

        if not line.strip():
            index += 1
            continue

        fence = _FENCE.match(line)
        if fence:
            language = fence.group(1).strip()
            body: list[str] = []
            index += 1
            while index < len(lines) and not lines[index].startswith("```"):
                body.append(lines[index])
                index += 1
            index += 1  # kapanış ``` satırı
            class_attr = f' class="language-{escape_html(language)}"' if language else ""
            out.append(f"<pre><code{class_attr}>{escape_html(chr(10).join(body))}</code></pre>")
            continue

        heading = _HEADING.match(line)
        if heading:
            level = len(heading.group(1))
            out.append(f"<h{level}>{render_inline(heading.group(2).strip())}</h{level}>")
            index += 1
            continue

        if _HR.match(line):
            out.append("<hr>")
            index += 1
            continue

        if line.lstrip().startswith(">"):
            quoted: list[str] = []
            while index < len(lines) and lines[index].lstrip().startswith(">"):
                quoted.append(re.sub(r"^\s*>\s?", "", lines[index]))
                index += 1
            out.append("<blockquote>" + render_markdown("\n".join(quoted)) + "</blockquote>")
            continue

        if _UL_ITEM.match(line) or _OL_ITEM.match(line):
            ordered = bool(_OL_ITEM.match(line)) and not _UL_ITEM.match(line)
            pattern = _OL_ITEM if ordered else _UL_ITEM
            items: list[str] = []
            while index < len(lines):
                match = pattern.match(lines[index])
                if not match:
                    break
                items.append(f"<li>{render_inline(match.group(1).strip())}</li>")
                index += 1
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(items) + f"</{tag}>")
            continue

        paragraph = [line.strip()]
        index += 1
        while index < len(lines) and lines[index].strip() and not _is_block_start(lines[index]):
            paragraph.append(lines[index].strip())
            index += 1
        out.append(f"<p>{render_inline(' '.join(paragraph))}</p>")

    return "\n".join(out)


DOCUMENT_STYLE = """
:root { color-scheme: light dark; }
body { margin: 0; background: #0f1117; color: #e6e9f0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, sans-serif; }
main { max-width: 760px; margin: 0 auto; padding: 40px 24px 80px; line-height: 1.65; }
h1, h2, h3, h4, h5, h6 { line-height: 1.25; margin: 1.6em 0 .6em; }
h1 { font-size: 2rem; border-bottom: 1px solid #2a3142; padding-bottom: .3em; }
h2 { font-size: 1.5rem; border-bottom: 1px solid #222938; padding-bottom: .25em; }
a { color: #6ee7b7; }
code { background: #1a2030; padding: .15em .4em; border-radius: 5px; font-size: .92em; }
pre { background: #161b26; border: 1px solid #252d3f; border-radius: 10px;
  padding: 14px 16px; overflow-x: auto; }
pre code { background: none; padding: 0; }
blockquote { margin: 1em 0; padding: .4em 1em; border-left: 3px solid #e8b04b;
  background: #161b26; border-radius: 0 8px 8px 0; }
ul, ol { padding-left: 1.4em; }
hr { border: 0; border-top: 1px solid #2a3142; margin: 2em 0; }
""".strip()


def render_document(text: str, title: str = "Belge") -> str:
    """Tam HTML belgesi (stil dahil) üret."""
    body = render_markdown(text)
    return (
        "<!doctype html>\n"
        '<html lang="tr">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{escape_html(title)}</title>\n"
        f"<style>\n{DOCUMENT_STYLE}\n</style>\n"
        "</head>\n"
        "<body>\n"
        f"<main>\n{body}\n</main>\n"
        "</body>\n"
        "</html>\n"
    )
