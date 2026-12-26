from tests.features.quests.fake_chapter import M


class Chapter:
    """A made-up chapter with one paid kill quest."""

    def quests(self) -> object:
        """The single quest: kill a wolf for a voucher."""
        return [M.Quest('q', 'Q', 'minecraft:stone', 0, 0, tasks=[M.Kill('m:wolf')], rewards=[M.Voucher(900)])]
