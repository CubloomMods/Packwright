from dataclasses import dataclass


@dataclass(frozen=True)
class EmcMilestone:
    """Holding `emc` grants a knowledge set and completes a quest."""

    id: str  # name of the milestone in the config files
    emc: int  # EMC the player must hold
    knowledge_set: str  # set of items the player learns
    chapter: str  # chapter of the quest it completes
    quest: str  # key of the quest it completes
    message: str  # chat line shown when reached
