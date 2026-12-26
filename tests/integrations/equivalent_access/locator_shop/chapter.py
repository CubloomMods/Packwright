from tests.features.quests.fake_chapter import M


class Chapter:
    """A chapter that hands out the same compass twice."""

    def quests(self) -> object:
        """The single quest with both rewards."""
        reward = M.Compass('a:b')
        return [M.Quest('q', 'Q', 'i', 0, 0, rewards=[reward, reward])]
