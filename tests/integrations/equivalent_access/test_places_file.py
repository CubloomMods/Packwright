"""Tests for the Equivalent Access compass file."""

import unittest
from dataclasses import replace

from packwright.integrations.equivalent_access.compass_place import CompassPlace
from packwright.integrations.equivalent_access.places_file import places_file

BY_STRUCTURE = CompassPlace('a:cave', 10, 'Cave', 'dungeons', 'Dark.', 2, structures=('a:cave',))


class PlacesFileTests(unittest.TestCase):
    """Class PlacesFile behaves correctly"""

    def test_a_place_is_found_by_its_structures(self) -> None:
        """The entry carries the structures and no command."""
        entry = places_file((BY_STRUCTURE,))['places'][0]  # type: ignore[index]
        self.assertEqual(entry['structures'], ['a:cave'])
        self.assertNotIn('command', entry)
        self.assertEqual(entry['dimensions'], ['minecraft:overworld'])

    def test_a_place_is_found_by_a_command(self) -> None:
        """The entry carries the command and its storage, and no structures."""
        place = replace(BY_STRUCTURE, structures=(), command='find x', result='a:found')
        entry = places_file((place,))['places'][0]  # type: ignore[index]
        self.assertEqual((entry['command'], entry['result']), ('find x', 'a:found'))
        self.assertNotIn('structures', entry)

    def test_the_limits_themselves_are_accepted(self) -> None:
        """Six faces and items, both ends of the danger marks and a free compass are allowed."""
        six = tuple('a:%d' % i for i in range(6))
        places = (
            replace(BY_STRUCTURE, residents=six, loot=six, danger=5, price=0),
            replace(BY_STRUCTURE, id='a:safe', danger=0),
        )
        self.assertEqual(len(places_file(places)['places']), 2)  # type: ignore[arg-type]

    def test_mistakes_are_refused(self) -> None:
        """Repeats, no way to find it, and more than the page shows all raise."""
        seven = tuple('a:%d' % i for i in range(7))
        for bad in (
            (BY_STRUCTURE, BY_STRUCTURE),
            (replace(BY_STRUCTURE, structures=()),),
            (replace(BY_STRUCTURE, command='find', result='a:found'),),
            (replace(BY_STRUCTURE, structures=(), command='find'),),
            (replace(BY_STRUCTURE, residents=seven),),
            (replace(BY_STRUCTURE, loot=seven),),
            (replace(BY_STRUCTURE, danger=6),),
            (replace(BY_STRUCTURE, danger=-1),),
            (replace(BY_STRUCTURE, price=-1),),
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                places_file(bad)


if __name__ == '__main__':
    unittest.main()
