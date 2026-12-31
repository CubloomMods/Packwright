"""Containers and loot slots must agree."""

from packwright.core.constants.landmarks import CONTAINERS
from packwright.features.landmarks.model import Landmark, Template


class ContainerCheck:
    """Every loot position holds a container, and every container has loot."""

    def problems(self, landmark: Landmark, template: Template) -> list[str]:
        """Loot positions without a container, and containers without loot."""
        loot = {position for slot in landmark.loot for position in slot.positions}
        containers = {at for at, state in template.blocks.items() if state.name in CONTAINERS}
        found = [f'the loot position {list(at)} is not a container' for at in sorted(loot - containers)]
        found += [f'the container at {list(at)} has no loot' for at in sorted(containers - loot)]
        return found
