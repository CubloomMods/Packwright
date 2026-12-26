class Downloads:
    """A fake downloader that remembers what it was asked for."""

    def __init__(self, content: bytes = b'x' * 123, error: Exception | None = None) -> None:
        """Returns `content`, or raises `error` when one is given."""
        self.content, self.error, self.asked = content, error, []

    def download(self, file_id: int, name: str) -> object:
        """Records the request and answers without any network."""
        self.asked.append((file_id, name))
        if self.error:
            raise self.error
        return self.content
