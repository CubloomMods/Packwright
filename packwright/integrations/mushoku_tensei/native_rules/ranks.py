from packwright.integrations.mushoku_tensei.native_rules.native_rank import NativeRank

NATIVE_RANKS = (
    NativeRank('elementary', 0, 10, 0),
    NativeRank('intermediate', 25, 40, 40),
    NativeRank('advanced', 100, 100, 120),
    NativeRank('saint', 250, 300, 250),
    NativeRank('king', 500, 600, 600),
    NativeRank('emperor', 1_000, 1_000, 1_200),
    NativeRank('god', 2_000, 2_000, 2_500),
)


TOUKI_FIELDS = ('conditioning', 'discipline', 'proficiency', 'active')  # the numbers Mineshoku saves for Battle Aura


# The nine schools a player can study (Mineshoku's tenth, dragon magic, is special and locked).
NORMAL_SCHOOLS = ('water', 'fire', 'earth', 'wind', 'healing', 'detoxification', 'barrier', 'summoning', 'unique')
