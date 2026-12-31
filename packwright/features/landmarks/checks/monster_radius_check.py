"""Places keep monsters away."""

from packwright.features.landmarks.model import Landmark, Template


class MonsterRadiusCheck:
    """A place must stop monsters spawning around it."""

    def __init__(self, radius: int) -> None:
        """Ask for `radius` blocks."""
        self.radius = radius

    def problems(self, landmark: Landmark, template: Template) -> list[str]:
        """Says when the radius differs."""
        if landmark.no_monster_spawns == self.radius:
            return []
        return [f'noMonsterSpawns is {landmark.no_monster_spawns}, not {self.radius}']
