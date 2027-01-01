"""The creatures a pack lets a player summon, and what hunting more of them pays."""

from collections.abc import Mapping

from packwright.core.content_error import ContentError
from packwright.integrations.equivalent_access.bestiary_creature import BestiaryCreature
from packwright.integrations.equivalent_access.kill_milestone import KillMilestone


def creatures(content: Mapping) -> tuple[BestiaryCreature, ...]:
    """Every creature of `bestiary.json`, with the milestones of its group."""
    try:
        return tuple(
            BestiaryCreature(
                name,
                tuple(KillMilestone(m['name'], m['kills'], m['coins']) for m in group['milestones']),
                group['boss'],
            )
            for group in content['groups']
            for name in group['creatures']
        )
    except KeyError as error:
        raise ContentError(f'bestiary.json lacks {error}') from error
