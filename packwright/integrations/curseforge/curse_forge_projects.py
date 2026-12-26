import time
from pathlib import Path

from packwright.core.constants.curseforge import LOOKUP_HOST
from packwright.core.errors import InvalidDataError, NoCompatibleFileError
from packwright.features.pack.mod_file import ModFile
from packwright.features.pack.mod_project import ModProject
from packwright.integrations.curseforge.project_parser import parse_project
from packwright.integrations.curseforge.web import read_url


class CurseForgeProjects:
    """Finds which file of a mod the pack should use.

    Asks CFWidget, a free copy of CurseForge's data, and saves each answer in cache/cf/.
    """

    def __init__(
        self, cache_dir: str | Path, minecraft: str, loader_label: str, delay: float = 0.7, *, refresh: bool = False
    ) -> None:
        """Cache under `cache_dir/cf` and only offer files for this version and loader.

        With `refresh`, each mod is asked for again once, replacing its saved answer.
        """
        self.dir = Path(cache_dir) / 'cf'
        self.minecraft = minecraft
        self.loader_label = loader_label
        self.delay = delay
        self.refresh = refresh
        self._refreshed: set[str] = set()
        self.dir.mkdir(parents=True, exist_ok=True)

    def info(self, slug_or_id: str) -> ModProject:
        """What CurseForge knows about a mod, including its files.

        The saved answer is reused until it is deleted or `refresh` is set.
        A bad answer is not saved.
        """
        path = self.dir / f'{slug_or_id}.json'
        if path.exists() and not (self.refresh and slug_or_id not in self._refreshed):
            try:
                return parse_project(path.read_bytes())
            except InvalidDataError as error:
                raise InvalidDataError(f'{path}: {error} (run again with --refresh)') from error
        target = slug_or_id if slug_or_id.isdigit() else 'minecraft/mc-mods/' + slug_or_id
        body = read_url(LOOKUP_HOST + target, 30)
        time.sleep(self.delay)
        project = parse_project(body)
        path.write_bytes(body)
        self._refreshed.add(slug_or_id)
        return project

    def compatible_files(self, project: ModProject) -> list[ModFile]:
        """Files built for this Minecraft version and loader, newest upload first."""
        files = [f for f in project.files if self.minecraft in f.versions and self.loader_label in f.versions]
        return sorted(files, key=lambda f: f.uploaded_at, reverse=True)

    def pick(self, project: ModProject, pin: int | None = None) -> ModFile:
        """The newest file for this Minecraft version and loader, or the pinned one.

        Raises if there is none.
        """
        files = self.compatible_files(project)
        title = project.title
        if not files:
            raise NoCompatibleFileError(f'{title}: no {self.minecraft} {self.loader_label} file')
        if pin is None:
            return files[0]
        for f in files:
            if f.id == pin:
                return f
        raise NoCompatibleFileError(
            f'{title}: pinned file {pin} is not a {self.minecraft} {self.loader_label} file '
            '(if it is newer than the saved answer, run: packwright lock --refresh)'
        )
