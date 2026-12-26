from tests.features.quests.fake_chapter import FakeChapter


class Chapter(FakeChapter):
    def __init__(self, key: str, quests: list) -> None:
        self.key, self._quests = key, quests

    def quests(self) -> object:
        return self._quests
