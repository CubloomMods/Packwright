"""Turns chapters into FTB Quests SNBT text. Pure formatting: no validation, no file access."""

from collections.abc import Sequence
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.quests.model import Chapter, Quest, Reward, Task
from dataclasses import dataclass
from functools import singledispatch

from packwright.features.quests import model as M
from packwright.integrations.equivalent_access import items
from packwright.integrations.mushoku_tensei import commands as mineshoku
from packwright.shared.ids import hid, quest_id


def q(text: str) -> str:
    """A quoted SNBT string."""
    return '"' + text.replace('\\', '\\\\').replace('"', '\\"') + '"'


def item_snbt(item_id: str, count: int = 1) -> str:
    """An item stack in SNBT."""
    return '{id: %s, count: %d}' % (q(item_id), count) if count != 1 else '{id: %s}' % q(item_id)


def _stack(item_id: str, count: int = 1, components: Sequence = ()) -> str:
    comp = (', components: {%s}' % ', '.join('"%s": %s' % kv for kv in components)) if components else ''
    return '{id: "%s", count: %d%s}' % (item_id, count, comp)


@singledispatch
def task_snbt(task: Task, tid: str) -> str:
    """A task in SNBT; an unknown task type raises."""
    raise NotImplementedError(type(task).__name__)


@task_snbt.register
def _(task: M.Check, tid: str) -> str:
    return '{id: "%s", type: "checkmark"}' % tid


@task_snbt.register
def _(task: M.Custom, tid: str) -> str:
    title = ', title: %s' % q(task.goal) if task.goal else ''
    icon = ', icon: %s' % item_snbt(task.icon) if task.icon else ''
    return '{id: "%s", type: "custom"%s%s}' % (tid, title, icon)


@task_snbt.register
def _(task: M.Advancement, tid: str) -> str:
    return '{id: "%s", type: "advancement", advancement: %s, criterion: ""}' % (tid, q(task.advancement))


@task_snbt.register
def _(task: M.Kill, tid: str) -> str:
    return '{id: "%s", type: "kill", entity: %s, value: %dL}' % (tid, q(task.entity), task.count)


@task_snbt.register
def _(task: M.Structure, tid: str) -> str:
    return '{id: "%s", type: "structure", structure: %s}' % (tid, q(task.structure))


@task_snbt.register
def _(task: M.Biome, tid: str) -> str:
    return '{id: "%s", type: "biome", biome: %s}' % (tid, q(task.biome))


@task_snbt.register
def _(task: M.Item, tid: str) -> str:
    return '{id: "%s", type: "item", item: %s%s%s}' % (
        tid,
        item_snbt(task.item),
        (', count: %dL' % task.count) if task.count > 1 else '',
        ', only_from_crafting: true' if task.crafted else '',
    )


@task_snbt.register
def _(task: M.Interact, tid: str) -> str:
    return '{id: "%s", type: "interaction", interaction_type: "%s", to_interact: %s}' % (tid, task.kind, q(task.target))


@task_snbt.register
def _(task: M.Stat, tid: str) -> str:
    return '{id: "%s", type: "stat", stat: %s, value: %d}' % (tid, q(task.stat), task.value)


@task_snbt.register
def _(task: M.Dimension, tid: str) -> str:
    return '{id: "%s", type: "dimension", dimension: %s}' % (tid, q(task.dimension))


def _item_reward(rid: str, stack: str) -> str:
    return '{id: "%s", type: "item", item: %s}' % (rid, stack)


def _mod_item_reward(rid: str, item: tuple) -> str:
    """A reward for one Equivalent Access item: a whole number is a long, a text is quoted."""
    item_id, component, value = item
    text = '%dL' % value if isinstance(value, int) else q(value)
    return _item_reward(rid, _stack(item_id, 1, [(component, text)]))


@singledispatch
def reward_snbt(reward: Reward, rid: str) -> str:
    """A reward in SNBT; an unknown reward type raises."""
    raise NotImplementedError(type(reward).__name__)


@reward_snbt.register
def _(reward: M.Give, rid: str) -> str:
    return _item_reward(rid, item_snbt(reward.item, reward.count))


@reward_snbt.register
def _(reward: M.GiveStack, rid: str) -> str:
    components = [(k, q(v) if isinstance(v, str) else str(v)) for k, v in reward.components.items()]
    return _item_reward(rid, _stack(reward.item, reward.count, components))


@reward_snbt.register
def _(reward: M.Teach, rid: str) -> str:
    command = '/execute as {p} run ' + mineshoku.give_spell(reward.spell)
    title = ', title: %s' % q(reward.title) if reward.title else ''
    return (
        '{id: "%s", type: "command", command: %s, permission_level: 4%s, icon: {id: "mushoku_tensei:spell_tome"}}'
        % (
            rid,
            q(command),
            title,
        )
    )


@reward_snbt.register
def _(reward: M.Voucher, rid: str) -> str:
    return _mod_item_reward(rid, items.voucher(reward.emc))


