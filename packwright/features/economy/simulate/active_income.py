from bisect import bisect_right
from collections.abc import Sequence

from packwright.core.constants.economy import NEVER


class ActiveIncome:
    """EMC per minute earned by playing, as a step function of play time (the stages of ACTIVE_STAGES)."""

    def __init__(self, stages: tuple, efficiency: float = 1.0, lumps: Sequence = ()) -> None:
        """`lumps` are one-off payments (minute, emc), such as quest rewards; they must come after minute 0."""
        self.starts = [s.from_hour * 60 for s in stages]
        self.rates = [s.emc_per_hour(efficiency) / 60 for s in stages]
        self.lumps = dict(lumps)
        if any(minute <= 0 for minute in self.lumps):
            raise ValueError('a lump at minute 0 or before would be counted twice')
        self._changes = sorted(
            set(self.starts) | set(self.lumps)
        )  # every minute at which the rate or the balance jumps

    @classmethod
    def none(cls) -> ActiveIncome:
        """For a simulated player who only earns from generators."""
        return cls(stages=(), efficiency=0)

    def per_minute(self, minute: float) -> float:
        """What the player earns by playing at that minute, not counting generators."""
        rate = 0.0
        for start, r in zip(self.starts, self.rates, strict=True):
            if minute >= start:
                rate = r
        return rate

    def next_change(self, minute: float) -> float:
        """The next minute at which the active income changes, or infinity."""
        at = bisect_right(self._changes, minute)
        return self._changes[at] if at < len(self._changes) else NEVER

    def balance_at(self, minute: float, balance: float, passive_per_minute: float, until: float) -> float:
        """The balance at minute `until` when nothing is bought on the way (lumps at `until` included)."""
        while minute < until:
            end = min(self.next_change(minute), until)
            balance += (passive_per_minute + self.per_minute(minute)) * (end - minute) + self.lumps.get(end, 0)
            minute = end
        return balance

    def advance(self, minute: float, balance: float, passive_per_minute: float, price: float) -> tuple[float, float]:
        """(minute, balance) at the moment the balance first reaches `price`, saving from now on with the given passive income."""
        while balance < price:
            rate = passive_per_minute + self.per_minute(minute)
            end = self.next_change(minute)
            if end == NEVER or balance + rate * (end - minute) >= price:
                return minute + (price - balance) / rate, float(price)
            balance += rate * (end - minute) + self.lumps.get(end, 0)
            minute = end
        return minute, balance
