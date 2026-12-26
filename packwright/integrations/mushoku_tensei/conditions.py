"""Conditions for quests and milestones, in Equivalent Access's requirement form, over Mineshoku's saved data (ids: native_rules.FactIds)."""

from collections.abc import Iterable

from packwright.integrations.equivalent_access.conditions import at_least, knows
from packwright.integrations.mushoku_tensei.native_rules import FactIds


def knowledge(school: str, minimum: float) -> dict:
    """Require Knowledge of a school."""
    return at_least(FactIds.knowledge(school), minimum)


def proficiency(school: str, minimum: float) -> dict:
    """Require proficiency in a school."""
    return at_least(FactIds.proficiency(school), minimum)


def touki(field: str, minimum: float) -> dict:
    """Require a Battle Aura value."""
    return at_least(FactIds.touki(field), minimum)


def knows_one_of_spells(spell_ids: Iterable[str]) -> dict:
    """Require one of these spells."""
    return knows(FactIds.SPELLS, sorted(spell_ids))


def has_skill(skill_id: str) -> dict:
    """Require a skill."""
    return knows(FactIds.SKILLS, [skill_id])


def has_one_of_skills(skill_ids: Iterable[str]) -> dict:
    """Require one of these skills."""
    return knows(FactIds.SKILLS, sorted(skill_ids))


def knows_one_of_techniques(technique_ids: Iterable[str]) -> dict:
    """Require one of these techniques."""
    return knows(FactIds.TECHNIQUES, sorted(technique_ids))
