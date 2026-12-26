import urllib.parse
import urllib.request

from packwright.core.constants.curseforge import FILE_HOST
from packwright.integrations.curseforge.web import read_url


class CurseForgeDownloads:
    """Downloads from CurseForge's file host."""

    def download(self, file_id: int, name: str) -> bytes:
        """The content of one file."""
        return read_url(f'{FILE_HOST}/{file_id // 1000}/{file_id % 1000}/{urllib.parse.quote(name)}', 120)
