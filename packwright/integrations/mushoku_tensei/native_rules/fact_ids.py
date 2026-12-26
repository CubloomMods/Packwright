from collections.abc import Iterable

from packwright.integrations.mushoku_tensei.native_rules.magic_facts import MagicFacts
from packwright.integrations.mushoku_tensei.native_rules.ranks import TOUKI_FIELDS


class FactIds:
    """The names Equivalent Access config files give those paths (`facts`), and the way back from a name to its path."""

    SPELLS = 'spells'
    SKILLS = 'skills'
    ORIGIN = 'origin'
    TECHNIQUES = 'sword_techniques'

    @staticmethod
    def knowledge(school: str) -> str:
        """The short name shops use for the player's knowledge of a school."""
        return school + '_knowledge'

    @staticmethod
    def proficiency(school: str) -> str:
        """The short name shops use for the player's practice in a school."""
        return school + '_proficiency'

    @staticmethod
    def touki(field: str) -> str:
        """The short name shops use for a Battle Aura value."""
        if field not in TOUKI_FIELDS:
            raise ValueError('Mineshoku saves no Battle Aura field %r' % field)
        return 'touki_' + field

    @classmethod
    def path(cls, fact_id: str) -> str:
        """Where in the player's saved data the value behind a short name is stored."""
        fixed = {
            cls.SPELLS: MagicFacts.SPELLS,
            cls.SKILLS: MagicFacts.SKILLS,
            cls.ORIGIN: MagicFacts.ORIGIN,
            cls.TECHNIQUES: MagicFacts.TECHNIQUES,
        }
        if fact_id in fixed:
            return fixed[fact_id]
        if fact_id.startswith('touki_'):
            return MagicFacts.touki(fact_id[len('touki_') :])
        for suffix, build in (('_knowledge', MagicFacts.knowledge), ('_proficiency', MagicFacts.proficiency)):
            if fact_id.endswith(suffix):
                return build(fact_id[: -len(suffix)])
        raise KeyError('no known path for fact %r' % fact_id)

    @classmethod
    def declare(cls, fact_ids: Iterable[str]) -> dict[str, str]:
        """Lists each short name with its place in the saved data, as config files need it."""
        return {fact_id: cls.path(fact_id) for fact_id in sorted(set(fact_ids))}
