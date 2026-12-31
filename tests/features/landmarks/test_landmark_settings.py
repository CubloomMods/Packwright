import unittest

from packwright.core.errors import ConfigError
from packwright.features.landmarks.landmark_settings import LandmarkSettings


class LandmarkSettingsTests(unittest.TestCase):
    """Class LandmarkSettings behaves correctly"""

    def test_parse_fills_the_optional_lists(self) -> None:
        settings = LandmarkSettings.parse({'places': 'p', 'monsterRadius': 48, 'margin': 2})
        self.assertEqual((settings.replaceable, settings.released, settings.mentions), ((), (), ()))

    def test_parse_rejects_missing_and_unknown_keys(self) -> None:
        for data in ({}, {'places': 'p', 'monsterRadius': 1, 'margin': 1, 'colour': 2}):
            with self.assertRaises(ConfigError):
                LandmarkSettings.parse(data)

    def test_parse_rejects_a_text_where_a_list_belongs(self) -> None:
        with self.assertRaises(ConfigError):
            LandmarkSettings.parse({'places': 'p', 'monsterRadius': 1, 'margin': 1, 'released': 'inn'})

    def test_parse_rejects_values_of_the_wrong_kind(self) -> None:
        good = {'places': 'p', 'monsterRadius': 48, 'margin': 2}
        changes = (
            {'places': ''},
            {'places': 5},
            {'monsterRadius': '48'},
            {'monsterRadius': -1},
            {'margin': -2},
            {'margin': 2.0},
            {'margin': True},
            {'replaceable': [1]},
            {'mentions': 'docs'},
            {'places': '   '},
            {'monsterRadius': True},
            {'released': ['inn', 2]},
            {'mentions': None},
        )
        for change in changes:
            with self.subTest(change=change), self.assertRaises(ConfigError):
                LandmarkSettings.parse(good | change)
        for data in ([], 'places', None):
            with self.subTest(data=data), self.assertRaises(ConfigError):
                LandmarkSettings.parse(data)

    def test_parse_accepts_zero_for_the_numbers(self) -> None:
        settings = LandmarkSettings.parse({'places': 'p', 'monsterRadius': 0, 'margin': 0})
        self.assertEqual((settings.monster_radius, settings.margin), (0, 0))

    def test_parse_keeps_the_given_lists_in_order(self) -> None:
        data = {'places': 'p', 'monsterRadius': 1, 'margin': 1, 'released': ['inn', 'mill'], 'mentions': ['docs']}
        settings = LandmarkSettings.parse(data)
        self.assertEqual((settings.released, settings.mentions), (('inn', 'mill'), ('docs',)))


if __name__ == '__main__':
    unittest.main()
