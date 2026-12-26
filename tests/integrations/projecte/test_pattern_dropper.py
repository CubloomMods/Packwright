import unittest

from packwright.integrations.projecte.exploits import ExploitReport
from packwright.integrations.projecte.pattern_dropper import PatternDropper

PREFIX = '[00:08:40] [Server thread/WARN] [mo.pr.PECore/]: EMC Exploit: '
STYLE_A_REAL = (
    PREFIX
    + 'ingredients (0 + 1*minecraft:item: minecraft:stone + 2*minecraft:item: minecraft:string => 1*minecraft:item: mushoku_tensei:thing) cost 84 but output value is 300'
)
STYLE_B = (
    PREFIX
    + '"0 + 9*minecraft:item: a:nugget => 1*minecraft:item: a:ingot" ingredient cost: 252 value of result: 256 setValueFromConversion: 0 + 1*minecraft:item Tag: c:ingots'
)


class PatternDropperTests(unittest.TestCase):
    """Class PatternDropper behaves correctly"""

    def test_drops_only_patterned_outputs_and_reports_the_rest(self) -> None:
        sources = {'mushoku_tensei:thing': ['pattern'], 'a:ingot': ['explicit']}
        report = ExploitReport.from_log([STYLE_A_REAL, STYLE_B])
        dropper = PatternDropper(sources, already_dropped=['old:item'])
        new, unexplained = dropper.apply(report)
        self.assertEqual(new, ['mushoku_tensei:thing'])
        self.assertEqual(dropper.dropped, {'old:item', 'mushoku_tensei:thing'})
        self.assertEqual([e.outputs for e in unexplained], [('a:ingot',)])

    def test_applying_twice_drops_nothing_new(self) -> None:
        dropper = PatternDropper({'mushoku_tensei:thing': ['pattern']})
        report = ExploitReport.from_log([STYLE_A_REAL])
        dropper.apply(report)
        self.assertEqual(dropper.apply(report)[0], [])


if __name__ == '__main__':
    unittest.main()
