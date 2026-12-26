from dataclasses import dataclass


@dataclass(frozen=True)
class EmcMilestone:
    """Holding `emc` grants a knowledge set and completes a quest."""

    id: str
    emc: int
    knowledge_set: str
    chapter: str
    quest: str
    message: str
