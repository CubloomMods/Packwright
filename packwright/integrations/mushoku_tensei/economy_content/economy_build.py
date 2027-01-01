"""Writes a pack's values, skill schools and their pictures from its content files."""

import json

from packwright.core.content_file import read_json
from packwright.integrations.equivalent_access import config_files
from packwright.integrations.mushoku_tensei.economy_content import skill_icons
from packwright.integrations.mushoku_tensei.economy_content.item_values import item_values
from packwright.integrations.mushoku_tensei.economy_content.magic_schools import pictures, school_files
from packwright.shared.pack_config import PackConfig


def build_economy(config: PackConfig) -> str:
    """Writes the files into the overrides and returns what was written."""
    folder = config.path('content/economy')
    values = read_json(folder / 'values.json')
    schools = read_json(folder / 'schools.json')
    spells = json.loads(config.path('data/spells.json').read_text(encoding='utf-8'))
    names = json.loads(config.path('data/spell_names.json').read_text(encoding='utf-8'))
    overrides = config.path(config.overrides)
    mod_config = overrides / 'config' / 'equivalent_access'

    content = item_values(values, read_json(folder / 'gear.json'), spells)
    config_files.write(mod_config / 'economy' / 'values', {values['file']: content})
    config_files.write(mod_config / 'skills', school_files(schools, values['tomes']['byRank'], spells, names))
    models = skill_icons.model_files(pictures(schools, spells))
    skill_icons.write(models, overrides / 'kubejs' / 'assets')
    entries = content['values']
    assert isinstance(entries, dict)
    return f'{len(entries)} item values'
