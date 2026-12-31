"""The `packwright landmarks` commands."""

import argparse

from packwright.core.errors import InvalidDataError
from packwright.features.landmarks.check_place_id import check_place_id
from packwright.features.landmarks.checks import (
    AnchorCheck,
    BorderCheck,
    Checker,
    ContainerCheck,
    MonsterRadiusCheck,
    PlaceCheck,
    ReplaceableBlockCheck,
    ResidentCheck,
)
from packwright.features.landmarks.landmark_settings import LandmarkSettings
from packwright.features.landmarks.mentions import files_mentioning
from packwright.features.landmarks.recipe import Builder, RecipeFile
from packwright.features.landmarks.renamer import Renamer
from packwright.features.landmarks.shipper import Shipper
from packwright.integrations.minecraft.template_file import TemplateFile
from packwright.integrations.steadings.steadings_pack import SteadingsPack
from packwright.integrations.steadings.steadings_places import SteadingsPlaces
from packwright.shared.pack_config import PackConfig

NOT_CHECKED = 'Not checked: walking routes, holes, light, water, floating blocks, looks, and anything in game.'


def add_parser(commands: argparse._SubParsersAction) -> None:
    """Adds `landmarks` and its actions to the command line."""
    landmarks = commands.add_parser('landmarks', help='start, build, check, rename and ship places')
    actions = landmarks.add_subparsers(dest='action', required=True)
    new = actions.add_parser('new', help='start an empty place on flat ground')
    new.add_argument('id')
    new.add_argument('name')
    new.add_argument('--size', type=int, nargs=3, default=(16, 10, 16), metavar=('X', 'Y', 'Z'))
    build = actions.add_parser('build', help='build the places that have a recipe.json')
    build.add_argument('--check', action='store_true', help='write nothing; fail when a building differs')
    actions.add_parser('check', help='check every place; writes nothing')
    rename = actions.add_parser('rename', help='change a place id and ship')
    rename.add_argument('old')
    rename.add_argument('new')
    actions.add_parser('ship', help='copy every place into the pack')


def run_landmarks(config: PackConfig, args: argparse.Namespace) -> int:
    """Runs one action and returns the exit code."""
    settings = LandmarkSettings.parse(config.landmarks)
    templates = TemplateFile()
    places = SteadingsPlaces(config.path(settings.places), templates)
    layout = SteadingsPack(places, config.path(config.overrides))
    if args.action == 'new':
        check_place_id(args.id)
        if args.id in places.ids():
            raise InvalidDataError(f'the place "{args.id}" already exists')
        places.create(args.id, args.name, tuple(args.size), settings.monster_radius)
        print(f'started {settings.places}/{args.id}')
    elif args.action == 'build':
        return build(places, templates, args.check)
    elif args.action == 'check':
        checks: list[PlaceCheck] = [
            AnchorCheck(),
            BorderCheck(settings.margin),
            MonsterRadiusCheck(settings.monster_radius),
            ContainerCheck(),
            ResidentCheck(),
            ReplaceableBlockCheck(settings.replaceable),
        ]
        found = Checker(places, templates, checks).run()
        for place, problems in found.items():
            print(f'{place}: {"OK" if not problems else ""}')
            for problem in problems:
                print(f'  - {problem}')
        print(NOT_CHECKED)
        return 1 if any(found.values()) else 0
    elif args.action == 'rename':
        shipper = Shipper(places, layout)
        shipper.plan()  # a rename that could not be shipped must change nothing
        Renamer(places, layout, settings.released).rename(args.old, args.new)
        shipper.ship()
        print(f'renamed {args.old} to {args.new} and shipped')
        for path in files_mentioning([config.path(folder) for folder in settings.mentions], args.old):
            print(f'  still names "{args.old}": {path}')
    else:
        changed = Shipper(places, layout).ship()
        for path in changed:
            print('wrote' if path.is_file() else 'removed', path)
        print(f'shipped {len(places.ids())} places, {len(changed)} files changed')
    return 0


def build(places: SteadingsPlaces, templates: TemplateFile, check_only: bool) -> int:
    """Rebuilds each recipe; saves a building only when its blocks or entities differ."""
    different = []
    built_buildings = []
    recipes = RecipeFile(templates)
    for place in places.ids():
        template = places.load(place).template
        recipe = template.parent / 'recipe.json'
        if not recipe.is_file():
            continue
        built = Builder(recipes.read(recipe)).build()
        same = built == templates.read(template)
        print(f'{place}: {"matches its recipe" if same else "differs from its recipe"}')
        if not same:
            different.append(place)
            built_buildings.append((built, template))
    # Every recipe has built by now, so a broken one leaves all buildings as they were.
    if not check_only:
        for built, template in built_buildings:
            templates.write(built, template)
            print(f'saved {template}')
    return 1 if check_only and different else 0
