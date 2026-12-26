from typing import Protocol


class RemoteRepository(Protocol):
    """Anything that can say which commit a branch is at."""

    def head(self, url: str, branch: str) -> str:
        """The full id of the newest commit of `branch`."""

    def contains(self, url: str, commit: str, earlier: str) -> bool:
        """Whether the history of `commit` includes `earlier`."""
