"""Mineshoku's commands. `%player%` is filled in by the mod that runs the command."""

PLAYER = 'execute as %player% run '


def give_spell(spell: str) -> str:
    """Teach a spell."""
    return 'mushoku spell give %s' % spell


def set_knowledge(school: str, knowledge: str | None) -> str:
    """Set a school's Knowledge."""
    return 'mushoku knowledge %s set %s' % (school, knowledge)
