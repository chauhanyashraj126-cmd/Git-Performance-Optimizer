import argparse
import logging
from typing import Dict, List

from analyzer.branch_analysis import analyze_branches
from analyzer.commit_analysis import analyze_commits
from analyzer.large_files import detect_large_files
from analyzer.repo_size import analyze_repo_size
from optimizer.gc_optimizer import run_gc
from optimizer.prune_optimizer import run_prune
from utils.formatter import bytes_to_human_readable, print_bullets, print_section
from utils.git_runner import GitCommandError, GitRunner


logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("gitopt")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="gitopt", description="Git Performance Optimizer")
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze_parser = subparsers.add_parser("analyze", help="Analyze repository health")
    analyze_parser.add_argument("repo_path", help="Path to local git repository")
    analyze_parser.add_argument("--large-file-threshold-mb", type=int, default=10)

    report_parser = subparsers.add_parser("report", help="Generate detailed repository report")
    report_parser.add_argument("repo_path", help="Path to local git repository")
    report_parser.add_argument("--large-file-threshold-mb", type=int, default=10)

    optimize_parser = subparsers.add_parser("optimize", help="Run safe git optimization operations")
    optimize_parser.add_argument("repo_path", help="Path to local git repository")
    optimize_parser.add_argument("--yes", action="store_true", help="Skip confirmation prompt")

    return parser


def compute_health_score(
    large_file_count: int,
    stale_branch_count: int,
    loose_size_human: str,
    total_commits: int,
) -> int:
    score = 100

    score -= min(30, large_file_count)
    score -= min(20, stale_branch_count // 2)
    if any(unit in loose_size_human for unit in ["GB", "TB"]):
        score -= 20

    if total_commits > 5000:
        score -= 10

    return max(0, score)


def run_analysis(repo_path: str, threshold_mb: int) -> Dict[str, object]:
    git = GitRunner(repo_path)
    threshold_bytes = threshold_mb * 1024 * 1024

    size_info = analyze_repo_size(git)
    large_files = detect_large_files(git, threshold_bytes=threshold_bytes, top_n=20)
    commit_info = analyze_commits(git)
    branch_info = analyze_branches(git)

    count_objects = size_info.get("count_objects", {})
    loose_size_human = count_objects.get("size", "0")

    health_score = compute_health_score(
        large_file_count=len(large_files),
        stale_branch_count=len(branch_info.get("stale_branches", [])),
        loose_size_human=loose_size_human,
        total_commits=int(commit_info.get("total_commits", 0)),
    )

    return {
        "health_score": health_score,
        "size_info": size_info,
        "large_files": large_files,
        "commit_info": commit_info,
        "branch_info": branch_info,
    }


def print_analysis_output(data: Dict[str, object], threshold_mb: int) -> None:
    health_score = data["health_score"]
    size_info = data["size_info"]
    large_files = data["large_files"]
    commit_info = data["commit_info"]
    branch_info = data["branch_info"]

    print(f"Repository Health Score: {health_score}/100")

    print_section("Issues Found")
    issues = [
        f"{len(large_files)} large files detected (>{threshold_mb}MB)",
        f"{len(branch_info.get('stale_branches', []))} stale branches detected",
        f"repository contains {size_info.get('count_objects', {}).get('size', 'unknown')} of loose objects",
    ]
    print_bullets(issues)

    print_section("Repository Size Summary")
    for key, value in size_info.get("count_objects", {}).items():
        print(f"{key}: {value}")

    print_section("Top Largest Objects")
    for obj in size_info.get("largest_objects", []):
        print(f"{bytes_to_human_readable(obj['size_bytes'])} | {obj['path']} | {obj['object_id']}")

    print_section("Top Large Files in History")
    for item in large_files:
        print(
            f"{bytes_to_human_readable(item['size_bytes'])} | {item['path']} | "
            f"commit: {item['example_commit']}"
        )

    print_section("Commit Overview")
    print(f"total commits: {commit_info.get('total_commits', 0)}")
    contributors = commit_info.get("contributors", {})
    for name, count in sorted(contributors.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"{count:>6} {name}")

    print_section("Branch Overview")
    print(f"default branch: {branch_info.get('default_branch')}")
    print(f"total branches: {branch_info.get('total_branches')}")
    print(f"not merged into default: {len(branch_info.get('not_merged_into_default', []))}")

    print_section("Recommended Fixes")
    recs = [
        "Run: git gc",
        "Run: git prune",
        "Run: git repack -a -d",
    ]
    print_bullets(recs)


def run_optimize(repo_path: str, assume_yes: bool) -> None:
    git = GitRunner(repo_path)

    warning = (
        "WARNING: This will run 'git gc' and 'git prune'. "
        "These commands can remove unreachable objects and affect local recovery options."
    )
    print(warning)

    if not assume_yes:
        answer = input("Proceed? [y/N]: ").strip().lower()
        if answer not in {"y", "yes"}:
            print("Optimization cancelled.")
            return

    print("Running git gc...")
    run_gc(git)
    print("Running git prune...")
    run_prune(git)
    print("Optimization completed successfully.")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command in {"analyze", "report"}:
            data = run_analysis(args.repo_path, args.large_file_threshold_mb)
            print_analysis_output(data, args.large_file_threshold_mb)
        elif args.command == "optimize":
            run_optimize(args.repo_path, args.yes)
    except (GitCommandError, FileNotFoundError, NotADirectoryError, ValueError) as exc:
        logger.error(str(exc))
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
