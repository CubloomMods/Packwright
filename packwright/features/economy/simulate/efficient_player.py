from collections.abc import Sequence

from packwright.features.economy.simulate.active_income import ActiveIncome
from packwright.features.economy.simulate.snapshot import Snapshot
from packwright.features.economy.simulate.timeline import Timeline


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
        """`grants` are generators given for free (Keepsakes): (minute, index into `generators`)."""
        self.generators, self.base_income, self.starting_emc = generators, base_income, starting_emc
        self.active = active or ActiveIncome.none()
        self.grants = sorted(grants)

    def run(self, horizon_hours: float = 700) -> Timeline:
        """Plays the given hours, always buying the generator that pays for itself soonest."""
        owned = [0] * len(self.generators)
        minute, balance, passive = 0.0, float(self.starting_emc), float(self.base_income)
        snapshots = [Snapshot(minute, balance, passive)]

        def cost(i: int) -> float:
            """What the next copy of generator `i` costs, given how many are owned."""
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
