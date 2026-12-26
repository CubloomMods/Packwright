"""Equivalent Access shop files. Each kind of row has its own key order, which the committed files keep."""

import json
from collections.abc import Sequence
from pathlib import Path


def library_entry(
    *,
    entry_id: str,
    category: str,
    name: str,
    note: str,
    details: list[str],
    price: float,
    stack: dict,
    commands: list[str],
    requires: list,
) -> dict:
    """A shop row that sells one spell, once."""
    return {
        'id': entry_id,
        'category': category,
        'name': name,
        'note': note,
        'details': details,
        'price': price,
        'limit': 1,
        'stack': stack,
        'commands': commands,
        'requires': requires,
    }


def study_entry(
    *,
    entry_id: str,
    category: str,
    name: str,
    note: str,
    details: list[str],
    price: dict,
    stack: dict,
    commands: list[str],
    requires: list,
    verify: list,
) -> dict:
    """A shop row that sells the Knowledge still missing for a spell rank."""
    return {
        'id': entry_id,
        'category': category,
        'name': name,
        'note': note,
        'limit': 0,
        'details': details,
        'price': price,
        'stack': stack,
        'commands': commands,
        'requires': requires,
        'verify': verify,
    }


def per_missing_price(amount: float, fact: str, target: str) -> dict:
    """A price charged for each point of `fact` still missing up to `target`."""
    return {'perMissing': amount, 'fact': fact, 'target': target}


def training_entry(
    *,
    entry_id: str,
    category: str,
    name: str,
    note: str,
    price: float,
    unlock_stat: str,
    unlock_value: int,
    details: list[str],
    stack: dict,
) -> dict:
    """A shop row that sells a summoning sigil after the player has beaten the creature."""
    return {
        'id': entry_id,
        'category': category,
        'name': name,
        'note': note,
        'limit': 0,
        'price': price,
        'unlock': {'stat': unlock_stat, 'value': unlock_value},
        'details': details,
        'stack': stack,
    }


def locator_entry(*, entry_id: str, category: str, name: str, note: str, price: float, stack: dict) -> dict:
    """A shop row that sells a lost compass again."""
    return {
        'id': entry_id,
        'category': category,
        'name': name,
        'note': note,
        'limit': 0,
        'price': price,
        'details': [],
        'stack': stack,
    }


def category(category_id: str, name: str, icon: str) -> dict:
    """One tab of a shop screen."""
    return {'id': category_id, 'name': name, 'icon': icon}


def shop(
    *, shop_id: str, title: str, icon: str, order: int, categories: Sequence, entries: list, facts: dict | None = None
) -> dict:
    """A whole shop, in the order of fields Equivalent Access expects."""
    head = {'id': shop_id, 'title': title, 'icon': icon, 'order': order}
    if facts is not None:
        head['facts'] = facts
    return {**head, 'categories': categories, 'entries': entries}


def write_shop(config_dir: Path, content: dict) -> None:
    """Writes the shop to shops/<id>.json in the mod's config folder."""
    out = config_dir / 'shops'
    out.mkdir(parents=True, exist_ok=True)
    (out / (content['id'] + '.json')).write_text(json.dumps(content, indent=1), encoding='utf-8', newline='\n')
