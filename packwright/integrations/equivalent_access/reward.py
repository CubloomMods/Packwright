"""One reward, given to each player once."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Reward:
    """When it is given and what it gives."""

    # What a reward already given is remembered by.
    id: str
    # Shown to the player.
    message: str
    # The number `stat` must reach; 0 when only `requires` decides.
    coins: int = 0
    # What `coins` counts: coins, income, holdings or earned.
    stat: str = 'coins'
    # Conditions on the player's saved data.
    requires: Sequence[Mapping[str, object]] = ()
    # The knowledge set it teaches.
    knowledge: str = ''
    # Run by the server; `%player%` is filled in.
    commands: Sequence[str] = ()
