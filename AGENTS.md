# AGENTS.md

- **Stack**: Python >=3.9, stdlib only (0 external deps).
- **Layout**: `src/socratic/` (`analyzer.py`, `planner.py`, `prompt_builder.py`, `cli.py`, `__main__.py`), `tests/test_socratic.py`, `examples/calculo-ejemplo.md`.
- **CLI**: `socratic plan <file> [--json]` | `socratic prompt <file>`.
- **Tests**: `PYTHONPATH=src python -m unittest discover -s tests -v`
- **Rules**: Keep 0 external dependencies; preserve anti-cheat Socratic constraints (never give direct answers on first attempt).
