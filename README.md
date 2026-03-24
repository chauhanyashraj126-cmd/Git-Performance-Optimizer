# Git Performance Optimizer

Git Performance Optimizer is a Python CLI tool that analyzes local Git repositories for common performance and maintainability issues, then recommends safe optimization steps.

## What It Does

- Analyzes repository storage details via `git count-objects -vH`
- Detects the largest blob objects in repository history
- Finds files larger than a configurable threshold (default: 10MB)
- Reviews commit and contributor distribution
- Detects stale branches and branches not merged into `main`/`master`
- Offers optional safe optimization mode (`git gc` + `git prune`) with confirmation

## Project Structure

```text
git-performance-optimizer/
├── main.py
├── analyzer/
│   ├── repo_size.py
│   ├── large_files.py
│   ├── commit_analysis.py
│   ├── branch_analysis.py
├── optimizer/
│   ├── gc_optimizer.py
│   ├── prune_optimizer.py
│   ├── pack_optimizer.py
├── utils/
│   ├── git_runner.py
│   ├── formatter.py
├── requirements.txt
└── README.md
```

## Installation

```bash
cd git-performance-optimizer
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## CLI Usage

```bash
./gitopt analyze /path/to/repo
./gitopt report /path/to/repo
./gitopt optimize /path/to/repo
```

### Optional Flags

- `--large-file-threshold-mb 25` for `analyze` and `report`
- `--yes` for `optimize` (skip confirmation prompt)

Examples:

```bash
./gitopt analyze /Users/me/projects/monorepo --large-file-threshold-mb 20
./gitopt optimize /Users/me/projects/monorepo
```

## Sample Output

```text
Repository Health Score: 72/100

Issues Found
-----------
- 18 large files detected (>10MB)
- 42 stale branches detected
- repository contains 1.3 GiB of loose objects

Recommended Fixes
-----------------
- Run: git gc
- Run: git prune
- Run: git repack -a -d
```

## Safety Model

- The tool never rewrites history.
- Optimization commands run **only** through explicit `optimize` command.
- `optimize` prints a warning and asks for confirmation unless `--yes` is passed.

## Why This Helps DevOps Teams

- Keeps repository storage growth visible and measurable.
- Highlights risky patterns (oversized blobs, stale branches, skewed commit activity).
- Reduces clone/fetch overhead by encouraging routine maintenance.
- Creates a repeatable repository health workflow for large teams.
