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
    def parse(data: object) -> LandmarkSettings:
        """Reads the settings; raises ConfigError on a missing or unknown key or a value of the wrong kind."""
        required = ('places', 'monsterRadius', 'margin')
        optional = ('replaceable', 'released', 'mentions')
        if not isinstance(data, dict):
            raise ConfigError('packwright.json "landmarks" must be an object')
        missing = [key for key in required if key not in data]
        unknown = sorted(set(data) - set(required) - set(optional))
        if missing or unknown:
            raise ConfigError(f'packwright.json "landmarks": missing {missing}, unknown {unknown}')
        if not isinstance(data['places'], str) or not data['places'].strip():
            raise ConfigError('packwright.json "landmarks": places must be a folder name')
        for key in ('monsterRadius', 'margin'):
            if type(data[key]) is not int or data[key] < 0:
                raise ConfigError(f'packwright.json "landmarks": {key} must be a whole number, 0 or more')
        for key in optional:
            values = data.get(key, [])
            if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
                raise ConfigError(f'packwright.json "landmarks": {key} must be a list of texts')
        return LandmarkSettings(
            data['places'],
            data['monsterRadius'],
            data['margin'],
            *(tuple(data.get(key, ())) for key in optional),
        )
