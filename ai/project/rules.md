# Project rules

Rules that only Packwright has. The shared rules are in `ai/standards/`.

- Packwright holds no content of any pack: no quest text, prices or story. A pack passes them in.
- `check` and `package` keep their names and arguments, because pack CI calls them.
- The `pack` commands need only the standard library. Art needs the `art` extra.
- A release never redistributes a third-party jar.
