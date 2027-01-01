"""Reads a quest's check: what FTB Quests asks for itself, or what Equivalent Access must watch."""

from collections.abc import Mapping

from packwright.core.content_error import ContentError
from packwright.features.quests import model
from packwright.integrations.equivalent_access import conditions
from packwright.integrations.equivalent_access.saved_data import STORIES_OWNED
from packwright.integrations.mushoku_tensei.native_rules import FactIds
from packwright.integrations.mushoku_tensei.native_rules.guild_data import GUILD_DATA

# Checks on a number Equivalent Access counts, by the word the reward uses for it.
COUNTED = ('coins', 'stories')
# Checks on the player's saved data.
SAVED = ('spells', 'skills', 'technique', 'practice', 'story', 'guild', 'touki')
# Checks FTB Quests can do by itself.
NATIVE = ('item', 'kill', 'place', 'biome', 'stat')


def kind(check: Mapping[str, object]) -> str:
    """The word that says how a check is read. Raises ContentError unless there is exactly one."""
    found = [word for word in (*NATIVE, *COUNTED, *SAVED) if word in check]
    # `count` and the like may sit beside the word, so only the words above are counted.
    if len(found) != 1:
        raise ContentError(f'a check needs exactly one of {", ".join((*NATIVE, *COUNTED, *SAVED))}: {dict(check)}')
    return found[0]


def task(check: Mapping[str, object]) -> model.Task:
    """The FTB Quests task of a check."""
    word = kind(check)
    if word == 'item':
        return model.Item(str(check['item']), _number(check, 'count', 1))
    if word == 'kill':
        return model.Kill(str(check['kill']), _number(check, 'count', 1))
    if word == 'place':
        return model.Structure(str(check['place']))
    if word == 'biome':
        return model.Biome(str(check['biome']))
    if word == 'stat':
        return model.Stat(str(check['stat']), _number(check, 'value', 1))
    return model.Custom()


def condition(check: Mapping[str, object]) -> dict[str, object] | None:
    """What Equivalent Access must see in the saved data, or None for the other checks."""
    word = kind(check)
    if word == 'spells':
        return conditions.knows(FactIds.SPELLS, _names(check['spells']), _number(check, 'count', 1))
    if word == 'skills':
        return conditions.knows(FactIds.SKILLS, _names(check['skills']))
    if word == 'technique':
        return conditions.knows(FactIds.TECHNIQUES, [str(check['technique'])])
    if word == 'practice':
        school = str(check['practice'])
        return conditions.at_least(FactIds.proficiency(school), _number(check, 'points'), school.title() + ' practice')
    if word == 'story':
        return conditions.at_least('story_' + str(check['story']), 1, 'Story')
    if word == 'guild':
        return conditions.at_least('guild_' + str(check['guild']), _number(check, 'min'), str(check['label']))
    if word == 'touki':
        field = str(check['touki'])
        return conditions.at_least(FactIds.touki(field), _number(check, 'min'), str(check['label']))
    return None


def path(fact: str) -> str:
    """Where in the player's saved data a fact is kept."""
    if fact.startswith('story_'):
        return STORIES_OWNED + fact.removeprefix('story_')
    if fact.startswith('guild_'):
        return GUILD_DATA + fact.removeprefix('guild_')
    # Battle Aura values are kept by Mineshoku, which FactIds knows.
    return FactIds.path(fact)


def _number(check: Mapping[str, object], name: str, fallback: int | None = None) -> int:
    """A whole number of a check. Raises ContentError when it is missing or not one."""
    value = check.get(name, fallback)
    if not isinstance(value, int) or isinstance(value, bool):
        raise ContentError(f'`{name}` must be a whole number: {dict(check)}')
    return value


def _names(value: object) -> list[str]:
    """A list of ids. Raises ContentError for anything else."""
    if not isinstance(value, list):
        raise ContentError(f'a list of ids was expected, not {value!r}')
    return [str(name) for name in value]
