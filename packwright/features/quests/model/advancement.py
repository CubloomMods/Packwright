from dataclasses import dataclass

from packwright.features.quests.model.task import Task


@dataclass
class Advancement(Task):
    """Done when the player earns a Minecraft advancement."""

    advancement: str  # id of the Minecraft advancement
