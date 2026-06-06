"""Generate grouped release notes from commit subjects (Conventional Commits)."""

from __future__ import annotations

import re
from typing import Dict, List, Optional

_CONVENTIONAL = re.compile(
    r"^(?P<type>[a-z]+)(?:\((?P<scope>[^)]+)\))?(?P<breaking>!)?:\s*(?P<subject>.+)$",
    re.IGNORECASE,
)

TYPE_SECTIONS: Dict[str, str] = {
    "feat": "Features",
    "fix": "Bug Fixes",
    "perf": "Performance",
    "refactor": "Refactoring",
    "docs": "Documentation",
    "test": "Tests",
    "build": "Build System",
    "ci": "CI",
    "style": "Styles",
    "chore": "Chores",
    "revert": "Reverts",
}

SECTION_ORDER: List[str] = [
    "Breaking Changes",
    "Features",
    "Bug Fixes",
    "Performance",
    "Refactoring",
    "Documentation",
    "Tests",
    "Build System",
    "CI",
    "Styles",
    "Chores",
    "Reverts",
    "Other",
]


def group_subjects(subjects: List[str]) -> Dict[str, List[str]]:
    """Group commit subjects into ordered sections."""
    sections: Dict[str, List[str]] = {name: [] for name in SECTION_ORDER}
    for raw in subjects:
        raw = raw.strip()
        if not raw:
            continue
        match = _CONVENTIONAL.match(raw)
        if not match:
            sections["Other"].append(raw)
            continue
        if match.group("breaking"):
            sections["Breaking Changes"].append(match.group("subject").strip())
            continue
        section = TYPE_SECTIONS.get(match.group("type").lower(), "Other")
        entry = match.group("subject").strip()
        scope = match.group("scope")
        if scope:
            entry = "**{0}:** {1}".format(scope, entry)
        sections[section].append(entry)
    return {name: items for name, items in sections.items() if items}


def render_notes(subjects: List[str], title: Optional[str] = None) -> str:
    """Render grouped commit subjects into markdown release notes."""
    lines: List[str] = []
    if title:
        lines.append("## {0}".format(title))
        lines.append("")

    sections = group_subjects(subjects)
    if not sections:
        lines.append("_No notable changes._")
        return "\n".join(lines).rstrip() + "\n"

    for name in SECTION_ORDER:
        items = sections.get(name)
        if not items:
            continue
        lines.append("### {0}".format(name))
        for item in items:
            lines.append("- {0}".format(item))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
