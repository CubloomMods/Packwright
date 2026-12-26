"""Downloads the locked jars into cache/jars for LOCAL TESTING only. They are never put into the published ZIP."""

from packwright.features.pack.lock import read_lock
from packwright.features.pack.ports import JarDownloader
from packwright.shared.pack_config import PackConfig


def fetch_all(config: PackConfig, downloader: JarDownloader) -> int:
    """Download what is missing or has the wrong size. Returns how many failed."""
    folder = config.path(config.cache) / 'jars'
    folder.mkdir(parents=True, exist_ok=True)
    failed = 0
    for row in read_lock(config):
        target = folder / f'{row["fileID"]}-{row["file"]}'
        if target.exists() and target.stat().st_size == row['size']:
            continue
        try:
            target.write_bytes(downloader.download(row['fileID'], row['file']))
            print('ok  ', row['file'], target.stat().st_size == row['size'])
        except OSError as error:  # network errors are reported, the run continues
            failed += 1
            print('FAIL', row['file'], error)
    return failed
