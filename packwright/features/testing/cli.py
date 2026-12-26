"""Command line for a pack's isolated test instances (test/server, test/client). Run from the pack folder.

  python -m packwright.features.testing.cli guard client|server        exit 1 (and name the pid) if that instance is running
  python -m packwright.features.testing.cli sync-server                locked server mods + own jars -> test/server/mods, then overrides
  python -m packwright.features.testing.cli sync-overrides             pack/overrides -> test/server (fast; used by the EMC loop)
  python -m packwright.features.testing.cli sync-client                mods + overrides -> test/client/mc (refuses while the client runs)
  python -m packwright.features.testing.cli run-server LOG CMDFILE     run the server with scripted console commands, log to test/server/LOG.log
Never launches or closes the client: that is always the user's call.
"""

import sys
from pathlib import Path

from packwright.core.errors import AmbiguousJarError, InstanceRunningError, MissingJarError
from packwright.features.testing.instance import GameInstance, InstanceLayout, ServerRunner, parse_commands
from packwright.shared.pack_config import PackConfig


def pack_layout(root: str | Path = '.') -> InstanceLayout:
    """Works out where a pack's test server, client and jars are, from its packwright.json."""
    base = Path(root).resolve()
    config = PackConfig.load(base)
    return InstanceLayout(
        root=base,
        lock_file=base / config.lock_file,
        jar_cache=base / config.cache / 'jars',
        overrides=base / config.overrides,
        server_dir=base / 'test' / 'server',
        client_dir=base / 'test' / 'client',
        client_game_dir=base / 'test' / 'client' / 'mc',
        own_jar_patterns=tuple(config.own_mods),
        loader_version=config.loader_version,
    )


def main(argv: list[str]) -> int:
    """Run the tool; the module doc string says what it does."""
    if not argv:
        print(__doc__)
        return 2
    layout = pack_layout()
    server = GameInstance(layout, layout.server_dir, 'server')
    client = GameInstance(layout, layout.client_dir, 'client')
    command, args = argv[0], argv[1:]
    try:
        if command == 'guard' and args and args[0] in ('client', 'server'):
            (client if args[0] == 'client' else server).ensure_stopped()
            print(args[0], 'is not running')
        elif command == 'sync-server':
            print('server mods', server.install_mods())
            server.install_overrides()
        elif command == 'sync-overrides':
            server.install_overrides()
        elif command == 'sync-client':
            print('client mods', client.install_mods())
            client.install_overrides()
        elif command == 'run-server' and len(args) == 2:
            commands = parse_commands(Path(args[1]).read_text(encoding='utf-8'))
            return ServerRunner.for_neoforge(server, layout.loader_version).run(
                commands, layout.server_dir / (args[0] + '.log')
            )
        else:
            print(__doc__)
            return 2
    except (InstanceRunningError, MissingJarError, AmbiguousJarError, ValueError) as error:
        print('refused:', error)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
