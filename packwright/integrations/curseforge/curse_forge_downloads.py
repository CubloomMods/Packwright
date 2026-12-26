import urllib.parse
import urllib.request

from packwright.core.constants.curseforge import FILE_HOST
from packwright.integrations.curseforge.web import read_url


class CurseForgeDownloads:
    """Fetches mod jars from CurseForge's download server."""

    def download(self, file_id: int, name: str) -> bytes:
        """Returns the bytes of one mod file.

        Raises OSError if the server fails or takes over two minutes.
        """
        return read_url(f'{FILE_HOST}/{file_id // 1000}/{file_id % 1000}/{urllib.parse.quote(name)}', 120)
