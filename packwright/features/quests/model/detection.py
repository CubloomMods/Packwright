from dataclasses import dataclass


@dataclass(frozen=True)
class Detection:
    """Completes a command-only quest by itself once the player\'s own data meets one of the alternatives.

    What a condition looks like depends on the mod that checks it."""

    id: str  # name of the check in the config files
    quest: str  # key of the quest it completes
    alternatives: tuple  # sets of conditions; meeting any one set is enough
    message: str = ''  # chat line shown when it completes, or empty
