"""Create a GitHub release (stdlib only)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any, Callable, Optional

API_ROOT = "https://api.github.com"
Opener = Callable[..., Any]


class GitHubError(RuntimeError):
    """Raised when the GitHub API request fails."""


def create_release(
    repo: str,
    tag: str,
    body: str,
    *,
    token: str,
    name: Optional[str] = None,
    draft: bool = False,
    opener: Optional[Opener] = None,
) -> str:
    """Create a release for ``tag`` and return its HTML URL."""
    payload = json.dumps(
        {
            "tag_name": tag,
            "name": name or tag,
            "body": body,
            "draft": draft,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        "{0}/repos/{1}/releases".format(API_ROOT, repo), data=payload, method="POST"
    )
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "cutrelease")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("Authorization", "Bearer " + token)
    req.add_header("Content-Type", "application/json")

    do_open = opener or urllib.request.urlopen
    try:
        with do_open(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body_text = exc.read().decode("utf-8", "replace")
        raise GitHubError(
            "GitHub API error (HTTP {0}): {1}".format(exc.code, body_text[:300])
        )
    except urllib.error.URLError as exc:
        raise GitHubError("GitHub request failed: {0}".format(exc.reason))

    return data.get("html_url", "")
