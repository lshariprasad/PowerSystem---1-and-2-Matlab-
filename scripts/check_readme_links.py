#!/usr/bin/env python3
"""Check README.md and its repository-local Markdown links."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
LINK_PATTERN = re.compile(r"!?(?:\[[^\]]*\])\(([^)\s]+)(?:\s+[^)]*)?\)")


def main() -> int:
    if not README.is_file() or README.stat().st_size == 0:
        print("README.md is missing or empty")
        return 1

    content = README.read_text(encoding="utf-8")
    errors: list[str] = []

    for match in LINK_PATTERN.finditer(content):
        raw = match.group(1)
        parsed = urlsplit(raw)
        if parsed.scheme or raw.startswith("#"):
            continue

        target = unquote(parsed.path)
        if not target:
            continue

        resolved = (ROOT / target).resolve()
        try:
            resolved.relative_to(ROOT)
        except ValueError:
            errors.append(f"link escapes repository: {raw}")
            continue

        if not resolved.exists():
            errors.append(f"missing local link: {raw}")

    if errors:
        print("\n".join(errors))
        return 1

    print("README exists and all local Markdown links resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
