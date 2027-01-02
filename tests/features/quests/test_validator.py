import unittest

from packwright.features.quests.validate import Problems, QuestValidator
from packwright.integrations.equivalent_access.equivalent_access_reward_check import EquivalentAccessRewardCheck
from packwright.integrations.equivalent_access.rewards import Compass, Keepsake, Sigil
from packwright.integrations.mushoku_tensei.spell_reward_check import SpellRewardCheck
from packwright.integrations.mushoku_tensei.teach import Teach
from tests.features.quests.fake_chapter import GENERATORS, FakeChapter, M, small_registry


def validate(quests: list, chapter: object = None, starting: frozenset = frozenset({'ftbquests:book'})) -> object:
    """The mistakes found in these quests."""
    chapter = chapter or FakeChapter()
    problems = Problems()
    registry = small_registry()
    checks = [EquivalentAccessRewardCheck(registry, GENERATORS, ['goblin'])]
    QuestValidator(registry, problems, starting_items=starting, reward_checks=checks).check_chapter(chapter, quests)
    return list(problems)


def quest(**kw: object) -> object:
    """A valid quest, with any field replaced by the test."""
    base = dict(key='q', title='Q', icon='minecraft:stone', x=0, y=0)
    base.update(kw)
    return M.Quest(**base)


class ValidatorTests(unittest.TestCase):
    """Class Validator behaves correctly"""

    def test_clean_quest_has_no_problems(self) -> None:
        self.assertEqual(
            validate([quest(tasks=[M.Kill('mushoku_tensei:goblin')], rewards=[M.Give('minecraft:stone')])]), []
        )

    def test_unknown_items_are_located(self) -> None:
        found = validate(
            [quest(icon='x:icon', tasks=[M.Item('x:task')], rewards=[M.Give('x:reward'), M.GiveStack('x:stack', {})])]
        )
        self.assertEqual(len(found), 4)
        self.assertTrue(all(line.startswith('demo/q: unknown item') for line in found))

    def test_own_addon_items_are_not_flagged(self) -> None:
        self.assertEqual(validate([quest(icon='equivalent_access:surveyor_compass')]), [])

    def test_unknown_dependency(self) -> None:
        self.assertEqual(validate([quest(deps=['ghost'])]), ['demo/q: unknown dependency ghost'])

    def test_unknown_world_references(self) -> None:
        found = validate([quest(tasks=[M.Kill('a:b'), M.Structure('a:c'), M.Dimension('a:d')])])
        self.assertEqual(len(found), 3)

    def test_sigil_must_be_summonable(self) -> None:
        self.assertEqual(validate([quest(rewards=[Sigil('mushoku_tensei:goblin')])]), [])
        self.assertEqual(len(validate([quest(rewards=[Sigil('mushoku_tensei:orsted')])])), 1)

    def test_keepsake_must_name_a_real_generator(self) -> None:
        self.assertEqual(validate([quest(rewards=[Keepsake('workshop')])]), [])
        self.assertEqual(len(validate([quest(rewards=[Keepsake('nonsense')])])), 1)

    def test_compass_target_structure_or_tag(self) -> None:
        self.assertEqual(
            validate([quest(rewards=[Compass('mushoku_tensei:labyrinth_e'), Compass('#minecraft:village')])]), []
        )
        self.assertEqual(len(validate([quest(rewards=[Compass('mushoku_tensei:nowhere')])])), 1)

    def test_interactions_and_stats_must_exist(self) -> None:
        self.assertEqual(
            validate(
                [quest(tasks=[M.Interact('minecraft:stone'), M.Interact('mushoku_tensei:goblin', kind='entity_type')])]
            ),
            [],
        )
        self.assertEqual(len(validate([quest(tasks=[M.Interact('x:nothing')])])), 1)
        self.assertEqual(len(validate([quest(tasks=[M.Interact('x:nothing', kind='entity_type')])])), 1)
        self.assertEqual(len(validate([quest(tasks=[M.Interact('minecraft:stone', kind='sky')])])), 1)
        self.assertEqual(len(validate([quest(tasks=[M.Stat('minecraft:not_a_stat')])])), 1)
        self.assertEqual(validate([quest(tasks=[M.Stat('minecraft:jump')])]), [])

    def test_a_stat_quest_may_not_depend_on_a_manual_quest(self) -> None:
        manual = quest(key='manual')
        stat_after_manual = quest(key='stat', deps=['manual'], tasks=[M.Custom()])
        found = validate([manual, stat_after_manual])
        self.assertEqual(len(found), 1)
        self.assertIn('manual quest manual', found[0])

    def test_a_stat_quest_may_depend_on_a_quest_that_completes_by_a_real_action(self) -> None:
        crafted = quest(key='crafted', tasks=[M.Item('minecraft:stone', 1, crafted=True)])
        killed = quest(key='killed', tasks=[M.Kill('mushoku_tensei:goblin')])
        stat = quest(key='stat', deps=['crafted', 'killed'], tasks=[M.Custom()])
        self.assertEqual(validate([crafted, killed, stat]), [])

    def test_a_stat_quest_may_depend_on_other_stat_quests_and_manual_ones_may_depend_on_it(self) -> None:
        first = quest(key='first', tasks=[M.Custom()])
        second = quest(key='second', deps=['first'], tasks=[M.Custom()])
        after = quest(key='after', deps=['second'])
        self.assertEqual(validate([first, second, after]), [])

    def test_a_temporary_item_is_neither_a_task_nor_a_reward(self) -> None:
        problems = Problems()
        QuestValidator(small_registry(), problems, temporary_items=frozenset({'minecraft:stone'})).check_chapter(
            FakeChapter(), [quest(tasks=[M.Item('minecraft:stone')], rewards=[M.Give('minecraft:stone')])]
        )
        found = list(problems)
        self.assertEqual(len(found), 2)
        self.assertTrue(all('is temporary' in line for line in found))

    def test_teach_rewards_must_name_a_real_spell(self) -> None:
        problems = Problems()
        v = QuestValidator(
            small_registry(), problems, reward_checks=[SpellRewardCheck(frozenset({'mushoku_tensei:water_ball'}))]
        )
        v.check_chapter(FakeChapter(), [quest(rewards=[Teach('mushoku_tensei:water_ball')])])
        self.assertEqual(list(problems), [])
        v.check_chapter(FakeChapter(), [quest(rewards=[Teach('mushoku_tensei:nonsense')])])
        self.assertEqual(len(list(problems)), 1)

    def test_teach_is_not_checked_when_no_spell_list_is_given(self) -> None:
        self.assertEqual(validate([quest(rewards=[Teach('mushoku_tensei:anything')])]), [])

    def test_items_owned_at_login_must_be_crafted(self) -> None:
        self.assertEqual(len(validate([quest(tasks=[M.Item('ftbquests:book')])])), 1)
        self.assertEqual(validate([quest(tasks=[M.Item('ftbquests:book', crafted=True)])]), [])

    def test_problems_are_deduplicated_and_sorted(self) -> None:
        p = Problems()
        for m in ('b', 'a', 'b'):
            p.add(m)
        self.assertEqual(list(p), ['a', 'b'])
        self.assertTrue(p)
        self.assertFalse(Problems())
