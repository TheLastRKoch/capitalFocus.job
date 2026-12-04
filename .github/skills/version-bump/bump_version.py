#!/usr/bin/env python3
"""Bump the project VERSION file.

Version format is MAJOR.MINOR.PATCH.

    major  -> MAJOR+1, MINOR=0, PATCH=0   (breaking or major change)
    fix    -> PATCH+1                     (bug fix)
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

VERSION_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


def read_version(root: Path) -> tuple[int, int, int] | None:
    path = root / "VERSION"
    if not path.exists():
        return None
    raw = path.read_text(encoding="utf-8").strip()
    match = VERSION_RE.match(raw)
    if not match:
        raise SystemExit(
            f"error: {path} contains {raw!r}; expected MAJOR.MINOR.PATCH"
        )
    return tuple(int(part) for part in match.groups())


def bump(version: tuple[int, int, int], kind: str) -> tuple[int, int, int]:
    major, minor, patch = version
    if kind == "major":
        return major + 1, 0, 0
    return major, minor, patch + 1


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("kind", choices=("major", "fix"), help="bump kind")
    parser.add_argument(
        "--root",
        default=".",
        help="project root containing VERSION (default: current directory)",
    )
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        raise SystemExit(f"error: {root} is not a directory")

    current = read_version(root)
    base = current if current is not None else (0, 0, 0)
    new = bump(base, args.kind)
    new_version = ".".join(str(part) for part in new)

    (root / "VERSION").write_text(new_version + "\n", encoding="utf-8")

    old_display = ".".join(str(part) for part in base)
    action = "initialized" if current is None else "bumped"
    print(f"VERSION {action}: {old_display} -> {new_version} ({args.kind})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
