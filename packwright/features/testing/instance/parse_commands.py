def parse_commands(text: str) -> list:
    """Command file: one `<seconds to wait> <console command>` per line; blank lines and `#` comments are ignored."""
    commands = []
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        delay, _, command = line.partition(' ')
        try:
            commands.append((float(delay), command.strip()))
        except ValueError:
            raise ValueError('command file line %d: expected "<seconds> <command>", got %r' % (number, line)) from None
        if not command.strip():
            raise ValueError('command file line %d has no command' % number)
    return commands
