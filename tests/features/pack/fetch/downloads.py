class Downloads:
    def __init__(self, content: bytes = b'x' * 123, error: Exception | None = None) -> None:
        self.content, self.error, self.asked = content, error, []

    def download(self, file_id: int, name: str) -> object:
        self.asked.append((file_id, name))
        if self.error:
            raise self.error
        return self.content
