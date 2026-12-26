from packwright.integrations.equivalent_access.rewards import Compass
from tests.features.quests.fake_chapter import M


class Chapter:
    """A chapter that hands out the same compass twice."""

    def quests(self) -> object:
        """The single quest with both rewards."""
        reward = Compass('a:b')
        return [M.Quest('q', 'Q', 'i', 0, 0, rewards=[reward, reward])]
