from packwright.core.constants.economy import NEVER
from packwright.features.economy.simulate.active_income import ActiveIncome


class Timeline:
    """The history of one simulated player, used to ask how soon they could afford a price."""

    def __init__(self, snapshots: list, active: ActiveIncome | None = None) -> None:
        """Without `active`, the player is assumed to earn only from generators."""
        self.snapshots = snapshots
        self.active = active or ActiveIncome.none()

    def hours_to_afford(self, price: float) -> float | None:
        """Earliest time the player could pay `price`, choosing the best moment to stop investing and start saving."""
        best = NEVER
        for snap in self.snapshots:
            minute, _ = self.active.advance(snap.minute, snap.balance, snap.income_per_minute, price)
            best = min(best, minute)
        return best / 60
