import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from packwright.core.errors import DevpackError, InstanceRunningError, MissingJarError
from packwright.features.devpack.devpack import Devpack
from packwright.features.devpack.project import Project
from packwright.features.pack.mod_file import ModFile
from packwright.features.pack.mod_project import ModProject
from packwright.features.testing.instance import GameInstance
from packwright.flavour_run import FlavourRun, build_devpack, run_devpack


def jar(path: Path, mod: str) -> Path:
    """A jar that says it holds this mod."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, 'w') as archive:
        archive.writestr('META-INF/neoforge.mods.toml', f'[[mods]]\nmodId = "{mod}"\n')
    return path


def repository() -> mock.Mock:
    """Knows every mod: one file each, named after it."""
    fake = mock.Mock()
    fake.info.side_effect = lambda slug: ModProject(len(slug), slug, ())
    fake.pick.side_effect = lambda project, pin=None: ModFile(
        pin or 1, f'{project.title}.jar', '2027-01-01', ('Client',), 2, 'release'
    )
    return fake


class FlavourRunTests(unittest.TestCase):
    """Class FlavourRun behaves correctly"""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()
        self.write('devpack.json', {'minecraft': '1.21.1', 'loader': '21.1.1'})
        self.write('flavours/plus.json', {'mods': ['jei', 'jade@7']})
        self.repository = repository()
        self.builder = mock.Mock()

    def write(self, relative: str, content: object) -> None:
        """A JSON file of the scratch devpack."""
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(content), encoding='utf-8')

    def run_of(self, name: str = 'plus', build_pack: mock.Mock | None = None) -> FlavourRun:
        """The flavour, with everything outside faked."""
        devpack = Devpack.load(self.root)
        return FlavourRun(
            devpack,
            devpack.flavour(name),
            lambda config, refresh: self.repository,
            mock.Mock(**{'download.return_value': b'ok'}),
            self.builder,
            build_pack or mock.Mock(),
        )

    def prepare(self, run: FlavourRun, **options: object) -> int:
        """Fills the game folder while no game runs."""
        client = GameInstance(run.layout(), run.folder, 'client', lambda: [])
        return run.prepare(client=client, **options)

    def test_prepare_fills_the_flavours_own_folder(self) -> None:
        self.write('overrides/plus/config/a.json', {})
        run = self.run_of()
        self.assertEqual(self.prepare(run), 2)
        game = self.root / 'run' / 'plus' / 'mc'
        self.assertEqual(sorted(file.name for file in (game / 'mods').iterdir()), ['jade.jar', 'jei.jar'])
        self.assertTrue((game / 'config' / 'a.json').is_file())
        self.assertIn('jade dev 7', (self.root / 'run' / 'plus' / 'mods.txt').read_text(encoding='utf-8'))

    def test_prepare_picks_again_only_for_a_changed_list_or_refresh(self) -> None:
        self.prepare(self.run_of())
        self.prepare(self.run_of())
        self.assertEqual(self.repository.info.call_count, 2)
        self.prepare(self.run_of(), refresh=True)
        self.assertEqual(self.repository.info.call_count, 4)
        self.write('flavours/plus.json', {'mods': ['jei']})
        self.assertEqual(self.prepare(self.run_of()), 1)
        self.assertEqual(self.repository.info.call_count, 5)

    def test_prepare_adds_a_built_mod_and_drops_the_modpacks_older_copy(self) -> None:
        pack = self.root / 'pack-repo'
        jar(pack / 'cache' / 'own' / 'old.jar', 'mine')
        self.write(
            'pack-repo/packwright.json', {'name': 'p', 'slug': 'p', 'version': '1', 'ownMods': ['cache/own/*.jar']}
        )
        self.write('pack-repo/pack/mods.lock.json', [])
        self.write('pack-repo/pack/overrides/a.txt', 'a')
        self.write('flavours/pack.json', {'extends': 'pack-repo', 'with': ['mine']})
        self.write(
            'devpack.json',
            {'minecraft': '1.21.1', 'loader': '21.1.1', 'projects': {'mine': {'path': '.', 'task': 'jar', 'jar': 'x'}}},
        )
        self.builder.build.return_value = jar(self.root / 'built' / 'new.jar', 'mine')
        build_pack = mock.Mock()
        run = self.run_of('pack', build_pack)
        self.prepare(run)
        self.assertEqual([file.name for file in (run.folder / 'mc' / 'mods').iterdir()], ['new.jar'])
        self.assertTrue((run.folder / 'mc' / 'a.txt').is_file())
        build_pack.assert_called_once()
        self.assertEqual(self.builder.build.call_args.args[0], Project('mine', self.root, 'jar', 'x'))

    def test_prepare_while_the_game_runs_changes_nothing(self) -> None:
        run = self.run_of()
        client = mock.Mock()
        client.ensure_stopped.side_effect = InstanceRunningError('running')
        with self.assertRaises(InstanceRunningError):
            run.prepare(client=client)
        self.assertFalse(run.folder.exists())
        self.builder.build.assert_not_called()

    def test_prepare_with_a_failed_download_is_refused(self) -> None:
        run = self.run_of()
        run.downloader = mock.Mock()
        run.downloader.download.side_effect = OSError('offline')
        with self.assertRaises(MissingJarError):
            self.prepare(run)

    def test_run_devpack_without_a_name_uses_the_default(self) -> None:
        self.write('devpack.json', {'minecraft': '1.21.1', 'loader': '21.1.1', 'default': 'plus'})
        call = mock.Mock(return_value=0)
        with mock.patch.object(FlavourRun, 'prepare', return_value=0):
            run_devpack(str(self.root), call=call, find=lambda: ['pmc'])
        self.assertEqual(call.call_args.kwargs['cwd'], self.root / 'run' / 'plus')

    def test_run_devpack_without_a_name_or_default_is_refused(self) -> None:
        with self.assertRaisesRegex(DevpackError, 'default'):
            run_devpack(str(self.root), find=lambda: ['pmc'])

    def test_build_devpack_builds_only_the_mods_of_the_default_flavour(self) -> None:
        project = {'path': '.', 'task': 'jar', 'jar': 'x'}
        self.write(
            'devpack.json',
            {'minecraft': '1.21.1', 'loader': '21.1.1', 'default': 'own', 'projects': {'a': project, 'b': project}},
        )
        self.write('flavours/own.json', {'with': ['b']})
        self.assertEqual(build_devpack(str(self.root), self.builder), 0)
        self.assertEqual([call.args[0].name for call in self.builder.build.call_args_list], ['b'])

    def test_run_devpack_starts_the_flavours_folder_with_the_shared_download(self) -> None:
        call = mock.Mock(return_value=3)
        with mock.patch.object(FlavourRun, 'prepare', return_value=0):
            self.assertEqual(run_devpack(str(self.root), 'plus', call=call, find=lambda: ['pmc']), 3)
        command = call.call_args.args[0]
        self.assertEqual(command[2], str(self.root / 'cache' / 'minecraft'))
        self.assertIn(str(self.root / 'run' / 'plus' / 'mc'), command)
        self.assertEqual(call.call_args.kwargs['cwd'], self.root / 'run' / 'plus')


if __name__ == '__main__':
    unittest.main()
