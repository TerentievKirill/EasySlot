#!/usr/bin/env python3
"""Publish one validated card to an existing VPS over SSH/rsync."""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLUG_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
RESERVED = {"www", "mail", "api", "admin", "ftp", "smtp", "imap", "pop", "autodiscover"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slug", help="card slug / subdomain label")
    parser.add_argument("--host", required=True, help="SSH target, e.g. deploy@your-vps")
    parser.add_argument("--remote-root", default="/opt/card-factory/cards",
                        help="remote cards directory")
    parser.add_argument("--dry-run", action="store_true", help="show actions without copying")
    args = parser.parse_args()

    if not SLUG_RE.fullmatch(args.slug) or args.slug in RESERVED:
        parser.error("invalid or reserved slug")
    source = ROOT / "cards" / args.slug
    if not (source / "index.html").is_file():
        parser.error(f"missing card: {source / 'index.html'}")
    if not re.fullmatch(r"[A-Za-z0-9_.@-]+", args.host):
        parser.error("invalid SSH host; use a simple user@host target")
    if not args.remote_root.startswith("/") or ".." in Path(args.remote_root).parts:
        parser.error("--remote-root must be an absolute path without '..'")

    remote = f"{args.host}:{args.remote_root.rstrip('/')}/{args.slug}/"
    command = ["rsync", "-avz"]
    if args.dry_run:
        command.append("--dry-run")
    command += [str(source) + "/", remote]
    print(" ".join(command))
    try:
        return subprocess.run(command, check=False).returncode
    except FileNotFoundError:
        print("rsync was not found. Install rsync locally and on the VPS.", file=sys.stderr)
        return 127


if __name__ == "__main__":
    raise SystemExit(main())