@reward_snbt.register
def _(reward: M.Scroll, rid: str) -> str:
    return _mod_item_reward(rid, items.knowledge_scroll(reward.knowledge_set))


@reward_snbt.register
def _(reward: M.Deed, rid: str) -> str:
    return _mod_item_reward(rid, items.generator_deed(reward.generator))


@reward_snbt.register
def _(reward: M.Compass, rid: str) -> str:
    return _mod_item_reward(rid, items.surveyor_compass(reward.target))


@reward_snbt.register
def _(reward: M.Sigil, rid: str) -> str:
    return _mod_item_reward(rid, items.summon_sigil(reward.entity))


BACKGROUND_PADDING = 7.0  # grid units of parchment around the outermost quests
FEATURED_QUEST_SIZE = 1.4  # first and last quest of a chapter are drawn larger


def group_id(group_key: str) -> str:
    """The id of a chapter group, empty for no group."""
    return hid('group:' + group_key) if group_key else ''


@dataclass(frozen=True)
class MapBounds:
    """Size and centre (FTB images are positioned by their centre) of a chapter's parchment, in grid units."""

    cx: float
    cy: float
    width: float
    height: float

    @classmethod
    def around(cls, quests: Sequence[Quest]) -> MapBounds:
        """The parchment that covers these quests."""
        xs, ys = [quest.x for quest in quests], [quest.y for quest in quests]
        return cls(
            (min(xs) + max(xs)) / 2.0,
            (min(ys) + max(ys)) / 2.0,
            (max(xs) - min(xs)) + BACKGROUND_PADDING,
            (max(ys) - min(ys)) + BACKGROUND_PADDING,
        )


def chapter_groups_snbt(used_group_keys: set[str], titles: dict[str, str]) -> str:
    """chapter_groups.snbt for the groups in use."""
    entries = [
        '\t\t{id: "%s", title: %s}' % (group_id(key), q(title))
        for key, title in titles.items()
        if key in used_group_keys
    ]
    return '{\n\tchapter_groups: [\n' + '\n'.join(entries) + '\n\t]\n}\n'


def data_snbt() -> str:
    """data.snbt."""
    return '{\n\tversion: 13\n}\n'


def chapter_snbt(index: int, chapter: Chapter, quests: Sequence[Quest]) -> str:
    """The file of one chapter."""
    key = chapter.key
    bounds = MapBounds.around(quests)
    lines = [
        '{',
        '\tid: "%s"' % hid('chapter:' + key),
        '\tgroup: "%s"' % group_id(chapter.group),
        '\torder_index: %d' % index,
        '\tfilename: %s' % q(key),
        '\ttitle: %s' % q(chapter.title),
        '\ticon: %s' % item_snbt(chapter.icon),
        '\tdefault_quest_shape: %s' % q(chapter.shape),
        '\tdefault_hide_dependency_lines: false',
        '\timages: [{x: %.1fd, y: %.1fd, width: %.1fd, height: %.1fd, rotation: 0.0d, image: "kubejs:textures/gui/quests/bg_%s.png", order: -1}]'
        % (bounds.cx, bounds.cy, bounds.width, bounds.height, key),
        '\tquests: [',
    ]
    for quest in quests:
        lines += _quest_lines(key, quest, is_featured=quest is quests[0] or quest is quests[-1])
    lines += ['\t]', '}']
    return '\n'.join(lines) + '\n'


def _quest_lines(chapter_key: str, quest: Quest, is_featured: bool) -> list[str]:
    lines = ['\t\t{', '\t\t\ttitle: %s' % q(quest.title)]
    if quest.subtitle:
        lines.append('\t\t\tsubtitle: %s' % q(quest.subtitle))
    lines += ['\t\t\ticon: %s' % item_snbt(quest.icon), '\t\t\tx: %.1fd' % quest.x, '\t\t\ty: %.1fd' % quest.y]
    if is_featured:
        lines.append('\t\t\tsize: %sd' % FEATURED_QUEST_SIZE)
    lines.append('\t\t\tdescription: [' + ', '.join(q(text) for text in quest.desc) + ']')
    lines.append('\t\t\tid: "%s"' % quest_id(chapter_key, quest.key))
    if quest.deps:
        lines.append(
            '\t\t\tdependencies: [' + ', '.join('"%s"' % quest_id(chapter_key, dep) for dep in quest.deps) + ']'
        )
    lines.append('\t\t\ttasks: [')
    for n, task in enumerate(quest.tasks):
        task = task.for_quest(quest) if isinstance(task, M.Custom) else task
        lines.append('\t\t\t\t' + task_snbt(task, hid('task:%s:%s:%d' % (chapter_key, quest.key, n))))
    lines += ['\t\t\t]', '\t\t\trewards: [']
    for n, reward in enumerate(quest.rewards):
        lines.append('\t\t\t\t' + reward_snbt(reward, hid('reward:%s:%s:%d' % (chapter_key, quest.key, n))))
    lines += ['\t\t\t]', '\t\t}']
    return lines
