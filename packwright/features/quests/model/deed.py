from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward


@dataclass
class Deed(Reward):
    """Give a deed for one free generator."""

    generator: str  # id from config/equivalent_access/generators.json
