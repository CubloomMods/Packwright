import json
import zipfile
from pathlib import Path

from packwright.core.errors import PackwrightError
from packwright.features.pack.packager import Packager
from tests.features.pack.pack_fixture import PackFixture


class PackageTests(PackFixture):
    """Class Package behaves correctly"""

    def test_zip_has_manifest_modlist_overrides_and_own_jars_only(self) -> None:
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

    def test_missing_own_jar_is_a_clear_error_unless_allowed(self) -> None:
        self.lock('alpha core\n')
        with self.assertRaises(FileNotFoundError):
            Packager(self.config).build()
        Packager(self.config).build(allow_missing_own_mods=True)

    def test_build_with_a_stale_lock_raises_and_writes_no_zip(self) -> None:
        self.lock('alpha core\n')
        self.put('pack/mods.txt', 'alpha core\nbeta qol\n')
        with self.assertRaises(PackwrightError):
            Packager(self.config).build(allow_missing_own_mods=True)
        self.assertFalse(Path(self.root, 'dist').exists())
