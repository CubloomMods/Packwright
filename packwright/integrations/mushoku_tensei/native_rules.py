"""What Mineshoku itself decides about magic, read from its code and data. The pack never changes these numbers; it builds on them.

Verified against mushoku_tensei-0.1.0-alpha-m195 (decompiled `Progression`, `SpellTomeItem`, `CastingManager`, `ModCommands`, `Race`, `OriginPerks`):
  - casting a spell needs the school's *proficiency* rank (proficiency thresholds below), and the spell must be known;
  - learning a spell from a tome needs the school's *Knowledge* (`learn_knowledge`, the same for every spell of a rank, both schools of a melded spell);
  - a Magic tab is visible when the player's *best* school reaches `tab_knowledge`. For three ranks that is more than learning needs, so a
    spell bought at the learning threshold could be hidden: the Library asks for the larger of the two in the spell's own school.
"""

from collections.abc import Iterable
from dataclasses import dataclass

MINESHOKU_FILE = 'mushoku_tensei-0.1.0-alpha-m195.jar'  # the build these numbers were read from; test_native_rules fails when the pin moves
MAGIC_ATTACHMENT = 'neoforge:attachments."mushoku_tensei:magic"'
ORIGIN_ATTACHMENT = 'neoforge:attachments."mushoku_tensei:origin"'
MANALESS_ORIGIN = 2  # `Origin.TRANSPORTED`: cannot cast or awaken


@dataclass(frozen=True)
class NativeRank:
    """What Mineshoku demands for one rank."""

    name: str
    proficiency: int  # school proficiency needed to cast a spell of this rank
    learn_knowledge: int  # school Knowledge needed to learn a spell of this rank
    tab_knowledge: int  # best-school Knowledge needed to open this rank's Magic tab

    @property
    def knowledge(self) -> int:
        """The Knowledge the Library asks for: enough to learn the spell and to see it in the Magic screen."""
        return max(self.learn_knowledge, self.tab_knowledge)


NATIVE_RANKS = (
    NativeRank('elementary', 0, 10, 0),
    NativeRank('intermediate', 25, 40, 40),
    NativeRank('advanced', 100, 100, 120),
    NativeRank('saint', 250, 300, 250),
    NativeRank('king', 500, 600, 600),
    NativeRank('emperor', 1_000, 1_000, 1_200),
    NativeRank('god', 2_000, 2_000, 2_500),
)

# Not modelled: four races cannot use a rank above their cap (Beastfolk Dedorudian and Adorudian and Demon Ogre above Intermediate, Demon
# Superd above Advanced; `Race.Traits.magicRankCap`). A shop `lacks` condition would read as "already owned", so the Library only says so.
RACE_CAP_NOTE = 'Some races cannot use ranks above Intermediate or Advanced.'


TOUKI_ATTACHMENT = 'neoforge:attachments."mushoku_tensei:touki"'
SWORD_ATTACHMENT = 'neoforge:attachments."mushoku_tensei:sword"'
TOUKI_FIELDS = ('conditioning', 'discipline', 'proficiency', 'active')  # the numbers Mineshoku saves for Battle Aura


# The nine schools a player can study (Mineshoku's tenth, dragon magic, is special and locked).
NORMAL_SCHOOLS = ('water', 'fire', 'earth', 'wind', 'healing', 'detoxification', 'barrier', 'summoning', 'unique')


class MagicFacts:
    """Where Mineshoku keeps the numbers the shop and the quests read, as paths into the player's saved data."""

    @staticmethod
    def knowledge(school: str) -> str:
        """Knowledge needed to learn and use the rank."""
        return '%s.knowledge.%s' % (MAGIC_ATTACHMENT, school)

    @staticmethod
    def proficiency(school: str) -> str:
        """Path of a school's proficiency."""
        return '%s.proficiency.%s' % (MAGIC_ATTACHMENT, school)

    SPELLS = MAGIC_ATTACHMENT + '.spells'
    SKILLS = MAGIC_ATTACHMENT + '.skills'
    ORIGIN = ORIGIN_ATTACHMENT
    TECHNIQUES = SWORD_ATTACHMENT + '.techniques'

    @staticmethod
    def touki(field: str) -> str:
        """Path of a Battle Aura value."""
        return '%s.%s' % (TOUKI_ATTACHMENT, field)


class FactIds:
    """The names Equivalent Access config files give those paths (`facts`), and the way back from a name to its path."""

    SPELLS = 'spells'
    SKILLS = 'skills'
    ORIGIN = 'origin'
    TECHNIQUES = 'sword_techniques'

    @staticmethod
    def knowledge(school: str) -> str:
        """Knowledge needed to learn and use the rank."""
        return school + '_knowledge'

    @staticmethod
    def proficiency(school: str) -> str:
        """Path of a school's proficiency."""
        return school + '_proficiency'

    @staticmethod
    def touki(field: str) -> str:
        """Path of a Battle Aura value."""
        if field not in TOUKI_FIELDS:
            raise ValueError('Mineshoku saves no Battle Aura field %r' % field)
        return 'touki_' + field

    @classmethod
    def path(cls, fact_id: str) -> str:
        """The saved-data path a fact id names."""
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
        """The `facts` block for these ids."""
        return {fact_id: cls.path(fact_id) for fact_id in sorted(set(fact_ids))}
