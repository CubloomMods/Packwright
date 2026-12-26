from packwright.core.constants.mushoku_tensei import (
    MAGIC_ATTACHMENT,
    ORIGIN_ATTACHMENT,
    SWORD_ATTACHMENT,
    TOUKI_ATTACHMENT,
)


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
