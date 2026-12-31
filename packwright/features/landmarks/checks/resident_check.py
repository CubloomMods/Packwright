"""Residents need somewhere to stand."""

from packwright.core.constants.landmarks import AIR, PASSABLE
from packwright.features.landmarks.model import Landmark, Template


class ResidentCheck:
    """Each resident stands on a block, with room for its body and head."""

    def problems(self, landmark: Landmark, template: Template) -> list[str]:
        """Residents inside a block, or over air or an unlisted position, where the world could hold anything."""
        found = []
        for slot in landmark.residents:
            for x, y, z in slot.positions:
                body = (template.block((x, y, z)), template.block((x, y + 1, z)))
                floor = template.block((x, y - 1, z))
                if not all(self.open(state.name if state else AIR) for state in body):
                    found.append(f'{slot.name} at {[x, y, z]} stands inside a block')
                elif floor is None or floor.name == AIR:
                    found.append(f'{slot.name} at {[x, y, z]} has no floor')
        return found

    def open(self, name: str) -> bool:
        """Whether a body can be in this block."""
        return name in PASSABLE or name.endswith('_carpet')
