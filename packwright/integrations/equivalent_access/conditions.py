"""Requirement dictionaries in Equivalent Access's form, used by shop rows and milestones (see its PACK_MAKERS)."""

from collections.abc import Iterable


def _labelled(condition: dict, label: str | None, short: str | None) -> dict:
    if label is not None:
        condition['label'] = label
    if short is not None:
        condition['short'] = short
    return condition


def at_least(fact: str, minimum: float, label: str | None = None, short: str | None = None) -> dict:
    """The fact must be at least the minimum."""
    return _labelled({'fact': fact, 'min': minimum}, label, short)


def below(fact: str, limit: float, label: str | None = None, short: str | None = None) -> dict:
    """The fact must be below the limit."""
    return _labelled({'fact': fact, 'below': limit}, label, short)


def lacks(fact: str, value: str, label: str) -> dict:
    """The fact's list must not hold the value."""
    return {'lacks': fact, 'value': value, 'label': label}


def knows(fact: str, of: list[str], count: int = 1) -> dict:
    """The fact's list must hold a number of these ids."""
    return {'known': fact, 'count': count, 'of': of}


def fact_ids(conditions: Iterable) -> set:
    """Every fact id the conditions read."""
    return {c.get('fact') or c.get('known') or c.get('lacks') for c in conditions}
