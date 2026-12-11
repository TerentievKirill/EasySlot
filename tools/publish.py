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
REMOTE_PATH_RE = re.compile(r"^/[A-Za-z0-9_./-]+$")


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
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.@-]*", args.host) or args.host.count("@") > 1:
        parser.error("invalid SSH host; use a simple user@host target")
    if not REMOTE_PATH_RE.fullmatch(args.remote_root) or ".." in Path(args.remote_root).parts:
        parser.error("--remote-root must be a simple absolute path without '..'")

    check = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "validate.py"), args.slug],
        check=False,
    )
    if check.returncode:
        return check.returncode

    remote_dir = f"{args.remote_root.rstrip('/')}/{args.slug}"
    if args.dry_run:
        print(f"Would create remote directory: {args.host}:{remote_dir}")
        print(f"Would rsync {source}/ -> {args.host}:{remote_dir}/")
        return 0

    mkdir = ["ssh", args.host, f"mkdir -p -- {remote_dir}"]
    try:
        result = subprocess.run(mkdir, check=False)
        if result.returncode:
            return result.returncode
        command = ["rsync", "-avz", str(source) + "/", f"{args.host}:{remote_dir}/"]
        return subprocess.run(command, check=False).returncode
    except FileNotFoundError as exc:
        print(f"Required command not found: {exc.filename}", file=sys.stderr)
        return 127


if __name__ == "__main__":
    raise SystemExit(main())
