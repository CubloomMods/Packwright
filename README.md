# Packwright

Build **CurseForge modpacks** from a plain-text mod list. Packwright resolves every mod to an **exact pinned file**, writes a lock file, and builds the CurseForge ZIP (`manifest.json` + `modlist.html` + `overrides/`). It **never redistributes third-party jars**: CurseForge downloads them when someone imports the pack.

Pure Python (3.15+). The pack commands use the standard library only; painting quest art needs the `art` extra (Pillow).

Packwright also holds the pack engine: quest books, the EMC economy, shops, test instances and one integration per mod.

## Why
- The mod list is one human-edited file; the lock file is generated, so builds are reproducible.
- Pinned `projectID` + `fileID` for every mod, with optional manual pins.
- A `check` command catches the mistakes that break or get a pack rejected (a mod missing from the lock, a stray jar in `overrides/`).
- Your own companion mods can ship in the pack: list a build output pattern in `ownMods` and the jar is added to the ZIP without ever living in your source tree.

## Quick start
```
pip install -e .             # from a checkout of this repo
cd my-pack
packwright init              # writes packwright.json and pack/mods.txt
packwright resolve jei jade  # see which file would be locked
packwright lock              # pack/mods.lock.json
packwright check
packwright package           # dist/<slug>-<version>.zip
```

### Commands
| Command | What it does |
|---|---|
| `update` | Moves the Packwright commit recorded in the pack's `pyproject.toml` to the head of `main`, or of `[tool.packwright] branch`, and prints the command that reinstalls it. Refuses a branch that does not contain the recorded commit; `--force` allows it, as after a squash or rebase merge. |
| `init` | Writes a sample `packwright.json` and `pack/mods.txt` (never overwrites). |
| `resolve <mod...>` | Looks mods up on CurseForge (via the public CFWidget API, no key) and prints the file that would be locked. Fails if any mod cannot be resolved. |
| `lock` | Resolves the mod list into the lock file: newest release for your Minecraft version and loader, or the file you pinned. |
| `fetch` | Downloads the locked jars into `cache/jars` for **local testing only**. |
| `package` | Runs `check`, then builds the ZIP. `ownMods` jars go to `overrides/mods`. |
| `inventory` | Writes a Markdown mod inventory grouped by category. |
| `check` | Verifies mod list, lock file and overrides agree, pins and categories included; flags jars in `overrides/`. |
| `landmarks ...` | Starts, builds, checks, renames and ships places; see [Landmarks](#landmarks). |

### Landmarks
A place is a folder with a `landmark.json` (Steadings), its building (`.nbt`), its `loot/` tables and, optionally, a `recipe.json`.

| Command | What it does |
|---|---|
| `landmarks new <id> <name>` | Starts an empty place on flat ground. |
| `landmarks build [--check]` | Builds each place that has a recipe; `--check` only compares. |
| `landmarks check` | Reports anchors, flat edges, monster radius, chests, residents and replaceable blocks. |
| `landmarks rename <old> <new>` | Changes an id in folders, files and loot ids, ships, and lists text still naming it. |
| `landmarks ship` | Copies every place into the pack's `config/steadings`. |

A pack sets them up in `packwright.json`:

```json
"landmarks": {
  "places": "docs/design/places",
  "monsterRadius": 48,
  "margin": 2,
  "replaceable": ["minecraft:stone"],
  "released": [],
  "mentions": ["tools", "tests"]
}
```

A recipe is a list of steps, applied in order:

```json
{"steps": [
  {"part": "parts/house.nbt", "at": [0, 0, 0]},
  {"margin": {"width": 2, "block": "minecraft:grass_block", "properties": {"snowy": "false"}}},
  {"fill": {"from": [3, 0, 0], "to": [5, 0, 1], "block": "minecraft:gravel"}}
]}
```

A part may not overlap an earlier one unless its step has `"over": true`.

### The mod list
```
# slug-or-projectId  category  [pinnedFileId]
jei qol
create-mod 12345 987654     # numeric project ids work; the third column pins one file
```
Use the numeric project id when a slug does not resolve.

Lookups are saved in `cache/cf/` and reused. Add `--refresh` to `resolve` or `lock` to ask again and see newer files.

### packwright.json
See [examples/packwright.json](examples/packwright.json). Keys: `name`, `slug`, `version`, `author`, `minecraft`, `loader` (`neoforge`, `forge`, `fabric`, `quilt`), `loaderVersion`, paths (`modList`, `lockFile`, `overrides`, `cache`, `dist`), `ownMods` (glob patterns, relative to the pack folder), `categories` (descriptions used by `inventory`).

## Tests
```
python -m unittest discover -s tests -t .
```
The tests use fake CurseForge data and never touch the network.

## Limits
- Looks up files through CFWidget, a third-party mirror of CurseForge project data. If it is down or missing a project, `lock` fails for that mod.
- It builds CurseForge-format packs only (no Modrinth `.mrpack` yet).

## License
MIT. See [LICENSE](LICENSE).
