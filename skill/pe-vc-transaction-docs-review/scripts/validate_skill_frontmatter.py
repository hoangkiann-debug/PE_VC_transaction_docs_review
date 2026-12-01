#!/usr/bin/env python3
"""Validate the canonical Codex skill frontmatter without external packages."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


ALLOWED_TOP_LEVEL = {"name", "description", "license", "allowed-tools", "metadata"}
WORKBUDDY_EXTRA_KEYS = {"slug", "version", "displayName", "summary", "tags", "homepage"}
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TOP_LEVEL_KEY_RE = re.compile(r"^([A-Za-z][A-Za-z0-9_-]*):(?:\s|$)")


def parse_frontmatter(path: Path) -> tuple[dict[str, str], dict[str, str], list[str]]:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise ValueError("SKILL.md frontmatter is not closed")
    block = text[4:end]
    values: dict[str, str] = {}
    metadata_values: dict[str, str] = {}
    keys: list[str] = []
    in_metadata = False
    for line in block.splitlines():
        if not line or line.lstrip().startswith("#"):
            continue
        if line[0].isspace():
            if in_metadata:
                stripped = line.strip()
                meta_match = TOP_LEVEL_KEY_RE.match(stripped)
                if meta_match:
                    metadata_values[meta_match.group(1)] = stripped.split(":", 1)[1].strip().strip('"\'')
            continue
        match = TOP_LEVEL_KEY_RE.match(line)
        if not match:
            raise ValueError(f"invalid top-level frontmatter line: {line!r}")
        key = match.group(1)
        keys.append(key)
        values[key] = line.split(":", 1)[1].strip().strip('"\'')
        in_metadata = key == "metadata"
    return values, metadata_values, keys


def detect_platform(skill_dir: Path | None, keys: list[str]) -> str:
    key_set = set(keys)
    if skill_dir is not None and (
        (skill_dir / "_skillhub_meta.json").is_file() or (skill_dir / "_meta.json").is_file()
    ):
        return "workbuddy"
    if WORKBUDDY_EXTRA_KEYS.issubset(key_set):
        return "workbuddy"
    return "codex"


def validate(skill: Path, platform: str = "codex") -> list[str]:
    skill_dir = skill if skill.is_dir() else skill.parent
    skill_md = skill / "SKILL.md" if skill.is_dir() else skill
    errors: list[str] = []
    try:
        values, metadata_values, keys = parse_frontmatter(skill_md)
    except (OSError, UnicodeError, ValueError) as exc:
        return [str(exc)]
    resolved_platform = detect_platform(skill_dir, keys) if platform == "auto" else platform
    allowed = ALLOWED_TOP_LEVEL | WORKBUDDY_EXTRA_KEYS if resolved_platform == "workbuddy" else ALLOWED_TOP_LEVEL
    duplicate = sorted({key for key in keys if keys.count(key) > 1})
    if duplicate:
        errors.append(f"duplicate top-level key(s): {duplicate}")
    unexpected = sorted(set(keys) - allowed)
    if unexpected:
        errors.append(f"unexpected top-level key(s): {unexpected}")
    if resolved_platform == "workbuddy":
        missing_wb = sorted(key for key in WORKBUDDY_EXTRA_KEYS if not values.get(key))
        if missing_wb:
            errors.append(f"missing required WorkBuddy top-level key(s): {missing_wb}")
        for top_key, meta_key in (
            ("slug", "slug"),
            ("version", "version"),
            ("displayName", "display-name"),
            ("summary", "summary"),
            ("homepage", "homepage"),
        ):
            if values.get(top_key) and metadata_values.get(meta_key) and values[top_key] != metadata_values[meta_key]:
                errors.append(f"WorkBuddy {top_key} does not match metadata.{meta_key}")
    for required in ("name", "description"):
        if not values.get(required):
            errors.append(f"missing required top-level key: {required}")
    name = values.get("name", "")
    if name and (not NAME_RE.fullmatch(name) or len(name) > 64):
        errors.append("name must be lowercase hyphen-case and no longer than 64 characters")
    description = values.get("description", "")
    if len(description) > 1024:
        errors.append("description must be no longer than 1024 characters")
    if "<" in description or ">" in description:
        errors.append("description must not contain angle brackets")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill", type=Path)
    parser.add_argument("--platform", choices=("auto", "codex", "workbuddy"), default="auto")
    args = parser.parse_args()
    errors = validate(args.skill, platform=args.platform)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        print(f"FAILED: {len(errors)} frontmatter error(s)", file=sys.stderr)
        return 1
    print(f"OK: skill frontmatter validated ({args.platform})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
