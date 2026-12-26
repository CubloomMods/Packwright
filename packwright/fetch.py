"""Downloads the locked jars into cache/jars for LOCAL TESTING only. They are never put into the published ZIP."""

import os
import urllib.parse
import urllib.request

from .config import PackConfig
from .curseforge import USER_AGENT
from .lock import read_lock


def fetch_all(config: PackConfig) -> int:
    folder = config.path(os.path.join(config.cache, 'jars'))
    os.makedirs(folder, exist_ok=True)
    failed = 0
    for r in read_lock(config):
        target = os.path.join(folder, f'{r["fileID"]}-{r["file"]}')
        if os.path.exists(target) and os.path.getsize(target) == r['size']:
            continue
        fid = r['fileID']
        url = f'https://edge.forgecdn.net/files/{fid // 1000}/{fid % 1000}/{urllib.parse.quote(r["file"])}'
        try:
            req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
            with urllib.request.urlopen(req, timeout=120) as resp, open(target, 'wb') as out:
                out.write(resp.read())
            print('ok  ', r['file'], os.path.getsize(target) == r['size'])
        except Exception as exc:  # network errors are reported, the run continues
            failed += 1
            print('FAIL', r['file'], exc)
    return failed
