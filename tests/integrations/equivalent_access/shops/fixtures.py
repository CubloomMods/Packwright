from packwright.integrations.equivalent_access import shops


def empty_shop(facts: dict | None = None) -> object:
    return shops.shop(shop_id='s', title='T', icon='i', order=1, categories=[], entries=[], facts=facts)
