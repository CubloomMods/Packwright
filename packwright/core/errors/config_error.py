from packwright.core.errors.packwright_error import PackwrightError


class ConfigError(PackwrightError):
    """packwright.json is missing or wrong."""
