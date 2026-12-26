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
    """A locked mod jar is not in the local cache, or one of the pack's own jars has not been built."""


class AmbiguousJarError(PackwrightError, ValueError):
    """A pattern for one of the pack's own jars matches several files, so two versions of a mod would be installed."""


class InstanceRunningError(PackwrightError, RuntimeError):
    """A game process is using the instance. Ask the person to close it; never kill it."""


class StaleRegistryError(PackwrightError, ValueError):
    """The id dumps still contain ids of mods that are no longer installed, so validation would accept dead references."""
