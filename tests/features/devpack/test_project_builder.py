import os
import tempfile
import unittest
from pathlib import Path

from packwright.core.errors import DevpackError
from packwright.features.devpack.project import Project
from packwright.features.devpack.project_builder import ProjectBuilder


class ProjectBuilderTests(unittest.TestCase):
    """Class ProjectBuilder behaves correctly"""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        (self.root / 'gradlew').write_text('', encoding='utf-8')
        (self.root / 'gradlew.bat').write_text('', encoding='utf-8')
        self.project = Project('a', self.root, 'jar', 'libs/*.jar')
        self.calls: list = []

    def builder(self, code: int = 0) -> ProjectBuilder:
        """A builder whose Gradle ends with `code`."""

        def call(command: list, cwd: Path) -> int:
            """Notes the command and ends with `code`."""
            self.calls.append((command[1:], cwd))
            return code

        return ProjectBuilder(call)

    def jar(self, name: str, age: int) -> None:
        """A jar written `age` seconds after the start of time."""
        path = self.root / 'libs' / name
        path.parent.mkdir(exist_ok=True)
        path.write_text('', encoding='utf-8')
        os.utime(path, (age, age))

    def test_build_returns_the_newest_mod_jar(self) -> None:
        self.jar('mod-9.jar', 10)
        self.jar('mod-10.jar', 20)
        self.jar('mod-10-sources.jar', 30)
        self.assertEqual(self.builder().build(self.project).name, 'mod-10.jar')
        self.assertEqual(self.calls, [(['jar', '-q'], self.root)])

    def test_build_that_fails_is_refused(self) -> None:
        self.jar('mod.jar', 10)
        with self.assertRaisesRegex(DevpackError, 'failed'):
            self.builder(1).build(self.project)

    def test_build_that_leaves_no_jar_is_refused(self) -> None:
        with self.assertRaisesRegex(DevpackError, 'no jar'):
            self.builder().build(self.project)

    def test_build_without_a_wrapper_runs_nothing(self) -> None:
        with self.assertRaisesRegex(DevpackError, 'wrapper'):
            self.builder().build(Project('b', self.root / 'none', 'jar', '*.jar'))
        self.assertEqual(self.calls, [])


if __name__ == '__main__':
    unittest.main()
