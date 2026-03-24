from utils.git_runner import GitRunner


def run_repack(git: GitRunner) -> str:
    return git.run("repack", "-a", "-d")
