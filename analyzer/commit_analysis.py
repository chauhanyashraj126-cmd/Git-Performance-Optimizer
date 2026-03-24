from typing import Dict

from utils.git_runner import GitRunner


def analyze_commits(git: GitRunner) -> Dict[str, object]:
    total_commits = int(git.run("rev-list", "--count", "--all") or 0)

    shortlog_output = git.run("shortlog", "-sne", "--all", check=False)
    contributor_counts = parse_shortlog(shortlog_output)

    return {
        "total_commits": total_commits,
        "contributors": contributor_counts,
    }


def parse_shortlog(shortlog_output: str) -> Dict[str, int]:
    counts = {}
    for line in shortlog_output.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split("	", maxsplit=1)
        if len(parts) == 2 and parts[0].strip().isdigit():
            counts[parts[1].strip()] = int(parts[0].strip())
            continue

        space_parts = line.split(maxsplit=1)
        if len(space_parts) == 2 and space_parts[0].isdigit():
            counts[space_parts[1].strip()] = int(space_parts[0])

    return counts
