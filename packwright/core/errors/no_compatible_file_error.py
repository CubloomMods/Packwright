from packwright.core.errors.packwright_error import PackwrightError


class NoCompatibleFileError(PackwrightError, LookupError):
    """A mod has no file for this Minecraft version and loader, or the pinned file is not one."""
