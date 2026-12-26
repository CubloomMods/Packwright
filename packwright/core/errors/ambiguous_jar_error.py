from packwright.core.errors.packwright_error import PackwrightError


class AmbiguousJarError(PackwrightError, ValueError):
    """A pattern for one of the pack's own jars matches several files, so two versions of a mod would be installed."""
