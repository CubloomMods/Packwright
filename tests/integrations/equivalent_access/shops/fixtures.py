from packwright.integrations.equivalent_access import shops


def empty_shop(facts: dict | None = None) -> object:
    """A shop with no rows, with or without the player values it reads."""
    return shops.shop(shop_id='s', title='T', icon='i', order=1, categories=[], entries=[], facts=facts)
