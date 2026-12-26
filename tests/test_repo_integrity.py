"""Repository integrity and documentation regression tests for Hydro-Glance.

These tests verify real invariants of the concept-stage repository using only
the Python standard library:
- Required governance and documentation files exist and are non-empty.
- Every relative Markdown link resolves to an existing file inside the repo.
- FILE_INDEX.md stays synchronized with git-tracked files and count.
- ACTIVITY_LOG.md contains no unreplaced template placeholders or stale claims.
- Safety and data-integrity guardrails remain intact across governance docs.
- Tracked text files are valid UTF-8 with no unresolved merge-conflict markers.
"""

from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = (
    ".github/workflows/ci.yml",
    ".gitignore",
    "ACTIVITY_LOG.md",
    "AGENTS.md",
    "COMPANY_FIT.md",
    "CONTRIBUTING.md",
    "FEATURE_UPGRADE_PLAN.md",
    "FILE_INDEX.md",
    "LICENSE",
    "MODEL_AUDIT_ROUTER.md",
    "README.md",
    "README_ADDENDUM_DRAFT.md",
    "README_QUALITY_CHECKLIST.md",
    "SKILLS.md",
)

MARKDOWN_TOKEN_RE = re.compile(
    r"```.*?```"
    r"|(?<!!)\[(?:`[^`\n]+`|[^\]\n]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)"
    r"|`[^`\n]+`",
    re.DOTALL,
)
TRACKED_COUNT_RE = re.compile(r"^\*\*Tracked files:\*\*\s+(\d+)\s*$", re.MULTILINE)
FILE_INDEX_ITEM_RE = re.compile(r"^- \[`([^`]+)`\]\(\./([^)]+)\)\s*$", re.MULTILINE)
CONFLICT_MARKER_RE = re.compile(r"^(<{7} |={7}$|>{7} )", re.MULTILINE)


