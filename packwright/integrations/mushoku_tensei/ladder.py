"""The magic ladder: Mineshoku's thresholds for each rank joined with what the pack charges for them.

Study (buying the Knowledge a rank needs) and spells are priced per rank. A rank's Study costs `per_knowledge` for every Knowledge point
between the previous rank's threshold and this rank's, so a player who already has some of it (from treatises or casting) pays only the rest."""

from collections.abc import Sequence

from packwright.integrations.mushoku_tensei.rank import Rank


def build_ranks(natives: Sequence, prices: Sequence) -> tuple:
    """Join Mineshoku's thresholds with the pack's prices, lowest rank first."""
    by_name = {p.name: p for p in prices}
    ranks, previous = [], 0
    for native in natives:
        price = by_name[native.name]
        ranks.append(
            Rank(native.name, native.proficiency, native.knowledge, previous, price.per_knowledge, price.spell_price)
        )
        previous = native.knowledge
    return tuple(ranks)


def first_spell_stipend(ranks: Sequence) -> int:
    """What the first quest pays: the Study for Elementary and one Elementary spell, so a new player can choose any school."""
    return ranks[0].study_total + ranks[0].spell_price


def path_cost(ranks: Sequence, rank_index: int, schools: int = 1, found_knowledge: int = 0) -> int:
    """EMC to reach `rank_index` and buy one spell of it in each of `schools` schools. Knowledge already found in treatises
    (`found_knowledge` per school) is not bought."""
    per_school = (
        sum(r.study_price(found_knowledge) if found_knowledge else r.study_total for r in ranks[: rank_index + 1])
        + ranks[rank_index].spell_price
    )
    return schools * per_school
