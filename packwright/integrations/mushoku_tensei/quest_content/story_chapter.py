"""Turns a chapter's quests into a chapter of the quest book."""

from typing import override

from packwright.features.quests import model
from packwright.features.quests.model import Chapter, Quest
from packwright.integrations.ftbquests.boost import Boost
from packwright.integrations.ftbquests.boost_style import BoostStyle
from packwright.integrations.mushoku_tensei.quest_content import checks
from packwright.integrations.mushoku_tensei.quest_content.entry import Entry


class StoryChapter(Chapter):
    """One part of a story, its quests in a winding row."""

    def __init__(
        self,
        key: str,
        title: str,
        icon: str,
        entries: tuple[Entry, ...],
        group: str,
        chained: bool,
        style: BoostStyle,
        per_row: int,
        gap: float,
    ) -> None:
        """`chained` quests open one after another, the others are all open. `per_row` and `gap` lay out the map."""
        self.key, self.title, self.icon, self.group = key, title, icon, group
        self.entries = entries
        self.chained = chained
        self.style = style
        self.per_row = per_row
        self.gap = gap

    @override
    def quests(self) -> list[Quest]:
        quests = []
        for number, entry in enumerate(self.entries):
            row, column = divmod(number, self.per_row)
            if row % 2:
                column = self.per_row - 1 - column
            before = [self.entries[number - 1].key] if self.chained and number else []
            rewards: list[model.Reward] = [model.Give(gift) for gift in entry.gifts]
            rewards += [Boost(kind, amount, self.style) for kind, amount in entry.boosts]
            quests.append(
                Quest(
                    entry.key,
                    entry.title,
                    entry.icon,
                    column * self.gap,
                    row * self.gap,
                    before,
                    [checks.task(entry.check)],
                    [entry.why, entry.how],
                    rewards,
                )
            )
        return quests
