import urllib.parse
import urllib.request

from packwright.core.constants.curseforge import USER_AGENT


def read_url(url: str, timeout: int) -> bytes:
    """Downloads a page or file and returns its bytes, sending Packwright's name.

    Raises OSError if the site fails or takes longer than `timeout` seconds.
    """
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()
