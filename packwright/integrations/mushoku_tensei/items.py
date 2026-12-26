"""Mineshoku's book items, as shop icons."""


def spell_tome(spell: dict) -> dict:
    """A tome of one spell."""
    return {'id': 'mushoku_tensei:spell_tome', 'count': 1, 'components': {'mushoku_tensei:spell': spell}}


def treatise(school: str, tier: int) -> dict:
    """A treatise of a school and tier."""
    return {
        'id': 'mushoku_tensei:treatise',
        'count': 1,
        'components': {'mushoku_tensei:school': school, 'mushoku_tensei:tier': tier},
    }
