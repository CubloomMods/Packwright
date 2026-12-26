"""The files under config/equivalent_access: their shapes and how they are written. The numbers come from the caller."""

import json
from collections.abc import Iterable
from pathlib import Path

from packwright.integrations.equivalent_access.generator_spec import GeneratorSpec


def generator(spec: GeneratorSpec) -> dict:
    """One generator in the form Equivalent Access reads it."""
    return {
        'id': spec.id,
        'name': spec.name,
        'icon': spec.icon,
        'baseCost': spec.base_cost,
        'incomePerMinute': spec.income_per_minute,
        'costGrowth': spec.cost_growth,
    }


def stat_milestone(
    milestone_id: str,
    stat: str,
    value: object,
    message: str,
    task: str | None,
    commands: list[str],
    knowledge: str | None = None,
) -> dict:
    """Reaching `value` of `stat` runs the commands, and can teach a knowledge set."""
    out = {'id': milestone_id, 'stat': stat, 'emc': value}
    if knowledge is not None:
        out['knowledge'] = knowledge
    return {**out, 'message': message, 'task': task, 'commands': commands}


def fact_milestone(milestone_id: str, requires: list, task: str | None, commands: list[str], message: str = '') -> dict:
    """Runs commands once the player's own data meets the conditions."""
    out = {'id': milestone_id, 'requires': requires, 'task': task, 'commands': commands}
    if message:
        out['message'] = message
    return out


def milestones(facts: dict | None, entries: list) -> dict:
    """The whole milestones.json: the player values to watch and what each one triggers."""
    return {'facts': facts, 'milestones': entries}


def summon(entities: list[str], no_loot: bool, cut_items: list[str], keep: float) -> dict:
    """summon.json: what may be summoned and what it drops less often."""
    return {
        'allowed': entities,
        'noLoot': no_loot,
        'lootCuts': [{'entities': entities, 'items': cut_items, 'keep': keep}],
    }


def locator(emc_cost: int, search_radius_chunks: int) -> dict:
    """What a compass search costs and how far it looks."""
    return {'emcCost': emc_cost, 'searchRadiusChunks': search_radius_chunks}


def income(base_emc_per_minute: int, interval_ticks: int) -> dict:
    """The EMC every player earns without generators, and how often it is paid."""
    return {'baseEmcPerMinute': base_emc_per_minute, 'intervalTicks': interval_ticks}


def chat_filters(hidden: list[str]) -> dict:
    """The chat lines Equivalent Access should hide from the player."""
    return {'hide': hidden}


def generators(specs: Iterable) -> dict:
    """The list of generators the player can buy."""
    return {'generators': [generator(s) for s in specs]}


def write(config_dir: Path, files: dict) -> None:
    """Writes each named config file into the mod's config folder, replacing it."""
    config_dir.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        with open(config_dir / name, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(content, f, indent=2)
