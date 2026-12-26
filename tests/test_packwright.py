import json
import os
import tempfile
import unittest
import zipfile
from pathlib import Path

from packwright import modlist
from packwright.check import run_checks
from packwright.config import PackConfig
from packwright.curseforge import CurseForge
from packwright.lock import LockBuilder
from packwright.package import Packager


def fake_project(pid, title, files):
    return {'id': pid, 'title': title, 'files': files}


def fake_file(fid, name, uploaded, versions=('1.21.1', 'NeoForge', 'Client', 'Server'), type_='release'):
    return {
        'id': fid,
        'name': name,
        'uploaded_at': uploaded,
        'versions': list(versions),
        'filesize': 123,
        'type': type_,
    }


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        os.makedirs(os.path.join(self.root, 'pack/overrides/config'))
        os.makedirs(os.path.join(self.root, 'cache/cf'))
        Path(self.root, 'packwright.json').write_text(
            json.dumps(
                {
                    'name': 'Test Pack',
                    'slug': 'Test-Pack',
                    'version': '1.0',
                    'author': 'me',
                    'minecraft': '1.21.1',
                    'loader': 'neoforge',
                    'loaderVersion': '21.1.1',
                    'ownMods': ['build/own-*.jar'],
                }
            ),
            encoding='utf-8',
        )
        self.put('pack/overrides/config/a.toml', 'x=1')
        self.cache(
            'alpha',
            fake_project(
                10,
                'Alpha',
                [
                    fake_file(1, 'alpha-old.jar', '2025-01-01'),
                    fake_file(2, 'alpha-new.jar', '2026-01-01'),
                    fake_file(3, 'alpha-fabric.jar', '2027-01-01', versions=('1.21.1', 'Fabric')),
                    fake_file(4, 'alpha-1.20.jar', '2027-06-01', versions=('1.20.1', 'NeoForge')),
                ],
            ),
        )
        self.cache(
            'beta',
            fake_project(
                20, 'Beta', [fake_file(5, 'beta.jar', '2026-02-01', versions=('1.21.1', 'NeoForge', 'Client'))]
            ),
        )
        self.config = PackConfig.load(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, rel, text):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        Path(path).write_bytes(text if isinstance(text, bytes) else text.encode())

    def cache(self, slug, data):
        Path(self.root, 'cache/cf', f'{slug}.json').write_text(json.dumps(data), encoding='utf-8')

    def lock(self, mods_txt):
        self.put('pack/mods.txt', mods_txt)
        return LockBuilder(self.config, CurseForge(os.path.join(self.root, 'cache'), '1.21.1', 'NeoForge')).write()


class ModListTests(unittest.TestCase):
    def test_parses_comments_pins_and_rejects_duplicates(self):
        entries = modlist.parse('# c\n\nalpha core\nbeta qol 77\n')
        self.assertEqual([(e.slug, e.category, e.pin) for e in entries], [('alpha', 'core', None), ('beta', 'qol', 77)])
        with self.assertRaises(ValueError):
            modlist.parse('alpha core\nalpha qol\n')
        with self.assertRaises(ValueError):
            modlist.parse('alpha\n')


class LockTests(Base):
    def test_picks_newest_file_for_this_minecraft_version_and_loader(self):
        rows = self.lock('alpha core\n')
        self.assertEqual(rows[0]['fileID'], 2)  # not the newer Fabric or 1.20 files
        self.assertEqual(rows[0]['sides'], ['Client', 'Server'])

    def test_pin_is_honoured_and_a_bad_pin_is_an_error(self):
        self.assertEqual(self.lock('alpha core 1\n')[0]['fileID'], 1)
        with self.assertRaises(LookupError):
            self.lock('alpha core 3\n')  # file 3 is Fabric-only

    def test_mod_without_a_compatible_file_is_an_error(self):
        self.cache(
            'gamma', fake_project(30, 'Gamma', [fake_file(9, 'g.jar', '2026-01-01', versions=('1.20.1', 'Forge'))])
        )
        with self.assertRaises(LookupError):
            self.lock('gamma core\n')


class PackageTests(Base):
    def test_zip_has_manifest_modlist_overrides_and_own_jars_only(self):
        self.lock('alpha core\nbeta qol\n')
        self.put('build/own-1.0.jar', b'JAR')
        out = Packager(self.config).build()
        with zipfile.ZipFile(out) as z:
            names = set(z.namelist())
            manifest = json.loads(z.read('manifest.json'))
        self.assertEqual(
            names, {'manifest.json', 'modlist.html', 'overrides/config/a.toml', 'overrides/mods/own-1.0.jar'}
        )
        self.assertEqual(manifest['minecraft']['modLoaders'][0]['id'], 'neoforge-21.1.1')
        self.assertEqual([(f['projectID'], f['fileID']) for f in manifest['files']], [(10, 2), (20, 5)])

    def test_missing_own_jar_is_a_clear_error_unless_allowed(self):
        self.lock('alpha core\n')
        with self.assertRaises(FileNotFoundError):
            Packager(self.config).build()
        Packager(self.config).build(allow_missing_own_mods=True)


class CheckTests(Base):
    def test_detects_unlocked_mods_and_jars_in_overrides(self):
        self.lock('alpha core\n')
        self.put('pack/mods.txt', 'alpha core\nbeta qol\n')
        self.put('pack/overrides/mods/sneaky.jar', b'JAR')
        problems = run_checks(self.config)
        self.assertTrue(any("'beta'" in p for p in problems))
        self.assertTrue(any('sneaky.jar' in p for p in problems))

    def test_clean_pack_passes(self):
        self.lock('alpha core\nbeta qol\n')
        self.assertEqual(run_checks(self.config), [])


if __name__ == '__main__':
    unittest.main()
