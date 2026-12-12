## Summary

<!-- What changed and why, in two or three lines. -->

## Definition of Done

- [ ] Runs from `data/raw` via `uv run -m src.run_all`
- [ ] Outputs written by code into `reports/` (no number typed by hand)
- [ ] Decision logged in `docs/logs/decision_log.md`
- [ ] At least one paragraph of thesis prose in the right `reports/thesis/ch*.typ`
- [ ] Documents naming a path, a count or a module list are updated (`uv run pytest -q` covers the mechanical ones)

## Checks

- [ ] `uv run pytest -q` passes
- [ ] Any new dependency added with `uv add`; `pyproject.toml` and `uv.lock` committed together
- [ ] Limitation added to `docs/logs/limitations.md` if anything is imperfect
