from packwright.features.pack.fetch import fetch_all
from tests.features.pack.fixtures import PackFixture


class Downloads:
    def __init__(self, content: bytes = b'x' * 123, error: Exception | None = None) -> None:
        self.content, self.error, self.asked = content, error, []

    def download(self, file_id: int, name: str) -> object:
        self.asked.append((file_id, name))
        if self.error:
            raise self.error
        return self.content


class FetchTests(PackFixture):
    """Class Fetch behaves correctly"""

    def test_fetch_all_downloads_each_locked_file_once(self) -> None:
        self.lock('alpha core\n')
        downloads = Downloads()
        self.assertEqual(fetch_all(self.config, downloads), 0)
        self.assertEqual(fetch_all(self.config, downloads), 0)
        self.assertEqual(downloads.asked, [(2, 'alpha-new.jar')])

    def test_fetch_all_counts_a_failed_download(self) -> None:
        self.lock('alpha core\n')
        self.assertEqual(fetch_all(self.config, Downloads(error=OSError('offline'))), 1)
