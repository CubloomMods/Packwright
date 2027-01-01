import json
import re
from dataclasses import dataclass
from pathlib import Path

from packwright.core.constants import devpack as names
from packwright.core.errors import DevpackError
from packwright.features.devpack.flavour import Flavour
from packwright.features.devpack.project import Project


@dataclass(frozen=True)
class Devpack:
    """The settings every flavour shares, read from `devpack.json`."""

    root: Path  # the folder that holds devpack.json
    minecraft: str  # Minecraft version
    loader_version: str  # NeoForge version
    projects: dict[str, Project]  # your own mods, by name
    default: str | None = None  # the flavour used when none is named

    @staticmethod
    def find(start: str | Path) -> Path:
        """The devpack folder of `start`: itself or its `devpack` folder. Raises when neither has a devpack.json."""
        for folder in (Path(start), Path(start) / names.FOLDER):
            if (folder / names.FILE).is_file():
                return folder.resolve()
        raise DevpackError(f'No {names.FILE} in {Path(start).resolve()} or its {names.FOLDER} folder')

    @staticmethod
    def exists(start: str | Path) -> bool:
        """Whether `start` or its `devpack` folder has a devpack.json."""
        return any((folder / names.FILE).is_file() for folder in (Path(start), Path(start) / names.FOLDER))

    @staticmethod
    def load(root: Path) -> Devpack:
        """Reads devpack.json. Raises on a broken file or a missing setting."""
        data = read_object(root / names.FILE)
        try:
            projects = {
                name: Project(name, (root / entry['path']).resolve(), entry['task'], entry['jar'])
                for name, entry in data.get('projects', {}).items()
            }
            return Devpack(root, data['minecraft'], data['loader'], projects, data.get('default'))
        except (KeyError, TypeError, AttributeError) as error:
            raise DevpackError(f'{names.FILE}: missing or wrong setting {error}') from error

    def names(self) -> list[str]:
        """The flavours there are."""
        return sorted(file.stem for file in (self.root / names.FLAVOURS).glob('*.json'))

    def flavour(self, name: str, seen: tuple[str, ...] = ()) -> Flavour:
        """The flavour with what it extends: another flavour by name, or a modpack by its folder."""
        file = self.root / names.FLAVOURS / f'{name}.json'
        if not re.fullmatch(names.FLAVOUR_NAME, name) or not file.is_file():
            raise DevpackError(f'no flavour "{name}"; there are: {", ".join(self.names()) or "none"}')
        if name in seen:
            raise DevpackError(f'flavours extend each other in a loop: {" -> ".join((*seen, name))}')
        data = read_object(file)
        unknown = set(data) - {'extends', 'mods', 'with'}
        if unknown:
            raise DevpackError(f'{file.name}: unknown settings {sorted(unknown)}')
        extends = data.get('extends')
        base = Flavour(name, (), (), ())
        if isinstance(extends, str) and (self.root / extends / 'packwright.json').is_file():
            base = Flavour(name, (), (), (), (self.root / extends).resolve())
        elif extends is not None:
            base = self.flavour(str(extends), (*seen, name))
        mods = self._listed(file, data, 'mods')
        projects = self._listed(file, data, 'with')
        twice = {mod for mod in mods if mods.count(mod) > 1}
        if twice:
            raise DevpackError(f'{file.name}: listed twice: {sorted(twice)}')
        own = self.root / names.OVERRIDES / name
        return Flavour(
            name,
            tuple(dict.fromkeys((*base.mods, *mods))),
            tuple(dict.fromkeys((*base.projects, *projects))),
            (*base.overrides, own) if own.is_dir() else base.overrides,
            base.pack,
        )

    def named(self, name: str | None) -> Flavour:
        """The flavour of this name, or the default one. Raises when there is neither."""
        chosen = name or self.default
        if not chosen:
            raise DevpackError(f'name a flavour or set "default" in {names.FILE}; there are: {", ".join(self.names())}')
        return self.flavour(chosen)

    def project(self, name: str) -> Project:
        """One of your own mods by name."""
        if name not in self.projects:
            raise DevpackError(f'no project "{name}" in {names.FILE}; there are: {", ".join(self.projects) or "none"}')
        return self.projects[name]

    @staticmethod
    def _listed(file: Path, data: dict, key: str) -> list[str]:
        """A list of names of a flavour file, empty when it has none."""
        value = data.get(key, [])
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            raise DevpackError(f'{file.name}: "{key}" must be a list of names')
        return value


def read_object(file: Path) -> dict:
    """The JSON object in a file."""
    try:
        data = json.loads(file.read_text(encoding='utf-8'))
    except ValueError as error:
        raise DevpackError(f'{file.name} is not valid JSON: {error}') from error
    if not isinstance(data, dict):
        raise DevpackError(f'{file.name}: expected an object')
    return data
