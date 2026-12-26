from packwright.features.pack.fetch import fetch_all
from tests.features.pack.fetch.downloads import Downloads
from tests.features.pack.test_pack_fixture import PackFixture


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
