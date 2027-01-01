"""A pack's rewards: a teacher's gifts for magic learned, knowledge for money saved, and the watched quests."""

from collections.abc import Mapping, Sequence

from packwright.core.content_error import ContentError
from packwright.integrations.equivalent_access import conditions
from packwright.integrations.equivalent_access.reward import Reward
from packwright.integrations.equivalent_access.rewards_file import rewards_file
from packwright.integrations.mushoku_tensei.native_rules import FactIds
from packwright.integrations.mushoku_tensei.quest_content.story_book import StoryBook


def rewards(content: Mapping, spells: Sequence[Mapping], book: StoryBook | None) -> dict[str, object]:
    """The rewards file of `rewards.json`. `spells` are those the pack teaches; `book` adds its watched quests.

    A gift is for the first spell of its rank, or for any first spell when its rank is ''.
    """
    try:
        gifts = tuple(
            Reward(
                gift['id'],
                gift['message'],
                requires=[
                    conditions.knows(
                        FactIds.SPELLS, [spell['id'] for spell in spells if gift['rank'] in ('', spell['rank'])]
                    )
                ],
                commands=[f'give %player% {gift["item"]}'],
            )
            for gift in content['gifts']
        )
        saved = tuple(
            Reward(entry['id'], entry['message'], coins=entry['coins'], knowledge=entry['knowledge'])
            for entry in content['savings']
        )
    except KeyError as error:
        raise ContentError(f'rewards.json lacks {error}') from error
    facts = FactIds.declare([FactIds.SPELLS])
    watched: tuple[Reward, ...] = ()
    tasks: dict[str, str] = {}
    if book:
        facts |= book.watched_facts()
        watched, tasks = book.watched_rewards(), book.watched_tasks()
    written = rewards_file(gifts + saved + watched, facts)
    entries = written['rewards']
    assert isinstance(entries, list)
    for entry in entries:
        # Ties a reward to the quest task it fills.
        if entry['id'] in tasks:
            entry['task'] = tasks[entry['id']]
    return written
