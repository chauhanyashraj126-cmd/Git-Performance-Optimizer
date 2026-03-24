from utils.git_runner import GitRunner


def run_gc(git: GitRunner) -> str:
    return git.run("gc")
