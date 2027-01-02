# Changelog

What users of Packwright get in each release.

## Unreleased

### Added

- A pack's `content/quests/places.json` titles each biome and structure task, and is required.
- `completion.ps1` completes `packwright` commands and flavour names with Tab in PowerShell.
- `packwright play <flavour>` starts a small devpack from one file, in its own game folder.
- In a mod repository, `packwright play` and `build` use the default flavour.
- `--with` builds your own mods into a flavour, and `extends` can start from a modpack.
- Forged gear sells by the materials each part took. This needs the Equivalent Access build that reads `materials.0`.
- Value files for Equivalent Access 0.2, with prices by variant.
- Compass files for Equivalent Access 0.2, for places found by structure or command.
- Skill school files for Equivalent Access 0.2, and Mineshoku magic schools built from them.
- A spell in a school file carries the mod's description and chant.
- A school's `gates` in `schools.json` puts a line on a rank's seal.
- A pack's `content/economy/spell_effects.json` gives spells short lines with icons.
- Practice and study requirements show their school's picture, and a spell's mana its own badge.
- Bestiary files for Equivalent Access 0.2 that give chosen creatures a Summoning Sigil and milestones.
- Chronicle files for a pack's own stories and Keepsake rewards, needing the mod build with stories.
- Reward files for Equivalent Access 0.2.
- The pack engine: quests, economy, shops and mod integrations.
- `packwright landmarks` starts, builds, checks, renames and ships a pack's places.
- Support for Mineshoku 0.2.0. Packs on Mineshoku 0.1.0 must stay on an older commit.
- `--refresh` for `resolve` and `lock`.
- `update --force` moves to a branch that does not contain the recorded commit.
- `update` moves the Packwright commit a pack records to the head of its branch.

### Changed

- Packwright needs Python 3.15.

### Fixed

- A mistake in the content no longer leaves a half-written economy.
- Override files that a pack or flavour drops are removed from its game folders.
- `check` reports a lock file that no longer matches a pin or a category of the mod list.
- `package` refuses to build when `check` finds a problem.
- `check` reports a pin the lock file does not record, so a lock with pinned mods must be made again.
- A broken lock file or `pyproject.toml` is reported in one line.
- `resolve` exits with 1 when a mod cannot be resolved.

## 0.1.0 - 2026-12-22

### Added

- First version: init, resolve, lock, fetch, package, inventory, check.
