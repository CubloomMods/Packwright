from dataclasses import dataclass

from packwright.features.pack.mod_file import ModFile


@dataclass(frozen=True)
class ModProject:
    """One mod on the platform, with every file it offers."""

    id: int  # project id on the platform
    title: str  # display name
    files: tuple[ModFile, ...]  # in the order the platform lists them
