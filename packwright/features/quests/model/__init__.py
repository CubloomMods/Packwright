"""The plain quest: what a player is asked to do and what they get. Mod-specific rewards live with their mod."""

from packwright.features.quests.model.advancement import Advancement
from packwright.features.quests.model.biome import Biome
from packwright.features.quests.model.chapter import Chapter
from packwright.features.quests.model.check import Check
from packwright.features.quests.model.custom import Custom
from packwright.features.quests.model.detection import Detection
from packwright.features.quests.model.dimension import Dimension
from packwright.features.quests.model.give import Give
from packwright.features.quests.model.give_stack import GiveStack
from packwright.features.quests.model.interact import Interact
from packwright.features.quests.model.item import Item
from packwright.features.quests.model.kill import Kill
from packwright.features.quests.model.quest import Quest
from packwright.features.quests.model.reward import Reward
from packwright.features.quests.model.reward_income import RewardIncome
from packwright.features.quests.model.stat import Stat
from packwright.features.quests.model.structure import Structure
from packwright.features.quests.model.task import Task

__all__ = [
    'Advancement',
    'Biome',
    'Chapter',
    'Check',
    'Custom',
    'Detection',
    'Dimension',
    'Give',
    'GiveStack',
    'Interact',
    'Item',
    'Kill',
    'Quest',
    'Reward',
    'RewardIncome',
    'Stat',
    'Structure',
    'Task',
]
