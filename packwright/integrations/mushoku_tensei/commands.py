"""Mineshoku's commands. `%player%` is filled in by the mod that runs the command."""


def give_spell(spell: str) -> str:
    """The Mineshoku command that teaches a spell."""
    return 'mineshoku magic spell give %s' % spell


def set_knowledge(school: str, knowledge: str | None) -> str:
    """The Mineshoku command that sets how much the player knows about a school of magic."""
    return 'mineshoku magic knowledge %s set %s' % (school, knowledge)
