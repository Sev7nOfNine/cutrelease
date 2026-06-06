"""Command-line interface for cutrelease."""

from __future__ import annotations

import argparse
import os
import sys
from typing import List, Optional

from . import __version__, git
from .github import GitHubError, create_release
from .notes import render_notes
from .release import (
    compute_next,
    detect_version_file,
    read_version_file,
    write_version_file,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cutrelease",
        description="Cut a release: bump the version, generate notes, tag, release.",
    )
    parser.add_argument(
        "target",
        nargs="?",
        metavar="VERSION",
        help="explicit version to release (e.g. 1.4.0). Omit when using --bump.",
    )
    parser.add_argument(
        "--bump",
        choices=["major", "minor", "patch"],
        help="bump part of the current version instead of giving an explicit one.",
    )
    parser.add_argument(
        "--version-file",
        metavar="PATH",
        help="version file to read/update (default: autodetect pyproject/package.json).",
    )
    parser.add_argument(
        "--tag-prefix", default="v", metavar="P", help="tag prefix (default: 'v')."
    )
    parser.add_argument(
        "--no-commit", action="store_true", help="do not commit the version bump."
    )
    parser.add_argument("--push", action="store_true", help="push the commit and tag.")
    parser.add_argument(
        "--github-release",
        action="store_true",
        help="create a GitHub release (needs --repo and $GITHUB_TOKEN).",
    )
    parser.add_argument("--repo", metavar="OWNER/NAME", help="repo for --github-release.")
    parser.add_argument(
        "--github-token", default=os.environ.get("GITHUB_TOKEN"), metavar="TOKEN"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="print the plan and make no changes."
    )
    parser.add_argument(
        "--version", action="version", version="%(prog)s {0}".format(__version__)
    )
    return parser


def _resolve_current(args: argparse.Namespace, version_file: Optional[str]) -> str:
    if version_file:
        return read_version_file(version_file)
    tag = git.latest_tag()
    if tag:
        return tag.lstrip(args.tag_prefix)
    return "0.0.0"


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.target and not args.bump:
        parser.exit(2, "cutrelease: give a VERSION or use --bump\n")
    if args.github_release and not (args.repo and args.github_token):
        parser.exit(2, "cutrelease: --github-release needs --repo and $GITHUB_TOKEN\n")

    version_file = args.version_file or detect_version_file()

    try:
        current = _resolve_current(args, version_file)
        next_version = compute_next(current, bump_part=args.bump, explicit=args.target)
    except (ValueError, git.GitError) as exc:
        parser.exit(1, "cutrelease: {0}\n".format(exc))

    tag = args.tag_prefix + next_version

    try:
        last = git.latest_tag()
        rev_range = "{0}..HEAD".format(last) if last else "HEAD"
        subjects = git.commit_subjects(rev_range)
    except git.GitError:
        subjects = []
    notes = render_notes(subjects, title=tag)

    if args.dry_run:
        sys.stdout.write(
            "Plan:\n"
            "  version file : {0}\n"
            "  version      : {1} -> {2}\n"
            "  tag          : {3}\n"
            "  commit       : {4}\n"
            "  push         : {5}\n"
            "  github release: {6}\n\n"
            "Release notes:\n\n{7}".format(
                version_file or "(none, using tags)",
                current,
                next_version,
                tag,
                not args.no_commit,
                args.push,
                args.github_release,
                notes,
            )
        )
        return 0

    try:
        if version_file:
            write_version_file(version_file, next_version)
            if not args.no_commit:
                git.add([version_file])
                git.commit("chore(release): {0}".format(tag))
        git.create_tag(tag, "Release {0}".format(tag))
        if args.push:
            if not args.no_commit and version_file:
                git.push()
            git.push_tag(tag)
    except git.GitError as exc:
        parser.exit(1, "cutrelease: {0}\n".format(exc))

    sys.stderr.write("cutrelease: tagged {0}\n".format(tag))

    if args.github_release:
        try:
            url = create_release(
                args.repo, tag, notes, token=args.github_token, name=tag
            )
            sys.stderr.write("cutrelease: created release -> {0}\n".format(url))
        except GitHubError as exc:
            parser.exit(1, "cutrelease: {0}\n".format(exc))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
