"""The Equivalent Access rewards file: `rewards/rewards.json`."""

from collections.abc import Sequence

from packwright.integrations.equivalent_access.reward import Reward

STATS = ('coins', 'income', 'holdings', 'earned')
# The keys that say what a condition reads; the mod reads only one of them.
READS = ('stat', 'fact', 'known', 'lacks')


def rewards_file(rewards: Sequence[Reward], facts: dict[str, str]) -> dict[str, object]:
    """The content of the file.

    Raises ValueError on a repeated id, a reward with no condition, a threshold that is not a whole number above 0,
    an unknown stat, a condition that reads two things, or a fact the file does not name.
    """
    seen: set[str] = set()
    entries: list[dict[str, object]] = []
    for reward in rewards:
        _check(reward, facts, seen)
        seen.add(reward.id)
        entry: dict[str, object] = {'id': reward.id, 'message': reward.message}
        if reward.coins:
            entry |= {'stat': reward.stat, 'coins': reward.coins}
        if reward.requires:
            entry['requires'] = [dict(condition) for condition in reward.requires]
        if reward.knowledge:
            entry['knowledge'] = reward.knowledge
        if reward.commands:
            entry['commands'] = list(reward.commands)
        entries.append(entry)
    return {'facts': facts, 'rewards': entries}


def _check(reward: Reward, facts: dict[str, str], seen: set[str]) -> None:
    """Raises ValueError on a reward the mod would refuse or never give."""
    if reward.id in seen:
        raise ValueError(f'{reward.id} is listed twice')
    if not reward.coins and not reward.requires:
        raise ValueError(f'{reward.id} needs coins or a condition')
    if type(reward.coins) is not int or reward.coins < 0:
        raise ValueError(f'{reward.id} needs a whole number of coins above 0, not {reward.coins}')
    if reward.stat not in STATS:
        raise ValueError(f'{reward.id} counts {reward.stat}, which is not one of {STATS}')
    for condition in reward.requires:
        if sum(key in condition for key in READS) > 1:
            raise ValueError(f'{reward.id} has a condition that reads more than one of {READS}')
        fact = condition.get('fact') or condition.get('known') or condition.get('lacks')
        if fact is not None and fact not in facts:
            raise ValueError(f'{reward.id} reads {fact}, which the file does not name')
