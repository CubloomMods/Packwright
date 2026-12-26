"""The files under config/equivalent_access: their shapes and how they are written. The numbers come from the caller."""

import json
from collections.abc import Iterable
from pathlib import Path
from typing import Protocol


class GeneratorSpec(Protocol):
    """A virtual generator as a pack declares it."""

    id: str
    name: str
    icon: str
    base_cost: int
    income_per_minute: float
    cost_growth: float


def generator(spec: GeneratorSpec) -> dict:
    """One entry of generators.json."""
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
    """A milestone that completes when its conditions hold."""
    out = {'id': milestone_id, 'requires': requires, 'task': task, 'commands': commands}
    if message:
        out['message'] = message
    return out


def milestones(facts: dict | None, entries: list) -> dict:
    return {'facts': facts, 'milestones': entries}


def summon(entities: list[str], no_loot: bool, cut_items: list[str], keep: float) -> dict:
    """summon.json: what may be summoned and what it drops less often."""
    return {
        'allowed': entities,
        'noLoot': no_loot,
        'lootCuts': [{'entities': entities, 'items': cut_items, 'keep': keep}],
    }


def locator(emc_cost: int, search_radius_chunks: int) -> dict:
    """locator.json."""
    return {'emcCost': emc_cost, 'searchRadiusChunks': search_radius_chunks}


def income(base_emc_per_minute: int, interval_ticks: int) -> dict:
    """income.json."""
    return {'baseEmcPerMinute': base_emc_per_minute, 'intervalTicks': interval_ticks}


def chat_filters(hidden: list[str]) -> dict:
    """chat_filters.json."""
    return {'hide': hidden}


def generators(specs: Iterable) -> dict:
    """generators.json."""
    return {'generators': [generator(s) for s in specs]}


def write(config_dir: Path, files: dict) -> None:
    """Write each named file into the config folder."""
    config_dir.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        with open(config_dir / name, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(content, f, indent=2)
