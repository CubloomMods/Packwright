import unittest

from packwright.features.landmarks.model import BlockState, Template, TemplateEntity
from packwright.features.landmarks.recipe.margin_step import MarginStep


class MarginStepTests(unittest.TestCase):
    """Class MarginStep behaves correctly"""

    def test_apply_widens_moves_and_fills(self) -> None:
        template = Template((1, 2, 1))
        template.put((0, 1, 0), BlockState('minecraft:bricks'))
        template.entities.append(TemplateEntity((0.5, 1.5, 0.5), (0, 1, 0), {'TileX': (3, 0), 'TileZ': (3, 0)}))
        MarginStep(2, BlockState('minecraft:gravel')).apply(template)
        self.assertEqual(template.size, (5, 2, 5))
        self.assertEqual(template.block((2, 1, 2)).name, 'minecraft:bricks')
        self.assertEqual(template.block((2, 0, 2)).name, 'minecraft:gravel')
        self.assertEqual(template.block((0, 1, 4)).name, 'minecraft:air')
        entity = template.entities[0]
        self.assertEqual((entity.position, entity.block), ((2.5, 1.5, 2.5), (2, 1, 2)))
        self.assertEqual((entity.data['TileX'], entity.data['TileZ']), ((3, 2), (3, 2)))


if __name__ == '__main__':
    unittest.main()
