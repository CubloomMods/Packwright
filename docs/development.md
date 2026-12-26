# Development

How to set up, check and release Packwright.

```
python -m venv .venv
.venv/Scripts/python -m pip install --group dev
```

Check the code with `ruff format`, `ruff check`, `mypy` and `python -m unittest discover -s tests -t .`.

Install the commit hook from a clone of the engineering standards: `python tooling/hooks/install.py --repo PATH`.
