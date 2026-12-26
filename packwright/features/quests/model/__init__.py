"""Quest model: plain values that say what a quest asks for and gives.

A Chapter subclass declares its identity (key/title/icon/style/group) and builds its quests in `quests()`.
packwright/integrations/ftbquests/snbt.py turns them into FTB Quests text and build.py writes the files; nothing here touches the filesystem."""

from packwright.features.quests.model.advancement import Advancement
from packwright.features.quests.model.biome import Biome
from packwright.features.quests.model.chapter import Chapter
from packwright.features.quests.model.check import Check
from packwright.features.quests.model.compass import Compass
from packwright.features.quests.model.custom import Custom
from packwright.features.quests.model.deed import Deed
from packwright.features.quests.model.detection import Detection
from packwright.features.quests.model.dimension import Dimension
from packwright.features.quests.model.give import Give
from packwright.features.quests.model.give_stack import GiveStack
from packwright.features.quests.model.interact import Interact
from packwright.features.quests.model.item import Item
from packwright.features.quests.model.kill import Kill
from packwright.features.quests.model.quest import Quest
from packwright.features.quests.model.reward import Reward
from packwright.features.quests.model.scroll import Scroll
from packwright.features.quests.model.sigil import Sigil
from packwright.features.quests.model.stat import Stat
from packwright.features.quests.model.structure import Structure
from packwright.features.quests.model.task import Task
from packwright.features.quests.model.teach import Teach
from packwright.features.quests.model.voucher import Voucher

__all__ = [
    'Advancement',
    'Biome',
    'Chapter',
    'Check',
    'Compass',
    'Custom',
    'Deed',
    'Detection',
    'Dimension',
    'Give',
    'GiveStack',
    'Interact',
    'Item',
    'Kill',
    'Quest',
    'Reward',
    'Scroll',
    'Sigil',
    'Stat',
    'Structure',
    'Task',
    'Teach',
    'Voucher',
    'voucher_tier',
]
