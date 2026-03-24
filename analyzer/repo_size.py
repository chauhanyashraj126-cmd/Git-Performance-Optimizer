import re
from typing import Dict, List

from utils.git_runner import GitRunner


SIZE_LINE_PATTERN = re.compile(r"^(?P<key>[\w-]+):\s+(?P<value>.+)$")


def analyze_repo_size(git: GitRunner, top_n: int = 20) -> Dict[str, object]:
    count_objects_raw = git.run("count-objects", "-vH")
    summary = parse_count_objects(count_objects_raw)
    largest_objects = get_largest_objects(git, top_n=top_n)

    return {
        "count_objects": summary,
        "largest_objects": largest_objects,
    }


def parse_count_objects(raw_output: str) -> Dict[str, str]:
    summary: Dict[str, str] = {}
    for line in raw_output.splitlines():
        match = SIZE_LINE_PATTERN.match(line.strip())
        if match:
            summary[match.group("key")] = match.group("value")
    return summary


def get_largest_objects(git: GitRunner, top_n: int = 20) -> List[Dict[str, object]]:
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

    blobs = []
    for line in cat_file.splitlines():
        parts = line.strip().split()
        if len(parts) != 3:
            continue
        object_id, object_type, object_size = parts
        if object_type != "blob":
            continue
        blobs.append(
            {
                "object_id": object_id,
                "size_bytes": int(object_size),
                "path": object_map.get(object_id, "(unknown)"),
            }
        )

    blobs.sort(key=lambda item: item["size_bytes"], reverse=True)
    return blobs[:top_n]
