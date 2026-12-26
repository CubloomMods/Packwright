import unittest

from packwright.core.constants.quests import BACKGROUND_PADDING
from packwright.integrations.ftbquests import snbt
from packwright.integrations.mushoku_tensei.teach import Teach
from tests.features.quests.fake_chapter import FakeChapter, M, demo_quests


class SerialisationTests(unittest.TestCase):
    """Class Serialisation behaves correctly"""

    def test_task_serialisation(self) -> None:
        self.assertIn('only_from_crafting: true', snbt.task_snbt(M.Item('minecraft:stone', 1, crafted=True), 'T'))
        self.assertNotIn('only_from_crafting', snbt.task_snbt(M.Item('minecraft:stone'), 'T'))
        self.assertIn('count: 4L', snbt.task_snbt(M.Item('minecraft:stone', 4), 'T'))
        self.assertIn('value: 3L', snbt.task_snbt(M.Kill('e:x', 3), 'T'))

    def test_interaction_and_stat_tasks_use_ftb_field_names(self) -> None:
        self.assertEqual(
            snbt.task_snbt(M.Interact('lootr:lootr_chest'), 'T'),
            '{id: "T", type: "interaction", interaction_type: "block", to_interact: "lootr:lootr_chest"}',
        )
        self.assertIn('interaction_type: "entity_type"', snbt.task_snbt(M.Interact('a:b', kind='entity_type'), 'T'))
        self.assertEqual(
            snbt.task_snbt(M.Stat('minecraft:interact_with_furnace'), 'T'),
            '{id: "T", type: "stat", stat: "minecraft:interact_with_furnace", value: 1}',
        )

    def test_teach_reward_is_an_ftb_command_reward_run_as_the_player(self) -> None:
        text = snbt.reward_snbt(Teach('mushoku_tensei:water_ball', 'Learn Water Ball'), 'R')
        self.assertIn('type: "command"', text)
        self.assertIn('command: "/execute as {p} run mineshoku magic spell give mushoku_tensei:water_ball"', text)
        self.assertIn('permission_level: 4', text)
        self.assertIn('title: "Learn Water Ball"', text)
        self.assertNotIn('title', snbt.reward_snbt(Teach('a:b'), 'R'))

    def test_map_bounds_centre_and_padding(self) -> None:
        bounds = snbt.MapBounds.around(demo_quests())
        self.assertEqual((bounds.cx, bounds.cy), (2.0, 1.0))
        self.assertEqual((bounds.width, bounds.height), (4 + BACKGROUND_PADDING, 2 + BACKGROUND_PADDING))

    def test_chapter_text_contents(self) -> None:
        text = snbt.chapter_snbt(3, FakeChapter(), demo_quests())
        self.assertIn('order_index: 3', text)
        self.assertIn('title: "A \\"Demo\\" Chapter"', text)
        self.assertIn('subtitle: "The end"', text)
        self.assertIn('description: ["Say \\"hi\\"\\\\there"]', text)
        self.assertEqual(text.count('size: 1.4d'), 2, 'only the first and last quest are drawn large')
        self.assertIn('dependencies: ["%s"]' % snbt.quest_id('demo', 'first'), text)
        self.assertTrue(text.endswith('}\n'))

    def test_groups_file_lists_only_used_groups(self) -> None:
        text = snbt.chapter_groups_snbt({'', 'emc'}, {'emc': 'Equivalent Exchange', 'world': 'Home and World'})
        self.assertIn('Equivalent Exchange', text)
        self.assertNotIn('Home and World', text)
