import argparse
import json
import os
import shlex
import sys
from pathlib import Path

from packwright import __version__
from packwright.core.constants.curseforge import SAMPLE_MODS
from packwright.core.errors import ConfigError, PackwrightError
from packwright.features.devpack.devpack import Devpack
from packwright.features.pack.check import run_checks
from packwright.features.pack.fetch import fetch_all
from packwright.features.pack.inventory import write_inventory
from packwright.features.pack.lock_builder import LockBuilder
from packwright.features.pack.packager import Packager
from packwright.features.pack.pin_updater import PinUpdater
from packwright.flavour_run import build_devpack, run_devpack
from packwright.integrations.curseforge import CurseForgeDownloads, CurseForgeProjects
from packwright.integrations.git import GitRemote
from packwright.landmarks_cli import add_parser as add_landmarks_parser
from packwright.landmarks_cli import run_landmarks
from packwright.pack_build import run_build
from packwright.play import run_play
from packwright.shared.pack_config import PackConfig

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


def _client(config: PackConfig, refresh: bool) -> CurseForgeProjects:
    """A CurseForge lookup set up for this pack's Minecraft version and loader."""
    return CurseForgeProjects(config.path(config.cache), config.minecraft, config.loader_label, refresh=refresh)


def main(argv: list[str] | None = None) -> int:
    """Run one command; an expected failure prints its reason and returns 1."""
    try:
        return run(argv)
    except PackwrightError as error:
        print(error, file=sys.stderr)
        return 1


def run(argv: list[str] | None = None) -> int:
    """Reads the command line and runs one command, returning the exit code.

    Lets expected errors through; `main` prints them.
    """
    parser = argparse.ArgumentParser(
        prog='packwright', description='Build CurseForgeProjects modpacks from a plain mod list.'
    )
    parser.add_argument('--version', action='version', version=__version__)
    parser.add_argument('-C', '--root', default='.', help='pack folder (contains packwright.json)')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('init', help='write a sample packwright.json and mod list')
    resolve = sub.add_parser(
        'resolve', help='look mods up on CurseForgeProjects and print the file that would be locked'
    )
    resolve.add_argument('mods', nargs='+')
    lock = sub.add_parser('lock', help='resolve the mod list into the pinned lock file')
    for command in (resolve, lock):
        command.add_argument(
            '--refresh', action='store_true', help='ask CurseForge again instead of using saved answers'
        )
    sub.add_parser('fetch', help='download locked jars into cache/jars (local testing only)')
    package = sub.add_parser('package', help='build the CurseForgeProjects ZIP')
    package.add_argument('--allow-missing-own-mods', action='store_true')
    sub.add_parser('inventory', help='write the Markdown mod inventory')
    sub.add_parser('check', help='verify the mod list, lock file and overrides agree')
    update = sub.add_parser(
        'update', help='move the recorded Packwright commit to the head of the branch the pack follows'
    )
    update.add_argument(
        '--force', action='store_true', help='move even if the branch does not contain the recorded commit'
    )
    sub.add_parser('build', help='write the generated files of the pack from its content/ folder')
    play = sub.add_parser('play', help='build, copy into the test client and open the game')
    play.add_argument('flavour', nargs='?', help='a flavour of a devpack, instead of the pack itself')
    play.add_argument('--with', dest='projects', nargs='+', default=[], help='more of your own mods to build and add')
    play.add_argument('--refresh', action='store_true', help='pick the newest versions of a flavour again')
    add_landmarks_parser(sub)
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

    if args.command == 'update':
        url, old, new = PinUpdater(GitRemote()).update(Path(args.root), args.force)
        if old == new:
            print('already up to date')
            return 0
        print(f'packwright {old[:7]} -> {new[:7]}. pip keeps the old code unless you force it:')
        # The Python that is running, so the install lands in the same environment. `&` is for PowerShell.
        python = f'& "{sys.executable}"' if os.name == 'nt' else shlex.quote(sys.executable)
        print(f'  {python} -m pip install --force-reinstall --no-deps "packwright @ git+{url}@{new}"')
        return 0

    # A folder with a devpack and no packwright.json is a mod's repository: build and play mean its devpack.
    mod_repository = not (Path(args.root) / 'packwright.json').is_file() and Devpack.exists(args.root)
    if args.command == 'play' and (args.flavour or mod_repository):
        return run_devpack(args.root, args.flavour, args.projects, args.refresh)
    if args.command == 'build' and mod_repository:
        return build_devpack(args.root)
    if args.command == 'play' and (args.projects or args.refresh):
        raise ConfigError('name a flavour to use --with or --refresh')

    config = PackConfig.load(args.root)
    if args.command == 'build':
        return run_build(config)
    if args.command == 'play':
        return run_play(config)
    if args.command == 'landmarks':
        return run_landmarks(config, args)
    if args.command == 'resolve':
        cf = _client(config, args.refresh)
        failed = False
        for slug in args.mods:
            try:
                project = cf.info(slug)
                f = cf.pick(project)
                print(f'{slug:34} pid={project.id:<8} fid={f.id:<9} {f.type:7} {f.name}')
            except Exception as exc:
                failed = True
                print(f'{slug:34} ERROR {exc}', file=sys.stderr)
        return 1 if failed else 0
    if args.command == 'lock':
        rows = LockBuilder(config, _client(config, args.refresh)).write()
        print(f'locked {len(rows)} mods -> {config.lock_file}')
        return 0
    if args.command == 'fetch':
        return 1 if fetch_all(config, CurseForgeDownloads()) else 0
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
