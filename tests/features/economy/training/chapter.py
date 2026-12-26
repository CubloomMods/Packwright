from tests.features.quests.fake_chapter import M


class Chapter:
    def quests(self) -> object:
        return [M.Quest('q', 'Q', 'minecraft:stone', 0, 0, tasks=[M.Kill('m:wolf')], rewards=[M.Voucher(900)])]
