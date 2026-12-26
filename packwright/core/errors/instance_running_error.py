from packwright.core.errors.packwright_error import PackwrightError


class InstanceRunningError(PackwrightError, RuntimeError):
    """A game process is using the instance. Ask the person to close it; never kill it."""
