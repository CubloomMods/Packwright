"""Names of the files and folders of a development pack."""

FILE = 'devpack.json'
FOLDER = 'devpack'
FLAVOURS = 'flavours'
OVERRIDES = 'overrides'
RUN = 'run'
CACHE = 'cache'
MOD_CATEGORY = 'dev'
# Jars Gradle writes beside the mod that the game must not load.
NOT_THE_MOD = ('-sources.jar', '-javadoc.jar', '-dev.jar')
# Where a jar says which mods are in it, newest form first.
MOD_METADATA = ('META-INF/neoforge.mods.toml', 'META-INF/mods.toml')
