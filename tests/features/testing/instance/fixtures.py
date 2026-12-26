import json
from pathlib import Path

from packwright.features.testing.instance import (
    InstanceLayout,
)


def make_layout(root: Path) -> object:
    """The folders of a test instance inside a temporary pack."""
    (root / 'cache' / 'jars').mkdir(parents=True)
    (root / 'overrides' / 'config').mkdir(parents=True)
    (root / 'overrides' / 'config' / 'a.toml').write_text('x')
    (root / 'own').mkdir()
    (root / 'own' / 'addon-1.0.jar').write_text('own')
    lock = [
        {'fileID': 1, 'file': 'both.jar', 'sides': ['Client', 'Server']},
        {'fileID': 2, 'file': 'ui.jar', 'sides': ['Client']},
        {'fileID': 3, 'file': 'srv.jar', 'sides': ['Server']},
    ]
    (root / 'lock.json').write_text(json.dumps(lock))
    for m in lock:
        (root / 'cache' / 'jars' / ('%d-%s' % (m['fileID'], m['file']))).write_text('jar')
    return InstanceLayout(
        root=root,
        lock_file=root / 'lock.json',
        jar_cache=root / 'cache' / 'jars',
        overrides=root / 'overrides',
        server_dir=root / 'server',
        client_dir=root / 'client',
        client_game_dir=root / 'client' / 'mc',
        own_jar_patterns=('own/addon-*.jar',),
        loader_version='1',
    )
