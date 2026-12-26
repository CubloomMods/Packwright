"""Prints the worst EMC exploits of a ProjectE server log.   python -m packwright.integrations.projecte.report test/server/<log> [how many]"""

import sys

from packwright.integrations.projecte.exploits import ExploitReport


def main(argv: list[str]) -> int:
    """Run the tool; the module doc string says what it does."""
    if not argv:
        print(__doc__)
        return 2
    report = ExploitReport.from_file(argv[0])
    print(report.summary())
    for e in report.worst(int(argv[1]) if len(argv) > 1 else 40):
        print('%9.0f -> %-9d %s%s' % (e.cost, e.value, '[rounding] ' if e.is_rounding_only else '', e.text[:160]))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
