"""`packwright build`: writes every generated file of a pack from its content."""

from packwright.integrations.mushoku_tensei.quest_content.quest_build import build_quests
from packwright.shared.pack_config import PackConfig


def run_build(config: PackConfig) -> int:
    """Builds each kind of content the pack has."""
    if config.path('content/quests').is_dir():
        print(build_quests(config))
    return 0
