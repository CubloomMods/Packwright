import unittest

from packwright.integrations.ftbquests import snbt
from packwright.shared.ids import hid
from tests.features.quests.fixtures import FakeChapter, M, demo_quests


class TextHelpersTests(unittest.TestCase):
    """Class TextHelpers behaves correctly"""

    def test_q_escapes_quotes_and_backslashes(self) -> None:
        self.assertEqual(snbt.q('a"b\\c'), '"a\\"b\\\\c"')

    def test_item_snbt_omits_count_of_one(self) -> None:
        self.assertEqual(snbt.item_snbt('minecraft:stone'), '{id: "minecraft:stone"}')
        self.assertEqual(snbt.item_snbt('minecraft:stone', 3), '{id: "minecraft:stone", count: 3}')

    def test_ids_are_deterministic_16_hex_with_top_bit_clear(self) -> None:
        self.assertEqual(hid('quest:a:b'), hid('quest:a:b'))
        for n in range(3000):
            value = hid('seed%d' % n)
            self.assertRegex(value, r'^[0-9A-F]{16}$')
            self.assertLess(int(value, 16), 2**63, 'FTB Quests cannot target ids with the top bit set from a command')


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
        text = snbt.reward_snbt(M.Teach('mushoku_tensei:water_ball', 'Learn Water Ball'), 'R')
        self.assertIn('type: "command"', text)
        self.assertIn('command: "/execute as {p} run mushoku spell give mushoku_tensei:water_ball"', text)
        self.assertIn('permission_level: 4', text)
        self.assertIn('title: "Learn Water Ball"', text)
        self.assertNotIn('title', snbt.reward_snbt(M.Teach('a:b'), 'R'))

    def test_map_bounds_centre_and_padding(self) -> None:
        bounds = snbt.MapBounds.around(demo_quests())
        self.assertEqual((bounds.cx, bounds.cy), (2.0, 1.0))
        self.assertEqual((bounds.width, bounds.height), (4 + snbt.BACKGROUND_PADDING, 2 + snbt.BACKGROUND_PADDING))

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


class TypedSnbtTests(unittest.TestCase):
    """Class TypedSnbt behaves correctly"""

    def test_each_task_type_is_written_with_its_ftb_type(self) -> None:
        tasks = {
            'checkmark': M.Check(),
            'custom': M.Custom(),
            'advancement': M.Advancement('a:b'),
            'structure': M.Structure('a:b'),
            'biome': M.Biome('a:b'),
            'dimension': M.Dimension('a:b'),
        }
        for kind, task in tasks.items():
            self.assertIn('type: "%s"' % kind, snbt.task_snbt(task, 'T'), kind)

    def test_each_mod_reward_is_written_as_an_item_with_its_component(self) -> None:
        rewards = [
            (M.Voucher(500), '"equivalent_access:emc": 500L'),
            (M.Scroll('s'), '"equivalent_access:set": "s"'),
            (M.Deed('g'), '"equivalent_access:generator": "g"'),
            (M.Compass('a:b'), '"equivalent_access:locate": "a:b"'),
            (M.Sigil('a:b'), '"equivalent_access:summon": "a:b"'),
        ]
        for reward, component in rewards:
            self.assertIn(component, snbt.reward_snbt(reward, 'R'))

    def test_an_unknown_task_or_reward_raises(self) -> None:
        with self.assertRaises(NotImplementedError):
            snbt.task_snbt(object(), 'T')
        with self.assertRaises(NotImplementedError):
            snbt.reward_snbt(object(), 'R')
