from packwright.features.quests.reward_policy import RewardPolicy
from packwright.shared.emc_values import EmcValues
from tests.features.quests.fake_chapter import M

EMC = EmcValues({'minecraft:iron_ingot': 256, 'minecraft:emerald': 16384, 'minecraft:bread': 72})


def quest(key: str, deps: tuple | list = (), tasks: list | None = None, rewards: tuple | list = ()) -> object:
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
    return RewardPolicy(EMC, item_warn_emc=5_000).check(list(chapters))
