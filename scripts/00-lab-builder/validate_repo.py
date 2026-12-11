#!/usr/bin/env python3
"""
Repository Integrity Validator for Windows Server 2025: The Leonida Syndicate Lab.
Checks:
1. All 16 chapters (00..15) exist and contain valid YAML front matter, Tri-Mode blocks
   (Desktop GUI, Windows Admin Center Web, PowerShell CLI), and Leonida PD Troubleshooting.
2. Every relative Markdown link and image reference in root README.md, index.md, GLOSSARY.md,
   appendices/*.md, and XX-*/README.md resolves to an existing file on disk.
3. Every .svg file under images/ parses as valid XML.
"""

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
HTML_SRC_RE = re.compile(r'(?:src|href)=["\']([^"\']+)["\']')


def strip_fenced_code(md_text: str) -> str:
    return re.sub(r"```.*?```", "", md_text, flags=re.DOTALL)


def check_svg_files() -> list[str]:
    errors = []
    svg_files = list((ROOT / "images").rglob("*.svg"))
    if not svg_files:
        errors.append("No SVG files found under images/")
    for svg in svg_files:
        try:
            ET.parse(svg)
        except ET.ParseError as exc:
            errors.append(f"Invalid SVG XML in {svg.relative_to(ROOT)}: {exc}")
    return errors


def check_markdown_links() -> list[str]:
    errors = []
    md_files = [
        ROOT / "README.md",
        ROOT / "index.md",
        ROOT / "GLOSSARY.md",
        ROOT / "SUPPORT.md",
        ROOT / "CONTRIBUTING.md",
        ROOT / "scripts" / "README.md",
    ]
    md_files.extend(sorted((ROOT / "appendices").glob("*.md")))
    for ch in sorted(ROOT.glob("[0-1][0-9]-*")):
        if ch.is_dir():
            md_files.append(ch / "README.md")

    for md_path in md_files:
        if not md_path.exists():
            errors.append(f"Missing expected Markdown file: {md_path.relative_to(ROOT)}")
            continue
        raw = md_path.read_text(encoding="utf-8")
        cleaned = strip_fenced_code(raw)
        targets = MD_LINK_RE.findall(cleaned) + HTML_SRC_RE.findall(cleaned)
        for t in targets:
            t = t.strip().split(" ")[0]
            if (
                not t
                or t.startswith(("http://", "https://", "mailto:", "#", "{{", "{%"))
            ):
                continue
            rel_part = t.split("#")[0].split("?")[0]
            if not rel_part:
                continue
            if rel_part.startswith("/"):
                candidate = ROOT / rel_part.lstrip("/")
            else:
                candidate = (md_path.parent / rel_part).resolve()
            if not candidate.exists():
                errors.append(
                    f"Broken link in {md_path.relative_to(ROOT)} -> '{t}' (resolved to {candidate})"
                )
    return errors


def check_chapters() -> list[str]:
    errors = []
    chapters = sorted([p for p in ROOT.glob("[0-1][0-9]-*") if p.is_dir()])
    if len(chapters) != 16:
        errors.append(f"Expected 16 chapter directories (00..15), found {len(chapters)}")
    for ch in chapters:
        readme = ch / "README.md"
        if not readme.exists():
            errors.append(f"Missing README.md in {ch.name}")
            continue
        content = readme.read_text(encoding="utf-8")
        if not content.startswith("---"):
            errors.append(f"Missing Jekyll YAML front matter in {ch.name}/README.md")
        for mode in ('data-mode="desktop"', 'data-mode="wac"', 'data-mode="powershell"'):
            if mode not in content:
                errors.append(f"Missing Tri-Mode block ({mode}) in {ch.name}/README.md")
        if "Leonida PD" not in content and "Troubleshooting" not in content:
            errors.append(f"Missing Troubleshooting section in {ch.name}/README.md")
    return errors


def main() -> int:
    all_errors = []
    all_errors.extend(check_svg_files())
    all_errors.extend(check_chapters())
    all_errors.extend(check_markdown_links())

    if all_errors:
        print(f"VALIDATION FAILED with {len(all_errors)} issue(s):")
        for err in all_errors:
            print(f"  [ERROR] {err}")
        return 1

    svg_count = len(list((ROOT / "images").rglob("*.svg")))
    png_count = len(list((ROOT / "images").rglob("*.png")))
    ps1_count = len(list((ROOT / "scripts").rglob("*.ps1")))
    print(
        f"VALIDATION PASSED: 16/16 Tri-Mode Chapters verified | "
        f"{svg_count} SVGs valid | {png_count} PNG banners present | "
        f"{ps1_count} PowerShell scripts | 0 broken links!"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
