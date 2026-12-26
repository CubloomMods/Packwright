import json
import tempfile
import unittest
from pathlib import Path

from packwright.features.testing import instance as I
from packwright.features.testing.instance import (
    ProcessInfo,
    parse_process_json,
)


class ProcessTests(unittest.TestCase):
    """Class Process behaves correctly"""

    CLIENT = ProcessInfo(
        10, 'javaw.exe', r'javaw.exe -cp x --gameDir C:\Projects\Pack\test\client\mc --username DevTester'
    )
    SERVER = ProcessInfo(
        11, 'java.exe', 'java.exe @user_jvm_args.txt @libraries/net/neoforged/neoforge/21.1.268/win_args.txt nogui'
    )
    OTHER = ProcessInfo(12, 'javaw.exe', r'javaw.exe --gameDir C:\Users\me\AppData\Roaming\.minecraft')
    NOTJAVA = ProcessInfo(13, 'notepad.exe', r'notepad.exe C:\Projects\Pack\test\client\notes.txt')

    def test_client_is_found_by_its_folder_regardless_of_slashes_and_case(self) -> None:
        folder = (
            Path(tempfile.gettempdir()).resolve() / 'Pack' / 'test' / 'client'
        )  # absolute on Windows and Linux alike
        for spelled in (str(folder).replace('/', '\\').upper(), str(folder).replace('\\', '/').lower()):
            client = ProcessInfo(10, 'javaw.exe', 'javaw.exe -cp x --gameDir %s --username DevTester' % spelled)
            found = I.java_processes_in(folder, [client, self.OTHER, self.NOTJAVA])
            self.assertEqual([p.pid for p in found], [10], spelled)

    def test_a_players_own_minecraft_is_never_matched(self) -> None:
        self.assertEqual(I.java_processes_in(Path('C:/Projects/Pack/test/client'), [self.OTHER]), [])

    def test_server_is_found_even_though_its_folder_is_not_on_the_command_line(self) -> None:
        self.assertEqual([p.pid for p in I.dedicated_servers([self.CLIENT, self.SERVER, self.OTHER])], [11])

    def test_parse_process_json_handles_one_many_and_none(self) -> None:
        one = json.dumps({'ProcessId': 5, 'Name': 'java.exe', 'CommandLine': None})
        self.assertEqual(parse_process_json(one), [ProcessInfo(5, 'java.exe', '')])
        self.assertEqual(
            len(parse_process_json(json.dumps([{'ProcessId': 1, 'Name': 'a', 'CommandLine': 'b'}] * 3))), 3
        )
        self.assertEqual(parse_process_json(''), [])

    def test_the_real_process_list_works_and_contains_this_python(self) -> None:
        names = {p.name.lower() for p in I.list_processes()}
        self.assertTrue(any(n.startswith('python') for n in names))
