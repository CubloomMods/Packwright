"""Turns a CFWidget answer into typed values, so a bad answer fails where it enters."""

import json

from packwright.core.errors import InvalidDataError
from packwright.features.pack.mod_file import ModFile
from packwright.features.pack.mod_project import ModProject


def parse_project(body: bytes) -> ModProject:
    """The project in an answer; raises if it is not one, such as CFWidget still fetching it."""
    try:
        data = json.loads(body)
        project_id, title = data['id'], data['title']
        files = tuple(_parse_file(f) for f in data['files'])
    except (ValueError, KeyError, TypeError) as error:
        raise InvalidDataError(f'not a CurseForge project answer: {body[:120]!r}') from error
    if not isinstance(project_id, int) or not isinstance(title, str):
        raise InvalidDataError(f'not a CurseForge project answer: {body[:120]!r}')
    return ModProject(project_id, title, files)


def _parse_file(data: dict[str, object]) -> ModFile:
    """One file of the answer; raises TypeError or KeyError if a value is missing or of the wrong kind."""
    file_id, name, uploaded = data['id'], data['name'], data['uploaded_at']
    versions, size, type_ = data['versions'], data['filesize'], data['type']
    if not (
        isinstance(file_id, int)
        and isinstance(name, str)
        and isinstance(uploaded, str)
        and isinstance(versions, list)
        and all(isinstance(version, str) for version in versions)
        and isinstance(size, int)
        and isinstance(type_, str)
    ):
        raise TypeError(f'bad file entry {file_id!r}')
    return ModFile(file_id, name, uploaded, tuple(versions), size, type_)
