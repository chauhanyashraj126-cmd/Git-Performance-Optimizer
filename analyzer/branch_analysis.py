from datetime import datetime, timezone
from typing import Dict, List

from utils.git_runner import GitRunner


def analyze_branches(git: GitRunner, stale_days: int = 90) -> Dict[str, object]:
    all_branches = [b.strip().lstrip("*").strip() for b in git.run("branch").splitlines() if b.strip()]

    default_branch = detect_default_branch(git)
    merged = set(
        b.strip().lstrip("*").strip()
        for b in git.run("branch", "--merged", default_branch, check=False).splitlines()
        if b.strip()
    )
    not_merged = [
        b.strip().lstrip("*").strip()
        for b in git.run("branch", "--no-merged", default_branch, check=False).splitlines()
        if b.strip()
    ]

    stale = find_stale_branches(git, all_branches, stale_days=stale_days)

    return {
        "default_branch": default_branch,
        "total_branches": len(all_branches),
        "merged_into_default": sorted(merged),
        "not_merged_into_default": sorted(not_merged),
        "stale_branches": stale,
    }


def detect_default_branch(git: GitRunner) -> str:
    for candidate in ("main", "master"):
        exists = git.run("show-ref", "--verify", f"refs/heads/{candidate}", check=False)
        if exists:
            return candidate

    current = git.run("rev-parse", "--abbrev-ref", "HEAD", check=False)
    return current or "main"


def find_stale_branches(git: GitRunner, branches: List[str], stale_days: int) -> List[Dict[str, str]]:
    now = datetime.now(timezone.utc)
    stale = []

    for branch in branches:
        commit_date = git.run("log", "-1", "--format=%cI", branch, check=False)
        if not commit_date:
            continue

        try:
            dt = datetime.fromisoformat(commit_date.replace("Z", "+00:00"))
        except ValueError:
            continue

        age_days = (now - dt).days
        if age_days >= stale_days:
            stale.append({"branch": branch, "last_commit": commit_date, "age_days": age_days})

    stale.sort(key=lambda item: item["age_days"], reverse=True)
    return stale
