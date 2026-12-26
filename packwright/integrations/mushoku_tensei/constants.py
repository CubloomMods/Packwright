"""Named constants of this area."""

PLAYER = 'execute as %player% run '

DRAGON_BONE = 'mushoku_tensei:dragon_bone'
BONES_PER_KILL = 2.0  # 1 + nextInt(3)
VANILLA_LESSER_STONE_CHANCE = 0.05

PREFIX = 'data/mushoku_tensei/loot_table/entities/'

JAR_PATTERN = '*mineshoku*.jar'  # how the dumps find the mod in cache/jars

CLASS = 'com/finndoesminecraft/mushokutensei/monster/MonsterKind'

MINESHOKU_FILE = 'mineshoku-0.2.0-alpha-m421.jar'  # the build these numbers were read from; test_native_rules fails when the pin moves
MAGIC_ATTACHMENT = 'neoforge:attachments."mushoku_tensei:magic"'
ORIGIN_ATTACHMENT = 'neoforge:attachments."mushoku_tensei:origin"'
MANALESS_ORIGIN = 2  # `Origin.TRANSPORTED`: cannot cast or awaken
# Not modelled: four races cannot use a rank above their cap (Beastfolk Dedorudian and Adorudian and Demon Ogre above Intermediate, Demon
# Superd above Advanced; `Race.Traits.magicRankCap`). A shop `lacks` condition would read as "already owned", so the Library only says so.
RACE_CAP_NOTE = 'Some races cannot use ranks above Intermediate or Advanced.'
TOUKI_ATTACHMENT = 'neoforge:attachments."mushoku_tensei:touki"'
SWORD_ATTACHMENT = 'neoforge:attachments."mushoku_tensei:sword"'

ICON_TIERS = 5  # Mineshoku treatises come in five tiers; higher ranks show the last
