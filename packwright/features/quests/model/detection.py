from dataclasses import dataclass


@dataclass(frozen=True)
class Detection:
    """Completes the Custom-task quest `quest` by itself when one of the `alternatives` holds. Each alternative is a tuple of conditions in
    Equivalent Access's requirement form (mineshoku/conditions.py), so "in any school" is one alternative per school."""

    id: str
    quest: str
    alternatives: tuple
    message: str = ''
