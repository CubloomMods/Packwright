import unittest

from packwright.integrations.mushoku_tensei.dump_ranks import parse


class RankDumpTests(unittest.TestCase):
    """Class RankDump behaves correctly"""

    SAMPLE = """
       0: ldc           #252                // String mushoku_tensei
       4: ldc_w         #264                // String GOBLIN
       8: ldc_w         #265                // String goblin
      11: getstatic     #269                // Field com/finndoesminecraft/mushokutensei/monster/MonsterKind$Shape.BIPED:Lx;
      14: getstatic     #270                // Field com/finndoesminecraft/mushokutensei/guild/GuildRank.E:Lx;
      17: getstatic     #271                // Field com/finndoesminecraft/mushokutensei/guild/GuildRank.D:Lx;
      40: putstatic     #300                // Field GOBLIN:Lx;
    """

    def test_a_constructor_call_is_read(self) -> None:
        self.assertEqual(parse(self.SAMPLE), {'mushoku_tensei:goblin': {'min': 'E', 'max': 'D', 'shape': 'BIPED'}})

    def test_an_entry_with_fewer_than_two_ranks_is_not_listed(self) -> None:
        self.assertEqual(
            parse(
                self.SAMPLE.replace(
                    '      17: getstatic     #271                // Field com/finndoesminecraft/mushokutensei/guild/GuildRank.D:Lx;\n',
                    '',
                )
            ),
            {},
        )


if __name__ == '__main__':
    unittest.main()