def get_tracked_files() -> list[str]:
    """Return all git-tracked paths relative to REPO_ROOT with POSIX separators."""
    result = subprocess.run(
        ["git", "ls-files"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def sort_key(path: str) -> tuple[str, str]:
    """Deterministic locale-independent alphabetical sort key."""
    return (path.casefold(), path)


class TestRepositoryIntegrity(unittest.TestCase):
    """Focused regression checks for Hydro-Glance docs, links, and governance."""

    def test_required_governance_and_doc_files_exist_and_non_empty(self) -> None:
        for rel_path in REQUIRED_FILES:
            full_path = REPO_ROOT / rel_path
            with self.subTest(path=rel_path):
                self.assertTrue(
                    full_path.is_file(), f"Missing required file: {rel_path}"
                )
                self.assertGreater(
                    full_path.stat().st_size,
                    0,
                    f"Required file is empty: {rel_path}",
                )

    def test_all_relative_markdown_links_resolve(self) -> None:
        markdown_files = sorted(
            (REPO_ROOT / p for p in get_tracked_files() if p.endswith(".md")),
            key=lambda p: p.as_posix(),
        )
        self.assertGreater(len(markdown_files), 0, "Expected tracked Markdown files.")

        checked_links = 0
        broken_links: list[str] = []
        for md_file in markdown_files:
            raw_text = md_file.read_text(encoding="utf-8")
            for match in MARKDOWN_TOKEN_RE.finditer(raw_text):
                target = match.group(1)
                if target is None:
                    continue
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                rel_target = target.split("#", 1)[0].split("?", 1)[0]
                if not rel_target:
                    continue
                checked_links += 1
                resolved = (md_file.parent / rel_target).resolve()
                try:
                    resolved.relative_to(REPO_ROOT.resolve())
                except ValueError:
                    broken_links.append(
                        f"{md_file.relative_to(REPO_ROOT)}: escapes repo root -> {target}"
                    )
                    continue
                if not resolved.exists():
                    broken_links.append(
                        f"{md_file.relative_to(REPO_ROOT)}: missing target -> {target}"
                    )

        self.assertGreaterEqual(
            checked_links,
            20,
            f"Expected to validate >= 20 relative Markdown links, only found {checked_links}.",
        )
        self.assertEqual(
            broken_links,
            [],
            "Broken relative Markdown links detected:\n" + "\n".join(broken_links),
        )

    def test_file_index_matches_tracked_files(self) -> None:
        index_text = (REPO_ROOT / "FILE_INDEX.md").read_text(encoding="utf-8")

        count_match = TRACKED_COUNT_RE.search(index_text)
        self.assertIsNotNone(
            count_match,
            "FILE_INDEX.md must declare '**Tracked files:** <count>'.",
        )
        assert count_match is not None
        declared_count = int(count_match.group(1))

        listed_entries: list[str] = []
        for match in FILE_INDEX_ITEM_RE.finditer(index_text):
            label, link_path = match.group(1), match.group(2)
            self.assertEqual(
                label,
                link_path,
                f"Mismatched FILE_INDEX.md label/link: {label!r} vs {link_path!r}",
            )
            listed_entries.append(label)

        self.assertEqual(
            declared_count,
            len(listed_entries),
            f"FILE_INDEX.md declares {declared_count} tracked files, "
            f"but lists {len(listed_entries)}.",
        )
        self.assertEqual(
            listed_entries,
            sorted(set(listed_entries), key=sort_key),
            "FILE_INDEX.md entries must be unique and deterministically sorted.",
        )

        tracked = sorted(get_tracked_files(), key=sort_key)
        missing = sorted(set(tracked) - set(listed_entries), key=sort_key)
        extra = sorted(set(listed_entries) - set(tracked), key=sort_key)
        self.assertEqual(
            (missing, extra),
            ([], []),
            f"FILE_INDEX.md is out of sync with `git ls-files` "
            f"(missing={missing}, extra={extra}). Update FILE_INDEX.md.",
        )

    def test_activity_log_has_no_placeholders_or_stale_claims(self) -> None:
        activity_log = (REPO_ROOT / "ACTIVITY_LOG.md").read_text(encoding="utf-8")
        self.assertNotIn(
            "| YYYY-MM-DD |",
            activity_log,
            "ACTIVITY_LOG.md should not leave an unreplaced template placeholder row.",
        )
        self.assertNotIn(
            "contains README.md, LICENSE and .gitignore only",
            activity_log,
            "ACTIVITY_LOG.md contains a stale 3-file repository tree claim.",
        )
        self.assertNotIn(
            "Status: draft PR, not merged.",
            activity_log,
            "ACTIVITY_LOG.md contains stale merge status for PR #1 (merged in b0a1e46).",
        )

    def test_readme_and_safety_guardrails_preserved(self) -> None:
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        agents = (REPO_ROOT / "AGENTS.md").read_text(encoding="utf-8")
        audit_router = (REPO_ROOT / "MODEL_AUDIT_ROUTER.md").read_text(encoding="utf-8")

        self.assertTrue(
            readme.startswith("# Hydro-Glance\n"),
            "README.md must preserve the original maintainer title.",
        )
        self.assertIn(
            "Do not claim real-time monitoring",
            agents,
            "AGENTS.md must retain the honesty guardrail against unverified claims.",
        )
        self.assertIn(
            "Do not issue emergency/public-safety advice",
            agents,
            "AGENTS.md must retain the public-safety guardrail.",
        )
        self.assertIn(
            "Never replace real or maintainer-provided data",
            audit_router,
            "MODEL_AUDIT_ROUTER.md must retain data-integrity guardrails.",
        )

    def test_tracked_text_files_are_valid_utf8_without_conflict_markers(self) -> None:
        for rel_path in get_tracked_files():
            full_path = REPO_ROOT / rel_path
            with self.subTest(path=rel_path):
                content = full_path.read_text(encoding="utf-8")
                self.assertIsNone(
                    CONFLICT_MARKER_RE.search(content),
                    f"Unresolved git merge-conflict marker found in {rel_path}.",
                )


if __name__ == "__main__":
    unittest.main()
