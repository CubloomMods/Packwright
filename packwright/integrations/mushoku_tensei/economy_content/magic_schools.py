"""The skill school files of a pack, from `schools.json`, its tome prices and the spell dumps."""

import re
from collections.abc import Mapping, Sequence

from packwright.core.content_error import ContentError
from packwright.integrations.mushoku_tensei import ladder
from packwright.integrations.mushoku_tensei.economy_content import skill_icons
from packwright.integrations.mushoku_tensei.native_rules import NATIVE_RANKS, FactIds
from packwright.integrations.mushoku_tensei.rank_price import RankPrice
from packwright.integrations.mushoku_tensei.spell_school_builder import SpellSchoolBuilder


def taught(content: Mapping, spells: Sequence[dict]) -> list[dict]:
    """The spells the schools teach: all but those `notTaught` matches."""
    unsold = re.compile(content['notTaught'])
    return [spell for spell in spells if not unsold.match(spell['id'])]


def pictures(content: Mapping, spells: Sequence[dict]) -> list[str]:
    """The mod's picture of every school and of every spell the schools teach."""
    schools = [skill_icons.art(skill_icons.SCHOOL_ART, school['id']) for school in content['schools']]
    return schools + [
        skill_icons.art(skill_icons.SPELL_ART, spell['id'].split(':')[1]) for spell in taught(content, spells)
    ]


def school_files(
    content: Mapping,
    tome_values: Mapping[str, int],
    spells: Sequence[dict],
    names: Mapping[str, str],
    effects: Mapping[str, Sequence[Sequence[str]]] | None = None,
) -> dict[str, object]:
    """Each school file by name: the schools taught, and the removal of the mod's schools the pack drops.

    A spell costs what its tome sells for. `effects` gives a spell's short lines by its skill id, each as an item id
    and the words beside it. Raises ContentError on a missing part of the content, or effects of a spell not taught.
    """
    try:
        prices = [RankPrice(rank, study, tome_values[rank]) for rank, study in content['studyPrices'].items()]
        builder = SpellSchoolBuilder(
            taught(content, spells),
            dict(names),
            ladder.build_ranks(NATIVE_RANKS, prices),
            {school['id']: school['name'] for school in content['schools']},
        )
        numbers = skill_icons.numbers(pictures(content, spells))
        unused = dict(effects or {})
        files: dict[str, object] = {}
        for order, school in enumerate(content['schools'], start=1):
            built = builder.school(school['id'], skill_icons.BOOK_ITEM, school['color'], order)
            art = skill_icons.art(skill_icons.SCHOOL_ART, school['id'])
            built['icon'] = skill_icons.stack(numbers[art])
            _spell_icons(built, numbers)
            _effects(built, effects or {}, unused)
            _school_lines(built, content['schools'], numbers)
            _origin_gate(built, content['originLabel'])
            _gate_lines(built, school.get('gates', {}))
            files[school['id'] + '.json'] = built
        if unused:
            raise ContentError(f'effects of spells that are not taught: {sorted(unused)}')
        return files | {school + '.json': {'remove': True} for school in content['removed']}
    except KeyError as error:
        raise ContentError(f'schools.json or the tome prices lack {error}') from error


def _origin_gate(content: dict[str, object], label: str) -> None:
    """Keeps the origin line on the first rank's seal alone: everything else in the school lies behind it."""
    ranks = content['ranks']
    assert isinstance(ranks, list)
    for number, rank in enumerate(ranks):
        seal = [rank['seal']] if 'seal' in rank else []
        for entry in [*rank['skills'], *seal]:
            lines = entry.pop('requires', [])
            if number or entry not in seal:
                lines = [line for line in lines if line.get('fact') != 'origin']
            if lines:
                entry['requires'] = [
                    line | {'label': label} if line.get('fact') == 'origin' else line for line in lines
                ]


def _gate_lines(content: dict[str, object], lines: Mapping[str, str]) -> None:
    """Puts the pack's words about a rank on its seal. Raises KeyError on a rank the school lacks."""
    ranks = content['ranks']
    assert isinstance(ranks, list)
    seals = {rank['id']: rank['seal'] for rank in ranks}
    for rank, words in lines.items():
        seals[rank]['description'] = words


def _effects(content: dict[str, object], effects: Mapping[str, Sequence], unused: dict[str, Sequence]) -> None:
    """Gives each spell its short lines and takes it off `unused`."""
    ranks = content['ranks']
    assert isinstance(ranks, list)
    for rank in ranks:
        for skill in rank['skills']:
            unused.pop(skill['id'], None)
            lines = effects.get(skill['id'])
            if lines:
                skill['effects'] = [{'icon': icon, 'text': words} for icon, words in lines]


def _school_lines(content: dict[str, object], schools: Sequence[Mapping], numbers: Mapping[str, int]) -> None:
    """Shows a line about a school's practice or study by that school's picture, so that its name can be left out."""
    words = {}
    for school in schools:
        picture = skill_icons.stack(numbers[skill_icons.art(skill_icons.SCHOOL_ART, school['id'])])
        words[FactIds.proficiency(school['id'])] = (picture, 'Proficiency')
        words[FactIds.knowledge(school['id'])] = (picture, 'Knowledge')
    ranks = content['ranks']
    assert isinstance(ranks, list)
    for rank in ranks:
        for entry in [*rank['skills'], rank['seal']]:
            entry['requires'] = [
                line | {'icon': words[fact][0], 'label': words[fact][1]}
                if (fact := line.get('fact')) in words
                else line
                for line in entry.get('requires', [])
            ]


def _spell_icons(content: dict[str, object], numbers: Mapping[str, int]) -> None:
    """Shows each spell by its own picture instead of its tome."""
    ranks = content['ranks']
    assert isinstance(ranks, list)
    for rank in ranks:
        for skill in rank['skills']:
            spell = skill['verify'][0]['of'][0].split(':')[1]
            skill['icon'] = skill_icons.stack(numbers[skill_icons.art(skill_icons.SPELL_ART, spell)])
