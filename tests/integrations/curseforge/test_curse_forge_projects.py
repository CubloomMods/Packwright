import json
from pathlib import Path
from unittest import mock

from packwright.core.errors import InvalidDataError
from packwright.integrations.curseforge import CurseForgeProjects
from tests.features.pack.pack_fixture import PackFixture, fake_file, fake_project

READ_URL = 'packwright.integrations.curseforge.curse_forge_projects.read_url'


class CurseForgeProjectsTests(PackFixture):
    """Class CurseForgeProjects behaves correctly"""

    def projects(self, refresh: bool = False) -> CurseForgeProjects:
        """A lookup over the fixture's cache that does not wait between requests."""
        return CurseForgeProjects(Path(self.root, 'cache'), '1.21.1', 'NeoForge', 0, refresh=refresh)

    def test_info_without_refresh_uses_the_saved_answer(self) -> None:
        with mock.patch(READ_URL) as read_url:
            self.assertEqual(self.projects().info('alpha').title, 'Alpha')
        read_url.assert_not_called()

    def test_info_with_refresh_asks_once_and_saves_the_new_answer(self) -> None:
        answer = json.dumps(fake_project(10, 'Alpha 2', [fake_file(7, 'a.jar', '2027-01-01')])).encode()
        projects = self.projects(refresh=True)
        with mock.patch(READ_URL, return_value=answer) as read_url:
            self.assertEqual(projects.info('alpha').title, 'Alpha 2')
            self.assertEqual(projects.info('alpha').title, 'Alpha 2')
        read_url.assert_called_once()
        self.assertEqual(self.projects().info('alpha').title, 'Alpha 2')

    def test_info_with_a_bad_answer_raises_and_keeps_the_saved_one(self) -> None:
        with mock.patch(READ_URL, return_value=b'{"error": "in_queue"}'), self.assertRaises(InvalidDataError):
            self.projects(refresh=True).info('alpha')
        self.assertEqual(self.projects().info('alpha').title, 'Alpha')

    def test_info_with_a_version_that_is_not_text_raises(self) -> None:
        answer = fake_project(10, 'Alpha', [fake_file(7, 'a.jar', '2027-01-01', versions=(1, None))])
        with mock.patch(READ_URL, return_value=json.dumps(answer).encode()), self.assertRaises(InvalidDataError):
            self.projects(refresh=True).info('alpha')

    def test_pick_with_an_unknown_pin_says_how_to_look_again(self) -> None:
        projects = self.projects()
        with self.assertRaisesRegex(LookupError, '--refresh'):
            projects.pick(projects.info('alpha'), 99)
