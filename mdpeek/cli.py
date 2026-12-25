"""mdpeek komut satırı."""

from __future__ import annotations

import argparse
import os
import sys

from . import __version__
from .parser import render_document, render_markdown


def cmd_convert(args: argparse.Namespace) -> int:
    try:
        with open(args.file, "r", encoding="utf-8") as handle:
            source = handle.read()
    except OSError as exc:
        print(f"mdpeek: dosya okunamadı: {exc}", file=sys.stderr)
        return 1

    if args.fragment:
        output = render_markdown(source)
    else:
        title = args.title or os.path.splitext(os.path.basename(args.file))[0]
        output = render_document(source, title=title)

    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as handle:
                handle.write(output)
        except OSError as exc:
            print(f"mdpeek: yazılamadı: {exc}", file=sys.stderr)
            return 1
        print(f"yazıldı: {args.output}", file=sys.stderr)
    else:
        print(output)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mdpeek",
        description="Markdown dosyasını HTML'e çevir — sıfırdan, bağımlılıksız.",
    )
    parser.add_argument("--version", action="version", version=f"mdpeek {__version__}")
    parser.add_argument("file", help="Markdown dosyası")
    parser.add_argument("-o", "--output", help="çıktı dosyası (yoksa stdout)")
    parser.add_argument("--title", help="HTML belge başlığı (varsayılan: dosya adı)")
    parser.add_argument("--fragment", action="store_true", help="tam belge değil, HTML parçası üret")
    parser.set_defaults(func=cmd_convert)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
