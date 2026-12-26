# Python

Only what Python does differently.

<!-- standards-requires: generic/style.md, generic/testing.md -->

**PY-001 — Version and dependencies (MUST).**
- Declare the oldest supported Python version and every dependency, with pinned versions, in `pyproject.toml`.
- CI runs the tests on that oldest version.
- Pin a Git dependency to a commit. A tool may move that commit to the head of a chosen branch.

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
- Enums may share one file. A file with several enums, or under `core/constants/`, is named after what they hold, which overrides STYLE-010.
- A package may re-export its classes from `__init__.py`, so importers name the package.

**PY-004 — Doc strings (MUST).**
- Write the doc comments of STYLE-001 as doc strings.
- A method that overrides a documented one needs none. Mark it `@override` when the parent is outside the project.
- A test class has its group name. A test method and the `unittest` fixtures need none.
- Every dataclass field has a comment, on its line or just above it.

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
- Tests use `unittest` under `tests/`, in a `test_<subject>.py` for the `<Subject>Tests` class it holds.
- A module with several subjects gets a folder under `tests/` named after it, with one file for each.
- The doc string of the class is the group name of TEST-009.

**PY-008 — Format and analysis (MUST).**
- Format and lint with `ruff`.
- Check types with `mypy`.
- Check comments, classes and file names with the standards' `check_python.py`.
- CI and the commit hook fail on a finding.

**PY-009 — Classes and contracts (MUST).**
- Behaviour with dependencies lives in a class that receives them in its constructor.
- A feature reaches an external system, such as a file format or a service, through a `typing.Protocol`.
- Inherit only for a data contract, where each subclass describes its own data.
- Inheritance that the language or a framework requires is allowed, such as `unittest.TestCase`, `Exception`, `Protocol` and `Enum`.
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
