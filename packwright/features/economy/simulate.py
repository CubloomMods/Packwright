"""A player who buys the generator that pays back fastest, while also earning by playing: when can they pay a price?"""

from bisect import bisect_right
from collections.abc import Sequence
from dataclasses import dataclass

from packwright.features.economy.ladder import path_cost

NEVER = float('inf')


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
        """No active income."""
        return cls(stages=(), efficiency=0)

    def per_minute(self, minute: float) -> float:
        """Active EMC per minute at this minute."""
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


@dataclass(frozen=True)
class Snapshot:
    """The player's EMC and income at one minute."""

    minute: float
    balance: float
    income_per_minute: float  # passive income only (generators and the base income)


class Timeline:
    """The snapshots of one simulated run."""

    def __init__(self, snapshots: list, active: ActiveIncome | None = None) -> None:
        self.snapshots = snapshots
        self.active = active or ActiveIncome.none()

    def hours_to_afford(self, price: float) -> float | None:
        """Earliest time the player could pay `price`, choosing the best moment to stop investing and start saving."""
        best = NEVER
        for snap in self.snapshots:
            minute, _ = self.active.advance(snap.minute, snap.balance, snap.income_per_minute, price)
            best = min(best, minute)
        return best / 60


class EfficientPlayer:
    """A player who buys the generator that pays back fastest."""

    def __init__(
        self,
        generators: Sequence,
        base_income: float,
        starting_emc: float = 0,
        active: ActiveIncome | None = None,
        grants: Sequence = (),
    ) -> None:
        """`grants` are generators given for free (Deeds): (minute, index into `generators`)."""
        self.generators, self.base_income, self.starting_emc = generators, base_income, starting_emc
        self.active = active or ActiveIncome.none()
        self.grants = sorted(grants)

    def run(self, horizon_hours: float = 700) -> Timeline:
        """Simulate until the horizon."""
        owned = [0] * len(self.generators)
        minute, balance, passive = 0.0, float(self.starting_emc), float(self.base_income)
        snapshots = [Snapshot(minute, balance, passive)]

        def cost(i: int) -> float:
            return self.generators[i].base_cost * self.generators[i].cost_growth ** owned[i]

        grants = list(self.grants)
        while minute < horizon_hours * 60:
            best = min(range(len(self.generators)), key=lambda i: cost(i) / self.generators[i].income_per_minute)
            price = cost(best)
            when, afterwards = self.active.advance(minute, balance, passive, price)
            if grants and grants[0][0] <= when:
                given_at, index = grants.pop(0)
                balance = self.active.balance_at(minute, balance, passive, max(given_at, minute))
                minute = max(given_at, minute)
                owned[index] += 1
                passive += self.generators[index].income_per_minute
                snapshots.append(Snapshot(minute, balance, passive))
                continue
            minute, balance = when, afterwards
            balance -= price
            owned[best] += 1
            passive += self.generators[best].income_per_minute
            snapshots.append(Snapshot(minute, balance, passive))
        return Timeline(snapshots, self.active)


def path_rows(timeline: Timeline, ranks: Sequence, playstyles: Sequence) -> list:
    """For each rank: its spell price and, per playstyle, what the path costs in all and the hours that takes."""
    rows = []
    for i, r in enumerate(ranks):
        costs = {p.name: path_cost(ranks, i, p.schools, p.found_knowledge) for p in playstyles}
        rows.append(
            (r.name, r.spell_price, {name: (cost, timeline.hours_to_afford(cost)) for name, cost in costs.items()})
        )
    return rows
