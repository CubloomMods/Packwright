#!/usr/bin/env python3
"""Check doc strings, one class for each file and file names (STYLE-001, STYLE-003, STYLE-010, PY-004).

  check_python.py --repo PROJECT

It can tell that a comment exists, not that it makes sense. A reviewer does that (REVIEW-004).
"""
import argparse
import ast
import io
import os
import subprocess
import sys
import tokenize
from pathlib import Path

# Generated or third-party folders at the project's root. `test/` holds game instances.
SKIPPED = {"ai", "build", "dist", "cache", "test"}
ENUMS = {"Enum", "IntEnum", "StrEnum", "Flag", "IntFlag", "ReprEnum"}
# unittest calls these itself, so they carry no news for a reader.
FIXTURES = {"setUp", "tearDown", "setUpClass", "tearDownClass"}
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


def python_files(repo: Path) -> list[Path]:
    """Use Git's ignore rules in a checkout, including linked worktrees."""
    if not (repo / ".git").exists():
        return sorted(repo.rglob("*.py"))
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", "*.py"],
        cwd=repo, stdout=subprocess.PIPE, check=True,
    )
    return sorted(repo / os.fsdecode(name) for name in result.stdout.split(b"\0") if name)


def sources(repo: Path) -> list[Path]:
    """The project's own Python files: no dot folders and no generated folder at the root."""
    found = []
    for path in python_files(repo):
        parts = path.relative_to(repo).parts
        if parts[0] in SKIPPED or parts[:2] == ("gradle", "standards"):
            continue
        if any(part.startswith(".") or part == "__pycache__" for part in parts):
            continue
        if path.is_file():
            found.append(path)
    return found


def flat(name: str) -> str:
    """A name without underscores or capitals, so `map_bounds` and `MapBounds` compare equal."""
    return name.replace("_", "").lower()


def named(stem: str, wanted: str, folder: str) -> bool:
    """Whether `stem` is `wanted`, with or without the folder's own word."""
    allowed = {wanted}
    for word in {folder, folder.removesuffix("s")}:
        if word:
            allowed |= {wanted.removeprefix(word), wanted.removesuffix(word)}
    return stem in allowed


def file_matches(path: Path, name: str) -> bool:
    """Whether the file is named after the class. `test_x.py` may hold `XTests`."""
    stem, wanted, folder = flat(path.stem), flat(name), flat(path.parent.name)
    if named(stem, wanted, folder):
        return True
    is_suite = path.stem.startswith("test_") and name.endswith("Tests")
    return is_suite and named(stem.removeprefix("test"), wanted.removesuffix("tests"), folder)


def module_name(path: Path) -> tuple[str, ...]:
    """The dotted parts a file is imported by, from the project's root."""
    parts = path.with_suffix("").parts
    return parts[:-1] if parts[-1] == "__init__" else parts


class Classes:
    """Finds the class a base name means, through the importing file's imports."""

    def __init__(self, trees: dict) -> None:
        """Index every class and import of `trees`, keyed by path relative to the project."""
        self.modules = {module_name(path): (path, tree) for path, tree in trees.items()}
        self.classes = {
            (module, node.name): node
            for module, (_, tree) in self.modules.items()
            for node in ast.walk(tree)
            if isinstance(node, ast.ClassDef)
        }
        self.imports = {module: self._imports(module, path, tree) for module, (path, tree) in self.modules.items()}

    @staticmethod
    def _imports(module: tuple, path: Path, tree: ast.Module) -> dict:
        """What each imported name of a file stands for, as dotted parts."""
        names = {}
        package = module if path.stem == "__init__" else module[:-1]
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    parts = tuple(alias.name.split("."))
                    names[alias.asname or parts[0]] = parts if alias.asname else parts[:1]
            elif isinstance(node, ast.ImportFrom):
                base = package[: len(package) - node.level + 1] if node.level else ()
                base += tuple(node.module.split(".")) if node.module else ()
                for alias in node.names:
                    names[alias.asname or alias.name] = (*base, alias.name)
        return names

    def _module(self, parts: tuple, importer: tuple) -> tuple | None:
        """The one module `importer` gets for `parts`, which may sit under a folder such as `src/`."""
        if parts in self.modules:
            return parts
        # A script imports its neighbours first. A folder with `__init__.py` is a package, which does not.
        folder = importer[:-1]
        if parts and folder not in self.modules and folder + parts in self.modules:
            return folder + parts
        if not parts or parts[0] in sys.stdlib_module_names:
            return None
        found = [m for m in self.modules if m[-len(parts) :] == parts]
        return found[0] if len(found) == 1 else None

    def find(self, module: tuple, parts: tuple, seen: frozenset = frozenset()) -> tuple | None:
        """The (module, class name) that `parts` means inside `module`, or None outside the project."""
        if (module, parts) in seen:
            return None
        if len(parts) == 1 and (module, parts[0]) in self.classes:
            return module, parts[0]
        target = self.imports[module].get(parts[0])
        if target is None:
            return None
        full = target + parts[1:]
        for cut in range(len(full) - 1, 0, -1):
            found = self._module(full[:cut], module)
            if found is not None:
                return self.find(found, full[cut:], seen | {(module, parts)})
        return None

    def parents(self, module: tuple, node: ast.ClassDef) -> list:
        """The project's own parents of a class, as (module, class name)."""
        found = []
        for base in node.bases:
            dotted = ast.unparse(base).split("[")[0]
            key = self.find(module, tuple(dotted.split(".")))
            if key:
                found.append(key)
        return found

    def is_enum(self, module: tuple, node: ast.ClassDef, seen: frozenset = frozenset()) -> bool:
        """Whether a class is an enum, directly or through a parent in the project."""
        if ENUMS & set(base_names(node)):
            return True
        return any(
            key not in seen and self.is_enum(key[0], self.classes[key], seen | {key})
            for key in self.parents(module, node)
        )

    def inherited(self, module: tuple, owner: ast.ClassDef, method: str) -> bool:
        """Whether a parent class of `owner` documents `method`, which makes a second comment a repeat."""
        waiting, seen = self.parents(module, owner), set()
        while waiting:
            key = waiting.pop()
            if key in seen:
                continue
            seen.add(key)
            node = self.classes[key]
            if any(isinstance(m, FUNCTIONS) and m.name == method and ast.get_docstring(m) for m in node.body):
                return True
            waiting += self.parents(key[0], node)
        return False


