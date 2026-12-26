from packwright.features.quests.reward_policy import RewardPolicy
from packwright.integrations.equivalent_access.sigil_rule import SigilRule
from packwright.shared.emc_values import EmcValues
from tests.features.quests.fake_chapter import M

EMC = EmcValues({'minecraft:iron_ingot': 256, 'minecraft:emerald': 16384, 'minecraft:bread': 72})


def quest(key: str, deps: tuple | list = (), tasks: list | None = None, rewards: tuple | list = ()) -> object:
    """A quest with the given requirements and rewards; the rest does not matter."""
    return M.Quest(
        key=key,
        title=key,
        icon='minecraft:stone',
        x=0,
        y=0,
        deps=list(deps),
        tasks=tasks or [M.Check()],
        rewards=list(rewards),
    )


def check(*chapters: object) -> object:
    """Runs the reward rules over these chapters with a 5,000 EMC warning limit."""
    return RewardPolicy(EMC, item_warn_emc=5_000, rules=[SigilRule()]).check(list(chapters))
