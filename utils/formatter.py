from typing import List


def bytes_to_human_readable(size_bytes: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    value = float(size_bytes)
    unit_idx = 0

    while value >= 1024 and unit_idx < len(units) - 1:
        value /= 1024
        unit_idx += 1

    return f"{value:.2f} {units[unit_idx]}"


def print_section(title: str) -> None:
    print(f"\n{title}")
    print("-" * len(title))


def print_bullets(items: List[str]) -> None:
    for item in items:
        print(f"- {item}")
