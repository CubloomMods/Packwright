import unittest

from packwright.core.content_error import ContentError
from packwright.integrations.mushoku_tensei.economy_content.story_list import stories


class StoryListTests(unittest.TestCase):
    """Class StoryList behaves correctly"""

    def test_a_story_draws_the_scene_of_its_id(self) -> None:
        content = {
            'scenes': 'pack',
            'tiers': [[10, 25, 240]],
            'stories': [{'id': 'farm', 'name': 'Farm', 'icon': 'm:i', 'cost': 5, 'income': 1}],
        }
        story = stories(content)[0]
        self.assertEqual((story.scene, story.tiers), ('pack:farm', ((10, 25, 240),)))

    def test_a_missing_part_of_the_content_is_refused(self) -> None:
        with self.assertRaises(ContentError):
            stories({'stories': []})


if __name__ == '__main__':
    unittest.main()
