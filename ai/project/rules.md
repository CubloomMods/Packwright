# Project rules

Rules that only Packwright has. The shared rules are in `ai/standards/`.

- Packwright holds no content of any pack: no quest text, prices or story. A pack passes them in.
- `check` and `package` keep their names and arguments, because pack CI calls them.
- The `pack` commands need only the standard library. Art needs the `art` extra.
- A release never redistributes a third-party jar.

## Layers

- `features/`, `shared/` and `core/` work for a pack with no particular mod. They name none and import no integration.
- Code that knows a mod lives in `integrations/<mod_id>/`, with that mod's constants.
- A mod adds to a feature through a `Protocol`, such as `RewardCheck` or `RewardRule`.
- The economy counts in EMC, the value ProjectE gives items. That is the one mod idea the generic code is built on.
- `tests/layers/` enforces the first two.
