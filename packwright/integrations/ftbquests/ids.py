import hashlib


def hid(seed: str) -> str:
    """16-hex-digit object id. The top bit is cleared: FTB Quests parses ids typed in commands with signed Long.parseLong,
    so an id starting with 8..F is rejected and /ftbquests change_progress (used by our milestones) cannot find that quest."""
    value = int(hashlib.md5(('mineshoku:' + seed).encode()).hexdigest()[:16], 16) & 0x7FFFFFFFFFFFFFFF
    return '%016X' % value


def quest_id(chapter_key: str, quest_key: str) -> str:
    """The quest's FTB Quests id, the same on every build so player progress is kept."""
    return hid('quest:%s:%s' % (chapter_key, quest_key))
