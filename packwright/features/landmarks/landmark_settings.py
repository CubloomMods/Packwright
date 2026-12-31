"""What a pack says about its own places, under "landmarks" in packwright.json."""

from dataclasses import dataclass

from packwright.core.errors import ConfigError


@dataclass(frozen=True)
class LandmarkSettings:
    """The pack's folder of places and the numbers its rules ask for."""

    # The folder that holds one folder per place, relative to the pack.
    places: str
    # How far monsters must be kept from a place.
    monster_radius: int
    # How wide the flat strip round a building must be.
    margin: int
    # Blocks world generation replaces.
    replaceable: tuple[str, ...]
    # Ids worlds already know, which cannot change.
    released: tuple[str, ...]
    # Folders searched for leftover names after a rename.
    mentions: tuple[str, ...]

    @staticmethod
    def parse(data: dict) -> LandmarkSettings:
        """Reads the settings; raises ConfigError on a missing or unknown key."""
        required = ('places', 'monsterRadius', 'margin')
        optional = ('replaceable', 'released', 'mentions')
        missing = [key for key in required if key not in data]
        unknown = sorted(set(data) - set(required) - set(optional))
        if missing or unknown:
            raise ConfigError(f'packwright.json "landmarks": missing {missing}, unknown {unknown}')
        texts = [key for key in optional if not isinstance(data.get(key, []), list)]
        if texts:
            raise ConfigError(f'packwright.json "landmarks": {texts} must be lists')
        return LandmarkSettings(
            data['places'],
            data['monsterRadius'],
            data['margin'],
            *(tuple(data.get(key, ())) for key in optional),
        )