def base_names(node: ast.ClassDef) -> list[str]:
    """The names a class inherits from, without module or generic parts."""
    return [ast.unparse(base).split("[")[0].split(".")[-1] for base in node.bases]


def uncommented(tree: ast.Module, module: tuple, classes: Classes, is_test: bool):
    """Each class and function, private and nested ones included, that needs a doc string and has none."""
    owners = {id(m): c for c in ast.walk(tree) if isinstance(c, ast.ClassDef) for m in c.body}
    for node in ast.walk(tree):
        if not isinstance(node, (ast.ClassDef, *FUNCTIONS)) or ast.get_docstring(node):
            continue
        if isinstance(node, FUNCTIONS):
            owner = owners.get(id(node))
            if is_test and owner and (node.name.startswith("test_") or node.name in FIXTURES):
                continue
            if any(ast.unparse(d).split(".")[-1] == "override" for d in node.decorator_list):
                continue
            if owner and classes.inherited(module, owner, node.name):
                continue
        yield node


def bare_fields(tree: ast.Module, source: str):
    """Each dataclass field with no comment on its line or above it, as (line number, class, field)."""
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    comments = {token.start[0] for token in tokens if token.type == tokenize.COMMENT}
    lines = source.split("\n")
    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef) or not any("dataclass" in ast.unparse(d) for d in node.decorator_list):
            continue
        for field in node.body:
            if not isinstance(field, ast.AnnAssign):
                continue
            beside = field.lineno in comments or field.end_lineno in comments
            above = field.lineno - 1 in comments and lines[field.lineno - 2].strip().startswith("#")
            if not beside and not above:
                yield field.lineno, node.name, ast.unparse(field.target)


def check(repo: Path) -> list[str]:
    """One line for each broken rule."""
    texts = {p.relative_to(repo): p.read_text(encoding="utf-8") for p in sources(repo)}
    trees = {p: ast.parse(text, filename=str(p)) for p, text in texts.items()}
    classes_of = Classes(trees)
    problems = []
    for path, tree in trees.items():
        name = path.as_posix()
        classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
        enums = [c for c in classes if classes_of.is_enum(module_name(path), c)]
        only_enums = classes and len(enums) == len(classes)
        in_constants = path.parts[-3:-1] == ("core", "constants")
        if len(classes) > 1 and not only_enums:
            problems.append(f"{name}: holds {len(classes)} classes, one is allowed (STYLE-003)")
        elif len(classes) == 1 and not (only_enums and in_constants) and not file_matches(repo / path, classes[0].name):
            problems.append(f"{name}: is not named after its class {classes[0].name} (STYLE-010)")
        for line, owner, field in bare_fields(tree, texts[path]):
            problems.append(f"{name}:{line}: {owner}.{field} has no comment (STYLE-001)")
        for node in uncommented(tree, module_name(path), classes_of, "tests" in path.parts):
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
