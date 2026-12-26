from packwright.core.errors.packwright_error import PackwrightError


class InvalidDataError(PackwrightError, ValueError):
    """Data from outside, such as a lookup answer or the lock file, is not in the expected form."""
