"""Quest rewards as income: what the quest book pays and, by the chapter windows, roughly when.

Every reward that is worth EMC counts: money rewards at face value and items at their own value, paid as lumps. A free generator is not money: it
is, so it is a grant that raises passive income from that moment. Rewards with no value are left out. A chapter's quests are done in the order they unlock inside the chapter's window (an estimate)."""

from packwright.features.economy.rewards.reward_event import RewardEvent
from packwright.features.economy.rewards.reward_schedule import RewardSchedule

__all__ = ['RewardEvent', 'RewardSchedule']
