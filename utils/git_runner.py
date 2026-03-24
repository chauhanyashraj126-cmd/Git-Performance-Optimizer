import logging
import subprocess
from pathlib import Path
from typing import Optional


logger = logging.getLogger(__name__)


class GitCommandError(RuntimeError):
    """Raised when a git command execution fails."""


class GitRunner:
    """Utility class to safely execute Git commands against a repository."""

    def __init__(self, repo_path: str, timeout_seconds: int = 120) -> None:
        self.repo_path = Path(repo_path).expanduser().resolve()
        self.timeout_seconds = timeout_seconds
        self._validate_repo()

    def _validate_repo(self) -> None:
        if not self.repo_path.exists():
            raise FileNotFoundError(f"Repository path does not exist: {self.repo_path}")
        if not self.repo_path.is_dir():
            raise NotADirectoryError(f"Repository path is not a directory: {self.repo_path}")

        result = subprocess.run(
            ["git", "-C", str(self.repo_path), "rev-parse", "--is-inside-work-tree"],
            capture_output=True,
            text=True,
            timeout=self.timeout_seconds,
        )
        if result.returncode != 0 or result.stdout.strip() != "true":
            raise ValueError(f"Not a valid Git work tree: {self.repo_path}")

    def run(self, *args: str, check: bool = True, input_data: Optional[str] = None) -> str:
        command = ["git", "-C", str(self.repo_path), *args]
        logger.debug("Running command: %s", " ".join(command))

        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds,
                input=input_data,
            )
        except subprocess.TimeoutExpired as exc:
            raise GitCommandError(f"Command timed out: {' '.join(command)}") from exc

        stdout = (result.stdout or "").strip()
        stderr = (result.stderr or "").strip()

        if check and result.returncode != 0:
            message = (
                f"Git command failed ({result.returncode}): {' '.join(command)}\n"
                f"stderr: {stderr or '(empty)'}"
            )
            raise GitCommandError(message)

        if stderr:
            logger.debug("Git stderr: %s", stderr)

        return stdout
