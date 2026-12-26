"""A made-up quest book and registry."""

from types import SimpleNamespace

from packwright.features.quests import model as M
from packwright.shared.registry import Registry

GENERATORS = (SimpleNamespace(id='workshop'),)
OWN_ITEMS = frozenset({'equivalent_access:surveyor_compass'})


def small_registry() -> object:
    return Registry(
        items=frozenset({'minecraft:stone', 'minecraft:book', 'ftbquests:book'}),
        structures=frozenset({'mushoku_tensei:labyrinth_e'}),
        entities=frozenset({'mushoku_tensei:goblin'}),
        stats=frozenset({'minecraft:jump'}),
        extra_items=OWN_ITEMS,
    )


class FakeChapter:
    key, title, icon, shape, accent, group = 'demo', 'A "Demo" Chapter', 'minecraft:book', 'circle', (1, 2, 3), 'emc'

    def milestones(self) -> object:
        return [('demo_income', 'income', 500, 'last', 'Well done.')]

    def detections(self) -> object:
        return []

    def quests(self) -> object:
        return demo_quests()


def demo_quests() -> object:
    return [
        M.Quest('first', 'First', 'minecraft:stone', 0, 0, tasks=[M.Check()], desc=['Say "hi"\\there']),
        M.Quest(
            'middle',
            'Middle',
            'minecraft:stone',
            2,
            1,
            deps=['first'],
            tasks=[M.Item('minecraft:stone', 4, crafted=True)],
            rewards=[M.Voucher(500)],
        ),
        M.Quest(
            'last',
            'Last',
            'minecraft:book',
            4,
            2,
            deps=['middle'],
            tasks=[M.Kill('mushoku_tensei:goblin', 3)],
            rewards=[M.Give('minecraft:stone', 2)],
            subtitle='The end',
        ),
    ]
