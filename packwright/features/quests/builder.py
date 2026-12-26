"""Validates a quest book and hands it to its writer."""

from collections.abc import Sequence
from typing import TYPE_CHECKING

from packwright.features.quests.quest_writer import QuestWriter
from packwright.features.quests.validate import QuestValidator

if TYPE_CHECKING:
    from packwright.features.quests.model import Chapter


class QuestBuilder:
    """Checks a quest book and then writes it for the quest mod."""

    def __init__(self, validator: QuestValidator, writer: QuestWriter) -> None:
        """`validator` collects the mistakes; `writer` produces the files."""
        self.validator = validator
        self.writer = writer

    def build(self, chapters: Sequence[Chapter]) -> None:
        """Write every chapter; problems are collected by the validator."""
        for chapter in chapters:
            self.validator.check_chapter(chapter, chapter.quests())
        self.writer.write(chapters)
