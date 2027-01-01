"""A school of Mineshoku magic as a skill school: each rank's seal is its Knowledge, each skill one spell."""

from collections.abc import Iterable, Sequence

from packwright.integrations.equivalent_access import conditions
from packwright.integrations.equivalent_access.school_file import school_file
from packwright.integrations.mushoku_tensei import commands, items
from packwright.integrations.mushoku_tensei.constants import PLAYER
from packwright.integrations.mushoku_tensei.library_conditions import LibraryConditions
from packwright.integrations.mushoku_tensei.native_rules import FactIds
from packwright.integrations.mushoku_tensei.rank import Rank

# The item drawn beside a spell's mana.
MANA_ICON = 'minecraft:lapis_lazuli'

# A colour for each rank's tab, lowest first.
RANK_COLORS = ('#5C9C4C', '#4C90A0', '#3878B0', '#6858B0', '#A048A0', '#C04838', '#C89030')


class SpellSchoolBuilder:
    """Builds the skill school files of Mineshoku's magic."""

    def __init__(
        self, spells: Iterable[dict], names: dict[str, str], ranks: Sequence[Rank], labels: dict[str, str]
    ) -> None:
        """`spells` is the game's spell dump, `names` the mod's English text, `labels` each school's name by id."""
        self.spells, self.names, self.ranks, self.labels = list(spells), names, ranks, labels
        self.conditions = LibraryConditions(labels)

    def spell_name(self, spell: dict) -> str:
        """The spell's English name, or one made from its id if the mod has none."""
        key = 'spell.' + spell['id'].replace(':', '.')
        return self.names.get(key, spell['id'].split(':')[1].replace('_', ' ').title())

    def seal(self, school: str, rank: Rank) -> dict[str, object]:
        """What opens a rank: the Knowledge it needs, paid only for what is missing."""
        fact = FactIds.knowledge(school)
        label = self.labels[school]
        requires = [self.conditions.can_cast()]
        if rank.proficiency:
            requires.append(self.own_proficiency(school, rank.proficiency))
        if rank.previous_knowledge:
            requires.append(
                conditions.at_least(
                    fact,
                    rank.previous_knowledge,
                    label=f'{label} Knowledge (open the rank below)',
                    short=f'{self.conditions.short(school)} know',
                )
            )
        return {
            'price': {'perMissing': rank.per_knowledge, 'fact': fact, 'target': rank.knowledge},
            'requires': requires,
            'commands': [commands.set_knowledge(school, str(rank.knowledge))],
            'verify': [conditions.at_least(fact, rank.knowledge, label=f'{label} Knowledge')],
        }

    def own_proficiency(self, school: str, minimum: float) -> dict:
        """Practice in the page's own school, which its name need not repeat."""
        return self.conditions.proficiency(school, minimum) | {'label': 'Proficiency'}

    def skill(self, spell: dict, rank: Rank) -> dict[str, object]:
        """One spell, taught when bought and owned while the player knows it."""
        requires = [self.conditions.can_cast()]
        second = spell.get('secondary') or None
        if rank.proficiency:
            requires.append(self.own_proficiency(spell['school'], rank.proficiency))
            if second:
                requires.append(self.conditions.proficiency(second, rank.proficiency))
        # The rank's seal covers its own school's Knowledge, but not a second school's.
        if second:
            requires.append(self.conditions.knowledge(second, rank.knowledge))
        key = 'spell.' + spell['id'].replace(':', '.')
        texts = {
            field: f'{key}.{suffix}'
            for field, suffix in (('description', 'desc'), ('chant', 'chant'))
            if f'{key}.{suffix}' in self.names
        }
        return texts | {
            'id': spell['id'].split(':')[1],
            'name': self.spell_name(spell),
            'icon': items.spell_tome(spell['id']),
            'note': f'{spell["mana"]:g} mana',
            'noteIcon': MANA_ICON,
            'price': rank.spell_price,
            'requires': requires,
            'commands': [PLAYER + commands.give_spell(spell['id'])],
            'verify': [conditions.knows(FactIds.SPELLS, [spell['id']])],
        }

    def school(self, school: str, icon: str, color: str, order: int) -> dict[str, object]:
        """The whole file of one school.

        Raises ValueError on more ranks than the mod draws, or a spell of a rank that has no place.
        """
        if len(self.ranks) > len(RANK_COLORS):
            raise ValueError(f'{school} has {len(self.ranks)} ranks; the mod draws {len(RANK_COLORS)}')
        own = [spell for spell in self.spells if spell['school'] == school]
        unknown = sorted({spell['rank'] for spell in own} - {rank.name for rank in self.ranks})
        if unknown:
            raise ValueError(f'{school} has spells of ranks with no price: {unknown}')
        ranks: list[dict[str, object]] = []
        for index, rank in enumerate(self.ranks):
            spells = sorted((s for s in own if s['rank'] == rank.name), key=self.spell_name)
            ranks.append(
                {
                    'id': rank.name,
                    'name': rank.name.title(),
                    'color': RANK_COLORS[index],
                    'seal': self.seal(school, rank),
                    'skills': [self.skill(spell, rank) for spell in spells],
                }
            )
        schools = {school} | {spell['secondary'] for spell in own if spell.get('secondary')}
        ids = [FactIds.SPELLS, FactIds.ORIGIN]
        for sid in sorted(schools):
            ids += [FactIds.knowledge(sid), FactIds.proficiency(sid)]
        return school_file(self.labels[school], icon, color, order, FactIds.declare(ids), ranks)
