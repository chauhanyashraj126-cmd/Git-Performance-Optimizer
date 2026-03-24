from typing import Dict, List

from utils.git_runner import GitRunner


def detect_large_files(
    git: GitRunner,
    threshold_bytes: int = 10 * 1024 * 1024,
    top_n: int = 20,
) -> List[Dict[str, object]]:
    rev_list = git.run("rev-list", "--objects", "--all")
    object_map = {}
    for line in rev_list.splitlines():
        parts = line.split(maxsplit=1)
        if not parts:
            continue
        object_id = parts[0]
        path = parts[1] if len(parts) > 1 else "(unknown)"
        object_map[object_id] = path

    cat_file = git.run("cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)", input_data=rev_list)

    large_files: List[Dict[str, object]] = []
    for line in cat_file.splitlines():
        parts = line.strip().split()
        if len(parts) != 3:
            continue
        object_id, object_type, object_size = parts
        if object_type != "blob":
            continue

        size_bytes = int(object_size)
        if size_bytes < threshold_bytes:
            continue

        commits = git.run("log", "--all", "--pretty=format:%H", "--", object_map.get(object_id, ""), check=False)
        first_commit = commits.splitlines()[0] if commits else "unknown"

        large_files.append(
            {
                "path": object_map.get(object_id, "(unknown)"),
                "size_bytes": size_bytes,
                "object_id": object_id,
                "example_commit": first_commit,
            }
        )

    large_files.sort(key=lambda item: item["size_bytes"], reverse=True)
    return large_files[:top_n]
