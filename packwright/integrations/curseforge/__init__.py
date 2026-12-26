"""CurseForgeProjects lookups through the public CFWidget API (no API key), and downloads from its file host."""

from packwright.integrations.curseforge.curse_forge_downloads import CurseForgeDownloads
from packwright.integrations.curseforge.curse_forge_projects import CurseForgeProjects
from packwright.integrations.curseforge.web import read_url

__all__ = ['CurseForgeDownloads', 'CurseForgeProjects', 'read_url']
