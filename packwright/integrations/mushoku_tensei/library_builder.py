"""The Library shop: Study rows and every Mineshoku spell, taught directly when bought in Equivalent Access."""

from collections.abc import Iterable, Sequence

from packwright.integrations.equivalent_access import conditions, shops
from packwright.integrations.mushoku_tensei import commands, items
from packwright.integrations.mushoku_tensei.constants import PLAYER
from packwright.integrations.mushoku_tensei.library_conditions import LibraryConditions
from packwright.integrations.mushoku_tensei.native_rules import FactIds
from packwright.integrations.mushoku_tensei.study_builder import StudyBuilder


class LibraryBuilder:
    """Builds the Library: the shop where players buy Mineshoku spells and the study they need."""

    def __init__(
        self,
        spells: Iterable,
        names: dict[str, str],
        ranks: Sequence,
        schools: Sequence[tuple[str, str, str]],
    ) -> None:
        """`spells` comes from the game's spell dump and `names` from the mod's English text."""
        self.spells, self.names, self.ranks, self.schools = spells, names, ranks, schools
        self.rank_index = {r.name: i for i, r in enumerate(ranks)}
        self.conditions = LibraryConditions({sid: label for sid, label, _ in schools})
        self.study = StudyBuilder(ranks, schools)

    def spell_name(self, spell: dict) -> str:
        """The spell's English name, or one made from its id if the mod has none."""
        return self.names.get(
            'spell.' + spell['id'].replace(':', '.'), spell['id'].split(':')[1].replace('_', ' ').title()
        )

    def requirements(self, spell: dict) -> list:
        """Everything the player needs before the spell can be bought."""
        rank = self.ranks[self.rank_index[spell['rank']]]
        out = [self.conditions.can_cast()]
        for school in (spell['school'], spell.get('secondary') or None):
            if not school:
                continue
            if rank.proficiency:
                out.append(self.conditions.proficiency(school, rank.proficiency))
            out.append(self.conditions.knowledge(school, rank.knowledge))
        out.append(conditions.lacks(FactIds.SPELLS, spell['id'], 'Already learned'))
        return out

    def entry(self, spell: dict) -> dict:
        """The shop row that sells this spell."""
        rank = self.ranks[self.rank_index[spell['rank']]]
        return shops.library_entry(
            entry_id=spell['id'].split(':')[1],
            category=spell['school'],
            name=self.spell_name(spell),
            note=spell['rank'].title(),
            details=['Mana cost: %g' % spell['mana']],
            price=rank.spell_price,
            stack=items.spell_tome(spell['id']),
            commands=[PLAYER + commands.give_spell(spell['id'])],
            requires=self.requirements(spell),
        )

    def rows(self, school: str) -> list:
        """Study and spells of one school in the order a player meets them: each rank's Study, then that rank's spells."""
        spells = sorted(
            (s for s in self.spells if s['school'] == school),
            key=lambda s: (self.rank_index[s['rank']], self.spell_name(s)),
        )
        rows = []
        for index, _rank in enumerate(self.ranks):
            rows.append(self.study.entry(school, index))
            rows += [self.entry(s) for s in spells if self.rank_index[s['rank']] == index]
        return rows

    def facts(self) -> dict:
        """Where the shop reads the player's knowledge, practice and known spells."""
        ids = [FactIds.SPELLS, FactIds.ORIGIN]
        for sid, _, _ in self.schools:
            ids += [FactIds.knowledge(sid), FactIds.proficiency(sid)]
        return FactIds.declare(ids)

    def build(self) -> dict:
        """The whole shop, with a tab for each school of magic."""
        entries = []
        for school, _, _ in self.schools:
            entries += self.rows(school)
        return shops.shop(
            shop_id='library',
            title='Library',
            icon='mushoku_tensei:spell_tome',
            order=20,
            facts=self.facts(),
            categories=[shops.category(s, label, i) for s, label, i in self.schools],
            entries=entries,
        )
