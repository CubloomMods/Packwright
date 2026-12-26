from packwright.integrations.mushoku_tensei.constants import (
    MAGIC_ATTACHMENT,
    ORIGIN_ATTACHMENT,
    SWORD_ATTACHMENT,
    TOUKI_ATTACHMENT,
)


class MagicFacts:
    """Where Mineshoku keeps the numbers the shop and the quests read, as paths into the player's saved data."""

    @staticmethod
    def knowledge(school: str) -> str:
        """Where the player's knowledge of a school is saved."""
        return '%s.knowledge.%s' % (MAGIC_ATTACHMENT, school)

    @staticmethod
    def proficiency(school: str) -> str:
        """Where the player's practice in a school is saved."""
        return '%s.proficiency.%s' % (MAGIC_ATTACHMENT, school)

    SPELLS = MAGIC_ATTACHMENT + '.spells'
    SKILLS = MAGIC_ATTACHMENT + '.skills'
    ORIGIN = ORIGIN_ATTACHMENT
    TECHNIQUES = SWORD_ATTACHMENT + '.techniques'

    @staticmethod
    def touki(field: str) -> str:
        """Where one Battle Aura value is saved."""
        return '%s.%s' % (TOUKI_ATTACHMENT, field)
