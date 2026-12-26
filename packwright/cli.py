import argparse
import json
import os
from pathlib import Path

from . import __version__
from .check import run_checks
from .config import PackConfig
from .curseforge import CurseForge
from .fetch import fetch_all
from .inventory import write_inventory
from .lock import LockBuilder
from .package import Packager

SAMPLE_CONFIG = {
    'name': 'My Pack',
    'slug': 'My-Pack',
    'version': '0.1.0',
    'author': 'You',
    'minecraft': '1.21.1',
    'loader': 'neoforge',
    'loaderVersion': '21.1.0',
    'modList': 'pack/mods.txt',
    'lockFile': 'pack/mods.lock.json',
    'overrides': 'pack/overrides',
    'ownMods': [],
    'categories': {'core': 'The mods the pack is about', 'qol': 'Quality of life'},
}
SAMPLE_MODS = '# slug-or-projectId  category  [pinnedFileId]\njei qol\n'


def _client(config: PackConfig) -> CurseForge:
    return CurseForge(config.path(config.cache), config.minecraft, config.loader_label)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog='packwright', description='Build CurseForge modpacks from a plain mod list.')
    parser.add_argument('--version', action='version', version=__version__)
    parser.add_argument('-C', '--root', default='.', help='pack folder (contains packwright.json)')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('init', help='write a sample packwright.json and mod list')
    resolve = sub.add_parser('resolve', help='look mods up on CurseForge and print the file that would be locked')
    resolve.add_argument('mods', nargs='+')
    sub.add_parser('lock', help='resolve the mod list into the pinned lock file')
    sub.add_parser('fetch', help='download locked jars into cache/jars (local testing only)')
    package = sub.add_parser('package', help='build the CurseForge ZIP')
    package.add_argument('--allow-missing-own-mods', action='store_true')
    sub.add_parser('inventory', help='write the Markdown mod inventory')
    sub.add_parser('check', help='verify the mod list, lock file and overrides agree')
    args = parser.parse_args(argv)

    if args.command == 'init':
        os.makedirs(os.path.join(args.root, 'pack/overrides'), exist_ok=True)
        for rel, content in (('packwright.json', json.dumps(SAMPLE_CONFIG, indent=2)), ('pack/mods.txt', SAMPLE_MODS)):
            path = os.path.join(args.root, rel)
            if os.path.exists(path):
                print('exists, left alone:', rel)
            else:
                Path(path).write_text(content + ('\n' if not content.endswith('\n') else ''), encoding='utf-8')
                print('wrote', rel)
        return 0

    config = PackConfig.load(args.root)
    if args.command == 'resolve':
        cf = _client(config)
        for slug in args.mods:
            try:
                info = cf.info(slug)
                f = cf.pick(info)
                print(f'{slug:34} pid={info["id"]:<8} fid={f["id"]:<9} {f["type"]:7} {f["name"]}')
            except Exception as exc:
                print(f'{slug:34} ERROR {exc}')
        return 0
    if args.command == 'lock':
        rows = LockBuilder(config, _client(config)).write()
        print(f'locked {len(rows)} mods -> {config.lock_file}')
        return 0
    if args.command == 'fetch':
        return 1 if fetch_all(config) else 0
    if args.command == 'package':
        Packager(config).build(args.allow_missing_own_mods)
        return 0
    if args.command == 'inventory':
        print('wrote', write_inventory(config))
        return 0
    if args.command == 'check':
        problems = run_checks(config)
        for p in problems:
            print('PROBLEM:', p)
        print('check:', 'OK' if not problems else f'{len(problems)} problem(s)')
        return 1 if problems else 0
    return 2
