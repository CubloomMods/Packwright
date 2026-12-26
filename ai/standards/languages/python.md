# Python

Only what Python does differently.

<!-- standards-requires: generic/style.md, generic/testing.md -->

**PY-001 — Version and dependencies (MUST).**
- Declare the oldest supported Python version and every dependency, with pinned versions, in `pyproject.toml`.
- CI runs the tests on that oldest version.

**PY-002 — Types (MUST).**
- Every function signature has type hints.
- Immutable values are frozen dataclasses.
- A fixed set of modes is an `Enum`.
- A value that may be missing is typed `X | None`.
- Parse external data into types where it enters. Do not pass raw dictionaries between modules.

**PY-003 — Naming and layout (MUST).**
- Use `snake_case` for modules and functions, PascalCase for classes and UPPER_SNAKE_CASE for constants.
- Indent with four spaces. Do not use wildcard imports.
- Code is importable as packages. Do not edit `sys.path` to reach it.
- Shared constants and enums live in `core/constants/` (STYLE-004).
- One module may hold a family of small value types, such as the variants of one record. This narrows STYLE-003.

**PY-004 — Doc strings (MUST).**
- Write the doc comments of STYLE-001 as doc strings.
- An overriding method needs none when the method it overrides is documented.
- A test class has its group name, and a test method needs none.
- A function nested inside another function is private.
- The fields of a dataclass are documented in the class doc string when their names do not say enough.

**PY-005 — Command line tools (MUST).**
- A tool has a `main()` function behind `if __name__ == "__main__":`.
- Importing a module reads and writes nothing.
- A failure ends with a non-zero exit code.
- Results go to standard output and diagnostics to standard error. This output is not the logging of STYLE-009.

**PY-006 — Files and processes (MUST).**
- Build paths with `pathlib`.
- Name the encoding when reading or writing text, and the line ending when writing a committed file.
- Start a process with an argument list and `check=True`, without a shell.

**PY-007 — Tests (MUST).**
- Tests use `unittest` under `tests/`, in a `test_<module>.py` for the module they test.
- A group of TEST-009 is a `TestCase` class named `<Subject>Tests` whose doc string is the group name.

**PY-008 — Format and analysis (MUST).**
- Format and lint with `ruff`.
- Check types with `mypy`.
- CI fails on a finding.

**PY-009 — Classes and contracts (MUST).**
- Behaviour with dependencies lives in a class that receives them in its constructor.
- A feature reaches an external system, such as a file format or a service, through a `typing.Protocol`.
- Inherit only for a data contract, where each subclass describes its own data.
- A pure function with no state stays a function.

```python
class ReportWriter(Protocol):
    """Where a finished report goes."""

    def write(self, report: Report) -> None:
        """Store the report."""


class ReportBuilder:
    """Builds a report and hands it to its writer."""

    def __init__(self, writer: ReportWriter) -> None:
        """Use `writer` for every report."""
        self.writer = writer
```
