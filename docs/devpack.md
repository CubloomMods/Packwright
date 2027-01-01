# Devpacks

Small packs for testing mods, started with `packwright play <flavour>`.

## Files

```text
devpack/
  devpack.json          Minecraft, NeoForge and your own mods
  flavours/<name>.json  one flavour each
  overrides/<name>/     optional files copied into that flavour's game
  .gitignore            run/ and cache/
```

`devpack.json`:

```json
{ "minecraft": "1.21.1", "loader": "21.1.268", "default": "plus",
  "projects": { "mymod": { "path": "..", "task": "jar", "jar": "build/libs/mymod-*.jar" } } }
```

A flavour:

```json
{ "extends": "vanilla", "mods": ["jei", "jade@1234567"], "with": ["mymod"] }
```

| Word | Meaning |
| --- | --- |
| `extends` | Another flavour, or the folder of a modpack, from the devpack folder |
| `mods` | CurseForge names or ids; `@` pins a file |
| `with` | Your own mods that are always built and added |

## Use

Run from the devpack folder or the folder above it.

```text
packwright play
packwright play plus --with mymod
packwright play plus --refresh
```

- Without a name, `play` uses the `default` flavour.
- In a folder with no `packwright.json`, `build` makes the jars of the default flavour's own mods.
- The newest versions are picked once, and again when the list changes or with `--refresh`.
- List the libraries a mod needs too; Packwright does not find them.
- Each flavour keeps its worlds in `run/<name>/`.
- A flavour that extends a modpack takes that pack's Minecraft and NeoForge versions.

## Tab completion

Add this line to your PowerShell profile (`notepad $PROFILE`):

```
. C:\path\to\Packwright\completion.ps1
```
