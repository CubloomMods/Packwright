"""A pack's Chronicle stories."""

from collections.abc import Mapping

from packwright.core.content_error import ContentError
from packwright.integrations.equivalent_access.story import Story


def stories(content: Mapping) -> tuple[Story, ...]:
    """Every story of `chronicle.json`. Each draws the scene of its own id."""
    try:
        tiers = tuple((at, percent, cap) for at, percent, cap in content['tiers'])
        return tuple(
            Story(
                story['id'],
                story['name'],
                story['icon'],
                story['cost'],
                story['income'],
                f'{content["scenes"]}:{story["id"]}',
                tiers=tiers,
            )
            for story in content['stories']
        )
    except KeyError as error:
        raise ContentError(f'chronicle.json lacks {error}') from error
