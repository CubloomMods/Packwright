"""Economy rules for quest rewards, checked over the whole book (a reward in one chapter can spoil a quest in another).

An ERROR is a reward that defeats what a quest asks for: an item that completes a quest the player has not reached, or a sigil that summons
the next required kill. A WARNING is worth a look: partial overlap, a retry sigil, a very valuable item, the same reward given twice.
`data/reward_ratchet.txt` lists the errors that exist today; a new error fails the build and a listed one that is gone must be removed."""

from packwright.features.quests.reward_policy.finding import Finding
from packwright.features.quests.reward_policy.policy_report import PolicyReport
from packwright.features.quests.reward_policy.read_ratchet import read_ratchet
from packwright.features.quests.reward_policy.reward_policy import RewardPolicy

__all__ = ['Finding', 'PolicyReport', 'RewardPolicy', 'read_ratchet']
