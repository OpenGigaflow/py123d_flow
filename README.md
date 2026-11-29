# py123d_flow

Convert [py123d](https://github.com/kesai-labs/py123d) Arrow datasets into [PufferDrive](https://github.com/Emerge-Lab/PufferDrive) `.bin` scenarios.

```text
raw dataset → [py123d] → .arrow → [py123d_flow] → .bin → PufferDrive
```

## Install

Use [uv](https://docs.astral.sh/uv/) and Python 3.11–3.13 in a git checkout:

```bash
uv sync               # convert, mapforge, build
uv sync --extra viz   # adds the web viewer
uv sync --extra all   # adds the viewer and the dev tools
```

## Quickstart

Convert the two WOD-Motion logs committed in `tests/py123d_data`, then open them in the viewer:

```bash
uv sync --extra viz
uv run convert --preset wod-motion --py123d_path tests/py123d_data --output ./output
uv run web --dir ./output   # http://localhost:8080
```

For your own data, set `--py123d_path` (or `PY123D_DATA_ROOT`) to a py123d data root: the folder that holds `logs/` and `maps/`.

## CLIs

| CLI | Purpose | Entry point |
| --- | --- | --- |
| `convert` | py123d data root → one `.bin` per scenario | `src/bin_factory/main.py` |
| `mapforge` | Affine variants (scale, shear, flip) of map-only `.bin` files | `src/mapforge/affine.py` |
| `web` | Browser viewer for a folder of `.bin` files | `src/viz/server.py` |
| `build` | Docker images for both pipeline stages ([docker_tools/README.md](docker_tools/README.md)) | `docker_tools/cli.py` |

`uv run <cli> --help` lists every flag and its default.

## Presets

A preset is a named set of `convert` flags for one dataset family, kept in `src/bin_factory/presets.toml`. Start each conversion from a preset, then add flags to narrow or override it:

```bash
uv run convert --preset nuplan --split_names nuplan-mini_val --num_scenes 100 \
  --py123d_path /data/123d --output ./output
```

- A flag that a preset switches on stays on. To switch it off, edit the preset.
- Dataset names are split-folder prefixes under `logs/` (`nuplan-mini_val` → `nuplan-mini`). For nuPlan-mini, add `--datasets nuplan-mini` to the `nuplan` preset, or name splits with `--split_names` as above.
- **Memory.** Raw nuPlan logs span minutes, so keep `--duration_s` set (the `nuplan` preset sets 20 s). On out-of-memory errors, lower `--workers`.

## How it works

`convert` finds scenes through the py123d API, then converts each scene on its own, in parallel:

```text
discover → extract → validate → transform pipeline → validate → serialize → .bin
```

- **Scenario.** One `.bin` holds one scenario: a time window of one log, or a whole map (`--map_only`). In memory it is a `PufferScenario` (`schema.py`):
  - agents: vehicles, pedestrians, cyclists, other;
  - objects: signs, cones, traffic lights, barriers;
  - map: lanes, road lines, road edges, crosswalks;
  - traffic controls: traffic lights, stop signs, yield signs;
  - lane graph: shortest-path distances between lanes;
  - metadata: scenario id, dataset, length, time step.
- **Extract** (`loader/`) maps py123d types to PufferDrive enums (`puffer_types.py`) and moves the origin to the mean ego position (map-only: the mean lane point). The ego is agent 0. `--emit_metadata` records each origin in `metadata.jsonl`.
- **Transform pipeline** (`transforms/pipeline.py`) runs ordered stages that edit the scenario in place: geometry cleanup, traffic controls, routes, lane metrics, the lane graph, and last, reindexing of all IDs to `0..n-1`. Flags switch optional stages on or off. The order is load-bearing; the module docstring gives the rules.
- **Routes** (`transforms/routes.py`) match each vehicle's logged trajectory to a lane sequence and extend it to a dead end. A vehicle with a route is controllable in PufferDrive; all other agents are log-only.
- **Serialize** (`serialize.py`) writes the `.bin`. The write order in `scenario_to_binary()` is the format spec. `mapforge`, the viewer and PufferDrive read the file back.
- **Failures** stay per scenario: the run continues, and each failure gets one line in `<output>/failures.jsonl`.

## Code map

| Path | Contents |
| --- | --- |
| `src/bin_factory/` | `convert`: CLI, presets, data model, enums, `.bin` writer |
| `src/bin_factory/loader/` | Scene discovery, extraction, py123d → PufferDrive type maps, validation |
| `src/bin_factory/transforms/` | One module per pipeline stage; `pipeline.py` sets the order |
| `src/mapforge/` | `mapforge`: map-only `.bin` reader and writer, affine transforms |
| `src/viz/` | `web`: FastAPI server; the browser parses the `.bin` (`web/static/binary_parser.js`) |
| `docker_tools/` | `build`: Dockerfiles, container entrypoints |
| `tests/` | Tests per package; real py123d fixtures in `tests/py123d_data/` |

## Development

```bash
uv sync --extra all
uv run pytest -q
uv run ty check src/
uvx pre-commit run --all-files
```

CI runs the same checks. Agents start at [AGENTS.md](AGENTS.md).
