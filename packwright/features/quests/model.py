"""Quest model: plain values that say what a quest asks for and gives.

A Chapter subclass declares its identity (key/title/icon/style/group) and builds its quests in `quests()`.
packwright/integrations/ftbquests/snbt.py turns them into FTB Quests text and build.py writes the files; nothing here touches the filesystem.
"""

from dataclasses import dataclass, field


# ---------------------------------------------------------------- tasks
class Task:
    """Something a quest asks of the player."""


class Check(Task):
    """A box the player ticks."""


@dataclass
class Custom(Task):
    """Completed only by code or command (e.g. an EMC milestone); the player cannot tick it.

    FTB Quests shows a bare colour wheel called "Custom" for such a task, so it carries what the player should read instead: `goal` (the
    task's title; the quest's own title when empty) and `icon` (the quest's icon when empty). The writer fills both in from the quest."""

    goal: str = ''
    icon: str = ''

    def for_quest(self, quest: Quest) -> Custom:
        """This task with the quest's title and icon where its own are empty."""
        return Custom(self.goal or quest.title, self.icon or quest.icon)


@dataclass
class Advancement(Task):
    """Earn an advancement."""

    advancement: str


@dataclass
class Kill(Task):
    """Kill an entity a number of times."""

    entity: str
    count: int = 1


@dataclass
class Structure(Task):
    """Enter a structure."""

    structure: str


@dataclass
class Biome(Task):
    """Visit a biome."""

    biome: str


@dataclass
class Item(Task):
    """Have the item in your inventory. crafted=True counts only items you crafted yourself (no looting shortcuts)."""

    item: str
    count: int = 1
    crafted: bool = False


@dataclass
class Interact(Task):
    """Right-click a block or an entity in the world (kind: 'block' or 'entity_type'). Proves the player used it, not just owned it.
    `hint` is appended to the quest description by Book.add; pass '' when the description already says what to do."""

    target: str
    kind: str = 'block'
    hint: str = 'Place it and right-click it to finish this quest.'


@dataclass
class Stat(Task):
    """Reach a vanilla custom statistic (e.g. minecraft:interact_with_furnace)."""

    stat: str
    value: int = 1
    hint: str = ''


@dataclass
class Dimension(Task):
    """Visit a dimension."""

    dimension: str  # e.g. minecraft:the_nether


# ---------------------------------------------------------------- rewards
class Reward:
    """Something a quest gives."""


@dataclass
class Give(Reward):
    """Give an item."""

    item: str
    count: int = 1


def voucher_tier(emc: int) -> str:
    """Tier (look and name) of an EMC voucher by amount: <1k bronze, <10k silver, <100k gold, <1M platinum, else diamond."""
    return (
        'bronze'
        if emc < 1_000
        else 'silver'
        if emc < 10_000
        else 'gold'
        if emc < 100_000
        else 'platinum'
        if emc < 1_000_000
        else 'diamond'
    )


@dataclass
class GiveStack(Reward):
    """An item with data components, e.g. a spell tome for one specific spell."""

    item: str
    components: dict
    count: int = 1


@dataclass
class Teach(Reward):
    """Teaches a Mineshoku spell directly (no tome item), through an FTB Quests command reward run as the player."""

    spell: str  # e.g. mushoku_tensei:water_ball
    title: str = ''


@dataclass
class Voucher(Reward):
    """Give an EMC voucher."""

    emc: int


@dataclass
class Scroll(Reward):
    """Give a Knowledge Scroll."""

    knowledge_set: str


@dataclass
class Deed(Reward):
    """Give a deed for one free generator."""

    generator: str  # id from config/equivalent_access/generators.json


@dataclass
class Compass(Reward):
    """Give a compass to a place."""

    target: str  # structure id or "#ns:tag"


@dataclass
class Sigil(Reward):
    """Give a one-time summoning sigil."""

    entity: str  # must be on config/equivalent_access/summon.json


# ---------------------------------------------------------------- quests and chapters
@dataclass
class Quest:
    """One quest: where it sits, what it asks and what it gives."""

    key: str
    title: str
    icon: str
    x: float
    y: float
    deps: list[str] = field(default_factory=list)
    tasks: list[Task] = field(default_factory=lambda: [Check()])
    desc: list[str] = field(default_factory=list)
    rewards: list[Reward] = field(default_factory=list)
    subtitle: str | None = None


@dataclass(frozen=True)
class Detection:
    """Completes the Custom-task quest `quest` by itself when one of the `alternatives` holds. Each alternative is a tuple of conditions in
    Equivalent Access's requirement form (mineshoku/conditions.py), so "in any school" is one alternative per school."""

    id: str
    quest: str
    alternatives: tuple
    message: str = ''


class Chapter:
    """Base class: subclasses set the class attributes and implement quests()."""

    key = ''
    title = ''
    icon = 'minecraft:book'
    shape = 'circle'
    accent = (232, 192, 96)
    group = ''  # group key; '' = default group

    def quests(self) -> list[Quest]:
        raise NotImplementedError

    def milestones(self) -> list:
        """Stat triggers that complete this chapter's Custom-task quests: (id, stat, value, quest_key, message)."""
        return []

    def detections(self) -> list:
        """Things in the player's saved data that complete this chapter's Custom-task quests: a list of Detection."""
        return []
