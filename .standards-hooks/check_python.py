#!/usr/bin/env python3
"""Check doc strings, one class for each file and file names (STYLE-001, STYLE-003, STYLE-010, PY-004).

  check_python.py --repo PROJECT

It can tell that a comment exists, not that it makes sense. A reviewer does that (REVIEW-004).
"""
import argparse
import ast
import re
import sys
from pathlib import Path

SKIPPED = {".git", ".venv", ".step-build", ".standards-tool", ".standards-hooks", "ai", "build", "dist", "cache"}
# unittest calls these itself, so they carry no news for a reader.
FIXTURES = {"setUp", "tearDown", "setUpClass", "tearDownClass"}
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


def sources(repo: Path) -> list[Path]:
    """The project's own Python files. `test/` holds game instances, so it is left out."""
    found = []
    for path in sorted(repo.rglob("*.py")):
        parts = path.relative_to(repo).parts
        if not SKIPPED & set(parts) and parts[0] != "test":
            found.append(path)
    return found


def flat(name: str) -> str:
    """A name without underscores or capitals, so `map_bounds` and `MapBounds` compare equal."""
    return name.replace("_", "").lower()


def file_matches(path: Path, name: str) -> bool:
    """Whether the file is named after the class. The folder's own word may be left out (`errors/config.py`)."""
    stem, wanted = flat(path.stem), flat(name)
    if path.stem.startswith("test_"):
        stem, wanted = stem.removeprefix("test"), wanted.removesuffix("tests")
    folder = flat(path.parent.name)
    allowed = {wanted}
    for word in {folder, folder.removesuffix("s")}:
        if word:
            allowed |= {wanted.removeprefix(word), wanted.removesuffix(word)}
    return stem in allowed


def base_names(node: ast.ClassDef) -> list[str]:
    """The names a class inherits from, without module or generic parts."""
    return [ast.unparse(base).split("[")[0].split(".")[-1] for base in node.bases]


def documented_methods(trees: dict) -> dict:
    """For each class name in the project: the methods it documents, and its bases."""
    index: dict = {}
    for tree in trees.values():
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                methods = {m.name for m in node.body if isinstance(m, FUNCTIONS) and ast.get_docstring(m)}
                index[node.name] = (methods, base_names(node))
    return index


def inherited(index: dict, owner: ast.ClassDef, method: str) -> bool:
    """Whether a parent class of `owner` documents `method`, which makes a second comment a repeat."""
    waiting, seen = base_names(owner), set()
    while waiting:
        name = waiting.pop()
        if name in seen or name not in index:
            continue
        seen.add(name)
        methods, bases = index[name]
        if method in methods:
            return True
        waiting += bases
    return False


def uncommented(tree: ast.Module, index: dict, is_test: bool):
    """Each class and function, private and nested ones included, that needs a doc string and has none."""
    owners = {id(m): c for c in ast.walk(tree) if isinstance(c, ast.ClassDef) for m in c.body}
    for node in ast.walk(tree):
        if not isinstance(node, (ast.ClassDef, *FUNCTIONS)) or ast.get_docstring(node):
            continue
        if isinstance(node, FUNCTIONS):
            if is_test and (node.name.startswith("test_") or node.name in FIXTURES):
                continue
            if any(ast.unparse(d).split(".")[-1] == "override" for d in node.decorator_list):
                continue
            if id(node) in owners and inherited(index, owners[id(node)], node.name):
                continue
        yield node


def bare_fields(tree: ast.Module, lines: list[str]):
    """Each dataclass field with no comment on its line or above it, as (line number, class, field)."""
    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef) or not any("dataclass" in ast.unparse(d) for d in node.decorator_list):
            continue
        for field in node.body:
            if not isinstance(field, ast.AnnAssign):
                continue
            beside = "#" in lines[field.end_lineno - 1]
            above = lines[field.lineno - 2].strip().startswith("#")
            if not beside and not above:
                yield field.lineno, node.name, ast.unparse(field.target)


def check(repo: Path) -> list[str]:
    """One line for each broken rule."""
    trees = {p: ast.parse(p.read_text(encoding="utf-8"), filename=str(p)) for p in sources(repo)}
    index = documented_methods(trees)
    problems = []
    for path, tree in trees.items():
        name = path.relative_to(repo).as_posix()
        is_test = "tests" in path.relative_to(repo).parts
        classes = [n for n in tree.body if isinstance(n, ast.ClassDef)]
        if classes and not all("Enum" in " ".join(base_names(c)) for c in classes):
            if len(classes) > 1:
                problems.append(f"{name}: holds {len(classes)} classes, one is allowed (STYLE-003)")
            elif not file_matches(path, classes[0].name):
                problems.append(f"{name}: is not named after its class {classes[0].name} (STYLE-010)")
        for line, owner, field in bare_fields(tree, path.read_text(encoding="utf-8").splitlines()):
            problems.append(f"{name}:{line}: {owner}.{field} has no comment (STYLE-001)")
        for node in uncommented(tree, index, is_test):
            problems.append(f"{name}:{node.lineno}: {node.name} has no doc string (STYLE-001)")
    return problems


def main(argv: list[str] | None = None) -> int:
    """Print the problems and return 1 when there are any."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("."))
    found = check(parser.parse_args(argv).repo.resolve())
    print("\n".join(found) if found else "OK: Python follows STYLE-001, STYLE-003 and STYLE-010")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
