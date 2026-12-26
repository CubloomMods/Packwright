"""The files of an FTB Quests book, with a painted background for each chapter."""

from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

from packwright.features.quests import art
from packwright.integrations.ftbquests import snbt

if TYPE_CHECKING:
    from packwright.features.quests.model import Chapter


def write_text(path: Path, text: str) -> None:
    """Writes a generated file, creating folders, with the same line endings on every system."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8', newline='\n')


class FtbQuestsWriter:
    """Writes a quest book in FTB Quests' files, with a painted background for each chapter."""

    def __init__(self, quest_dir: Path, art_dir: Path, group_titles: dict[str, str]) -> None:
        """Where quest files and background images go, and the sidebar headings."""
        self.quest_dir = quest_dir
        self.art_dir = art_dir
        self.group_titles = group_titles

    def write(self, chapters: Sequence[Chapter]) -> None:
        """Replace the book; chapters that no longer exist are removed."""
        art.clear_stale(self.art_dir)
        chapter_dir = self.quest_dir / 'chapters'
        for stale in chapter_dir.glob('*') if chapter_dir.is_dir() else []:
            stale.unlink()
        for index, chapter in enumerate(chapters):
            quests = chapter.quests()
            bounds = snbt.MapBounds.around(quests)
            art.paint(chapter.key, bounds.width, bounds.height, chapter.accent, self.art_dir)
            write_text(chapter_dir / (chapter.key + '.snbt'), snbt.chapter_snbt(index, chapter, quests))
        write_text(self.quest_dir / 'data.snbt', snbt.data_snbt())
        groups = snbt.chapter_groups_snbt({c.group for c in chapters}, self.group_titles)
        write_text(self.quest_dir / 'chapter_groups.snbt', groups)
