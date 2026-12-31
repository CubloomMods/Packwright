"""Runs every check on every place."""

from collections.abc import Sequence

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.checks.place_check import PlaceCheck
from packwright.features.landmarks.ports import PlaceSource, TemplateStore


class Checker:
    """Checks the approved places. It reads and never writes."""

    def __init__(self, places: PlaceSource, templates: TemplateStore, checks: Sequence[PlaceCheck]) -> None:
        """Run `checks` on what `places` holds."""
        self.places = places
        self.templates = templates
        self.checks = checks

    def run(self) -> dict[str, list[str]]:
        """Each place with its problems."""
        found = {}
        for place in self.places.ids():
            try:
                landmark = self.places.load(place)
                template = self.templates.read(landmark.template)
            except InvalidDataError as error:
                found[place] = [str(error)]
                continue
            found[place] = [problem for check in self.checks for problem in check.problems(landmark, template)]
        return found
