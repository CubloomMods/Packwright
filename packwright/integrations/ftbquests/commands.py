"""FTB Quests commands."""


def complete_quest(quest_id: str) -> str:
    """The command that completes a quest for the player."""
    return 'ftbquests change_progress %%player%% complete %s' % quest_id
