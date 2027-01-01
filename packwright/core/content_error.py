"""A mistake in a pack's content files."""

from packwright.core.errors import PackwrightError


class ContentError(PackwrightError):
    """A content file is missing, incomplete or names something that does not exist."""
