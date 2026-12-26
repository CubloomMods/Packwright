"""Quest rewards as income: what the quest book pays and, by the chapter windows, roughly when.

Every reward that is worth EMC counts: vouchers at face value and items at their ProjectE value, paid as lumps. A Deed is not money: it
gives a generator, so it is a grant that raises passive income from that moment. Compasses and sigils are worth nothing here. A chapter's quests are done in the order they unlock inside the chapter's window (an estimate)."""

from packwright.features.economy.rewards.reward_event import RewardEvent
from packwright.features.economy.rewards.reward_schedule import RewardSchedule

__all__ = ['RewardEvent', 'RewardSchedule']
