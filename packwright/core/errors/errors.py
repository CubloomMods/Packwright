"""Expected failures a user of the tool can act on."""


class PackwrightError(Exception):
    """Base of every expected failure."""


class ConfigError(PackwrightError):
    """packwright.json is missing or wrong."""


class ModListError(PackwrightError, ValueError):
    """The mod list has a line that cannot be used."""


class NoCompatibleFileError(PackwrightError, LookupError):
    """A mod has no file for this Minecraft version and loader, or the pinned file is not one."""


class MissingJarError(PackwrightError, FileNotFoundError):
    """A jar the pack needs does not exist."""
