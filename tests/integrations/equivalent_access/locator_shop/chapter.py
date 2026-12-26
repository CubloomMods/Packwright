from tests.features.quests.fake_chapter import M


class Chapter:
    def quests(self) -> object:
        reward = M.Compass('a:b')
        return [M.Quest('q', 'Q', 'i', 0, 0, rewards=[reward, reward])]
