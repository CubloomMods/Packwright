"""Mineshoku's book items, as shop icons."""


def spell_tome(spell: dict) -> dict:
    """The tome of one spell, used as a shop icon."""
    return {'id': 'mushoku_tensei:spell_tome', 'count': 1, 'components': {'mushoku_tensei:spell': spell}}


def treatise(school: str, tier: int) -> dict:
    """The study book of a school and tier, used as a shop icon."""
    return {
        'id': 'mushoku_tensei:treatise',
        'count': 1,
        'components': {'mushoku_tensei:school': school, 'mushoku_tensei:tier': tier},
    }
