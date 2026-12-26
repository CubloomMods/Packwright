"""Format and check what is being committed. Installed by install.py; the language adapter sits beside it."""
import json
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
# Windows refuses command lines of about 8000 characters through a .bat file.
LIMIT = 6000


def git(root, *args):
    out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True).stdout
    return out.decode("utf-8", "surrogateescape")


def names(root, *args):
    return [n for n in git(root, "diff", "--name-only", "-z", *args).split("\0") if n]


def batches(paths):
    """Split paths into groups that fit on a command line."""
    group, size = [], 0
    for path in paths:
        if group and size + len(path) + 1 > LIMIT:
            yield group
            group, size = [], 0
        group.append(path)
        size += len(path) + 1
    yield group


def project_python(root):
    """The interpreter of the project's own virtual environment, else the one running the hook."""
    own = root / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    return str(own) if own.is_file() else sys.executable


def arguments(root, command, group):
    """Fill in a command. `{files}` is one comma joined argument and `{files...}` is one argument for each file."""
    gradlew = str(root / ("gradlew.bat" if os.name == "nt" else "gradlew"))
    filled = []
    for part in command:
        if part == "{files...}":
            filled += group
        else:
            part = part.replace("{gradlew}", gradlew).replace("{python}", project_python(root))
            filled.append(part.replace("{files}", ",".join(group)))
    return filled


def run(root, commands, files):
    """Run one command or a list of them, once for each batch of files when it takes them. Stops at the first failure."""
    if commands and isinstance(commands[0], str):
        commands = [commands]
    for command in commands:
        takes_files = any("{files" in part for part in command)
        for group in batches([str(root / f) for f in files]) if takes_files else [[]]:
            code = subprocess.run(arguments(root, command, group), cwd=root).returncode
            if code:
                return code
    return 0


def stop(message):
    print(f"pre-commit: {message}", file=sys.stderr)
    return 1


def main(root=None, adapter=None):
    root = pathlib.Path(root or git(".", "rev-parse", "--show-toplevel").strip())
    adapter = adapter or json.loads((HERE / "adapter.json").read_text(encoding="utf-8"))
    staged = [f for f in names(root, "--cached", "--diff-filter=ACMR")
              if f.endswith(adapter["suffix"]) and not f.startswith(tuple(adapter.get("exclude", [])))]
    if not staged:
        return 0
    partial = sorted(set(staged) & set(names(root)))
    if partial:
        return stop("these files have changes that are not staged. Stage or stash them, then commit again:\n  "
                    + "\n  ".join(partial))
    if run(root, adapter["format"], staged):
        return stop("formatting failed, see above.")
    git(root, "add", "--", *staged)
    if run(root, adapter["check"], staged):
        return stop("the code check failed, see above.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
