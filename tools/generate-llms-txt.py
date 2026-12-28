#!/usr/bin/env python3
"""Generate docs/llms.txt from README.md and git-tracked docs/*.md files.

Rewrites relative markdown doc links to canonical https://cog.run/ URLs so links
in https://cog.run/llms.txt resolve instead of returning 404.
"""

from __future__ import annotations

import pathlib
import re
import sys

SITE_BASE = "https://cog.run"
LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")


def rewrite_target(url: str) -> str:
    if re.match(r"^(?:https?://|mailto:|#)", url, re.IGNORECASE):
        return url

    path, sep, frag = url.partition("#")
    if not path.lower().endswith(".md"):
        return url

    # Normalize leading ./, ../, and docs/ prefixes
    norm = re.sub(r"^(?:\.\./|\./)+", "", path)
    if norm.startswith("docs/"):
        norm = norm[len("docs/") :]

    slug = norm[: -len(".md")]
    if slug.upper() == "README":
        dest = f"{SITE_BASE}/"
    else:
        dest = f"{SITE_BASE}/{slug}/"
    return f"{dest}#{frag}" if sep else dest


def rewrite_markdown_links(text: str) -> str:
    out: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for line in text.splitlines(keepends=True):
        m = FENCE_RE.match(line)
        if m:
            marker = m.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
            out.append(line)
            continue

        if in_fence:
            out.append(line)
        else:
            out.append(
                LINK_RE.sub(
                    lambda match: f"[{match.group(1)}]({rewrite_target(match.group(2))})",
                    line,
                )
            )
    return "".join(out)


def generate(doc_files: list[str]) -> str:
    readme_lines: list[str] = []
    for line in (
        pathlib.Path("README.md").read_text(encoding="utf-8").splitlines(keepends=True)
    ):
        if line.startswith("## Contributors"):
            break
        readme_lines.append(line)

    parts = ["".join(readme_lines)]
    for rel_path in doc_files:
        parts.append("\n\n---\n\n" + pathlib.Path(rel_path).read_text(encoding="utf-8"))

    return rewrite_markdown_links("".join(parts))


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[1] not in ("--write", "--check"):
        print(
            "Usage: generate-llms-txt.py (--write|--check) <output> [doc_files...]",
            file=sys.stderr,
        )
        return 2

    mode, target_path, doc_files = argv[1], pathlib.Path(argv[2]), argv[3:]
    content = generate(doc_files)

    if mode == "--check":
        if (
            not target_path.exists()
            or target_path.read_text(encoding="utf-8") != content
        ):
            print(
                "ERROR: docs/llms.txt is out of date. Run 'mise run docs:llm' to update.",
                file=sys.stderr,
            )
            return 1
        print("docs/llms.txt is up to date")
        return 0

    target_path.write_text(content, encoding="utf-8")
    print(f"Updated {target_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
