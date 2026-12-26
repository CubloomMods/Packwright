import unittest

from packwright.integrations.mushoku_tensei.dump_loot import parse_table


class LootDumpTests(unittest.TestCase):
    """Class LootDump behaves correctly"""

    ENTRY = {'type': 'minecraft:item', 'name': 'a:fang'}

    def test_a_pool_without_conditions_has_only_rolls_and_entries(self) -> None:
        pool = parse_table({'pools': [{'rolls': 1, 'entries': [self.ENTRY]}]})[0]
        self.assertEqual(set(pool), {'rolls', 'entries'})

    def test_a_conditional_pool_keeps_its_chance_and_player_kill(self) -> None:
        conditions = [
            {'condition': 'minecraft:killed_by_player'},
            {'condition': 'minecraft:random_chance', 'chance': 0.35},
        ]
        pool = parse_table({'pools': [{'entries': [self.ENTRY], 'conditions': conditions}]})[0]
        self.assertEqual((pool['chance'], pool['player_only']), (0.35, True))

    def test_an_unknown_condition_stops_the_dump(self) -> None:
        with self.assertRaises(ValueError):
            parse_table({'pools': [{'entries': [self.ENTRY], 'conditions': [{'condition': 'minecraft:inverted'}]}]})


if __name__ == '__main__':
    unittest.main()
