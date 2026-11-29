# AGENTS.md

py123d_flow converts py123d Arrow data into PufferDrive `.bin` scenarios. Before the first change, read the `README.md` sections "How it works" and "Code map". Flags and defaults: `uv run <cli> --help`.

## Verify

Run `uv sync --extra all` once. A change is done when these three pass; CI runs the same:

```bash
uv run pytest -q
uv run ty check src/
uvx pre-commit run --all-files
```

## Change recipes

- **Pipeline stage**: add a module in `src/bin_factory/transforms/`, then an adapter and a slot in `build_stages()` (`transforms/pipeline.py`). Keep the ordering rules in that module's docstring true. A new flag goes in `build_parser()` (`src/bin_factory/main.py`) and reaches the stage as `config.<name>`.
- **`.bin` content**: write it in `scenario_to_binary()` (`src/bin_factory/serialize.py`) as a new tagged section after the last one, so readers can detect it. Update every reader in the same change: `src/mapforge/static_binary.py`, `src/viz/web/static/binary_parser.js`, and the layout walkers in `tests/bin_factory/test_serialize.py` and `tests/bin_factory/test_real_data_e2e.py`. PufferDrive's C loader parses the file too: name the format change in your summary.
- **Types**: py123d → PufferDrive type maps live in `src/bin_factory/loader/mapping.py`; enum values live in `src/bin_factory/puffer_types.py`. The viewer copies some values (`window.TYPES` fallbacks and road-type filters in `src/viz/web/static/app.js` and `info_panel.js`): change them together.
- **Dataset**: add a preset table to `src/bin_factory/presets.toml`. Its keys are `convert` argument names (`duration_s`); `convert` rejects unknown keys at startup.

## Invariants

- The ego is the first agent, ID 0, from extraction to the `.bin`. `transforms/routes.py` and the viewer rely on it, and a scenario fails when the ego gets no route.
- `reindex` stays the last stage. Before it, lane IDs are py123d lane IDs; after it, every section's IDs are `0..n-1`.

## Docs

Docs cache only what code cannot say: concepts, conventions, gotchas. Flags, defaults, constants and layouts live in code and `--help`. When a change makes a line in `README.md` or this file false, fix that line in the same change.
