from collections.abc import Sequence
from typing import TYPE_CHECKING

from packwright.integrations.mushoku_tensei.ladder import path_cost

if TYPE_CHECKING:
    from packwright.features.economy.simulate.timeline import Timeline


def path_rows(timeline: Timeline, ranks: Sequence, playstyles: Sequence) -> list:
    """For each rank: its spell price and, per playstyle, what the path costs in all and the hours that takes."""
    rows = []
    for i, r in enumerate(ranks):
        costs = {p.name: path_cost(ranks, i, p.schools, p.found_knowledge) for p in playstyles}
        rows.append(
            (r.name, r.spell_price, {name: (cost, timeline.hours_to_afford(cost)) for name, cost in costs.items()})
        )
    return rows
