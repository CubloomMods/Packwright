from packwright.core.errors.packwright_error import PackwrightError


class ModListError(PackwrightError, ValueError):
    """The mod list has a line that cannot be used."""
