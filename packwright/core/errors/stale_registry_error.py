from packwright.core.errors.packwright_error import PackwrightError


class StaleRegistryError(PackwrightError, ValueError):
    """The id dumps still contain ids of mods that are no longer installed, so validation would accept dead references."""
