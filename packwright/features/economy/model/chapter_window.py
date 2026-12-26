from dataclasses import dataclass


@dataclass(frozen=True)
class ChapterWindow:
    """When a chapter's quests are done, in hours of play: from `start` over `duration`. An estimate of overlapping progress, not a rule."""

    start: float  # hour of play at which the chapter is expected to start
    duration: float  # hours the chapter is expected to take
