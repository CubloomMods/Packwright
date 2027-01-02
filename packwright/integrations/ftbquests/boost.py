"""A reward that is not an item: the pack's game script reads its tag and raises one of the player's numbers."""

from dataclasses import dataclass

from packwright.features.quests import model
from packwright.integrations.ftbquests.boost_style import BoostStyle
from packwright.integrations.ftbquests.snbt import q, reward_snbt


@dataclass
class Boost(model.Reward):
    """`kind` is a name in the style's words; a dot adds what of it, as in `practice.water`."""

    # What the script raises.
    kind: str
    # How much it raises it by.
    amount: float
    # The words, tag and pictures the pack gives its boosts.
    style: BoostStyle

    def __post_init__(self) -> None:
        """Refuses a kind the pack has no words for."""
        if self.kind.split('.')[0] not in self.style.words:
            raise ValueError(f'no words are given for the boost {self.kind}')

    def title(self) -> str:
        """The words on the reward, such as `Water practice +20`."""
        group, _, name = self.kind.partition('.')
        words = self.style.words[group]
        if name:
            words = f'{name.replace("_", " ").title()} {words}'
        if group in self.style.shares:
            return f'{words} +{self.amount * 100:g}%'
        return f'{words} +{self.amount:g}'

    def tag(self) -> str:
        """What the script reads from the reward: the kind and the amount."""
        return f'{self.style.tag}:{self.kind}:{self.amount:g}'

    def picture(self) -> str:
        """The reward's icon, as the game names it."""
        return self.style.icons + self.kind.replace('.', '_') + '.png'


@reward_snbt.register
def _(reward: Boost, rid: str) -> str:
    """A boost in SNBT: a custom reward that shows only its words."""
    picture = '{id: "ftbquests:custom_icon", components: {"ftbquests:icon": %s}}' % q(reward.picture())
    return '{id: "%s", type: "custom", title: %s, icon: %s, tags: [%s]}' % (
        rid,
        q(reward.title()),
        picture,
        q(reward.tag()),
    )
