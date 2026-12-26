from dataclasses import dataclass

from packwright.features.quests.model.reward import Reward


@dataclass
class Teach(Reward):
    """Teaches a Mineshoku spell directly (no tome item), through an FTB Quests command reward run as the player."""

    spell: str  # e.g. mushoku_tensei:water_ball
    title: str = ''  # words shown for the reward, or empty
