"""Thin git wrappers for cutrelease."""

from __future__ import annotations

import subprocess
from typing import List, Optional, Sequence


class GitError(RuntimeError):
    """Raised when a git command fails."""


def run_git(args: Sequence[str], cwd: Optional[str] = None) -> str:
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    except FileNotFoundError as exc:
        raise GitError("git executable not found on PATH") from exc
    if result.returncode != 0:
        raise GitError(result.stderr.strip() or "git {0} failed".format(" ".join(args)))
    return result.stdout


def latest_tag(cwd: Optional[str] = None) -> Optional[str]:
    try:
        out = run_git(["describe", "--tags", "--abbrev=0"], cwd=cwd)
    except GitError:
        return None
    return out.strip() or None


def commit_subjects(rev_range: str, cwd: Optional[str] = None) -> List[str]:
    out = run_git(["log", "--no-merges", "--format=%s", rev_range], cwd=cwd)
    return [line for line in out.splitlines() if line.strip()]


def is_clean(cwd: Optional[str] = None) -> bool:
    return run_git(["status", "--porcelain"], cwd=cwd).strip() == ""


def add(paths: Sequence[str], cwd: Optional[str] = None) -> None:
    run_git(["add", *paths], cwd=cwd)


def commit(message: str, cwd: Optional[str] = None) -> None:
    run_git(["commit", "-m", message], cwd=cwd)


def create_tag(name: str, message: str, cwd: Optional[str] = None) -> None:
    run_git(["tag", "-a", name, "-m", message], cwd=cwd)


def push(remote: str = "origin", cwd: Optional[str] = None) -> None:
    run_git(["push", remote, "HEAD"], cwd=cwd)


def push_tag(name: str, remote: str = "origin", cwd: Optional[str] = None) -> None:
    run_git(["push", remote, name], cwd=cwd)
