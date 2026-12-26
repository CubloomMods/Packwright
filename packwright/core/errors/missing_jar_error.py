from packwright.core.errors.packwright_error import PackwrightError


class MissingJarError(PackwrightError, FileNotFoundError):
    """A locked mod jar is not in the local cache, or one of the pack's own jars has not been built."""
