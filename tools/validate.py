#!/usr/bin/env python3
"""Validate one or all static greeting cards. Standard library only."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CARDS = ROOT / "cards"
SLUG_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
RESERVED = {"www", "mail", "api", "admin", "ftp", "smtp", "imap", "pop", "autodiscover"}


def validate_card(slug: str) -> list[str]:
    if not SLUG_RE.fullmatch(slug):
        return [f"invalid slug: {slug!r}"]
    if slug in RESERVED:
        return [f"reserved subdomain: {slug}"]
    card_dir = CARDS / slug
    if not card_dir.is_dir():
        return [f"card directory not found: {card_dir}"]
    index = card_dir / "index.html"
    if not index.is_file():
        return [f"missing {index}"]
    try:
        html = index.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return [f"{index} is not valid UTF-8"]
    errors = []
    if not html.strip():
        errors.append("index.html is empty")
    if "<html" not in html.lower() or "</html>" not in html.lower():
        errors.append("index.html does not look like a complete HTML document")
    refs = re.compile(r"""(?:src|href)\s*=\s*["']([^"'#]+)["']""", re.I)
    for ref in refs.findall(html):
        if re.match(r"^(?:[a-z][a-z0-9+.-]*:|//)", ref, re.I):
            continue
        target = (card_dir / ref.split("?", 1)[0]).resolve()
        if not target.is_relative_to(card_dir.resolve()):
            errors.append(f"reference escapes card directory: {ref}")
        elif not target.exists():
            errors.append(f"missing local resource: {ref}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slug", nargs="?", help="card slug; omit to validate all cards")
    args = parser.parse_args()
    slugs = [args.slug] if args.slug else sorted(
        p.name for p in CARDS.iterdir() if p.is_dir()
    ) if CARDS.exists() else []
    if not slugs:
        print("No cards found.")
        return 1
    failed = False
    for slug in slugs:
        errors = validate_card(slug)
        if errors:
            failed = True
            print(f"FAIL {slug}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"OK   {slug}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
