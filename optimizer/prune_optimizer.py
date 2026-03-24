from utils.git_runner import GitRunner


def run_prune(git: GitRunner) -> str:
    return git.run("prune")
