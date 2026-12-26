from packwright.core.errors.packwright_error import PackwrightError


class PackCheckError(PackwrightError):
    """The mod list, lock file and overrides do not agree, so the pack must not be built."""
