import unittest

from packwright.integrations.ftbquests.boost import Boost
from packwright.integrations.ftbquests.boost_style import BoostStyle
from packwright.integrations.ftbquests.snbt import reward_snbt

STYLE = BoostStyle('pack_boost', 'x:', {'practice': 'practice', 'cast_speed': 'Cast speed'}, ('cast_speed',))


class BoostTests(unittest.TestCase):
    """Class Boost behaves correctly"""

    def test_the_words_name_what_is_raised(self) -> None:
        self.assertEqual(Boost('practice.water', 20, STYLE).title(), 'Water practice +20')
        self.assertEqual(Boost('cast_speed', 0.05, STYLE).title(), 'Cast speed +5%')

    def test_the_tag_carries_kind_and_amount(self) -> None:
        self.assertEqual(Boost('practice.water', 20, STYLE).tag(), 'pack_boost:practice.water:20')

    def test_the_player_sees_words_and_no_command(self) -> None:
        written = reward_snbt(Boost('cast_speed', 0.5, STYLE), 'A')
        self.assertIn('type: "custom", title: "Cast speed +50%"', written)
        self.assertNotIn('command', written)

    def test_a_kind_without_words_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            Boost('luck', 1, STYLE)


if __name__ == '__main__':
    unittest.main()
