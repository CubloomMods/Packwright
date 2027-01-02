"""Writes a pack's economy from its content files: values, schools, compasses, Bestiary, Chronicle and rewards."""

import json

from packwright.core.content_file import read_json
from packwright.integrations.equivalent_access import config_files
from packwright.integrations.equivalent_access.bestiary_files import bestiary_files
from packwright.integrations.equivalent_access.stories_file import stories_file
from packwright.integrations.mushoku_tensei.economy_content import owned_folders, skill_icons
from packwright.integrations.mushoku_tensei.economy_content.compass_list import compass_file
from packwright.integrations.mushoku_tensei.economy_content.creature_list import creatures
from packwright.integrations.mushoku_tensei.economy_content.item_values import item_values
from packwright.integrations.mushoku_tensei.economy_content.magic_schools import pictures, school_files, taught
from packwright.integrations.mushoku_tensei.economy_content.reward_list import rewards
from packwright.integrations.mushoku_tensei.economy_content.story_list import stories
from packwright.integrations.mushoku_tensei.quest_content.story_book import StoryBook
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
    effect_file = folder / 'spell_effects.json'
    effects = read_json(effect_file) if effect_file.is_file() else {}
    school_content = school_files(schools, values['tomes']['byRank'], spells, names, effects)
    models = skill_icons.model_files(pictures(schools, spells))
    places = config.path(config.landmarks.get('places', 'places'))
    compasses = compass_file(read_json(folder / 'compasses.json'), places)
    bestiary = read_json(folder / 'bestiary.json')
    creature_files = bestiary_files(bestiary['mod'], creatures(bestiary))
    chronicle = read_json(folder / 'chronicle.json')
    story_file = stories_file(stories(chronicle), chronicle['removed'])
    given = read_json(folder / 'rewards.json')
    quests = config.path('content/quests')
    book = StoryBook.load(quests) if quests.is_dir() else None
    reward_file = rewards(given, taught(schools, spells), book)
    knowledge_sets = given['knowledgeSets']

    # Everything has been read and built, so a mistake in the content leaves the last build as it was.
    owned_folders.clear(overrides)
    config_files.write(mod_config / 'economy' / 'values', {values['file']: content})
    config_files.write(mod_config / 'skills', school_content)
    skill_icons.write(models, overrides / 'kubejs' / 'assets')
    config_files.write(mod_config / 'compasses', {'places.json': compasses})
    for sub_folder, files in creature_files.items():
        config_files.write(mod_config / 'bestiary' / sub_folder, files)
    config_files.write(mod_config / 'chronicle', {'stories.json': story_file})
    config_files.write(mod_config / 'rewards', {'rewards.json': reward_file, 'knowledge_sets.json': knowledge_sets})

    entries = content['values']
    assert isinstance(entries, dict)
    return f'{len(entries)} item values'
