# docker_tools

`uv run build` builds Docker images for both pipeline stages. It only builds: run the images with any container runtime (Docker, Kubernetes, Slurm).

| Image | Dockerfile | Stage |
| --- | --- | --- |
| `py123d-<dataset>` | `dockerfiles/py123d.Dockerfile` | raw dataset → py123d Arrow, without camera, lidar and custom modalities |
| `py123d_flow` | `dockerfiles/py123d_flow.Dockerfile` | py123d Arrow → PufferDrive `.bin` |

## Build

Docker needs BuildKit, because the Dockerfiles use `RUN --mount=type=cache`.

```bash
uv run build py123d --dataset nuplan-mini   # dataset names: DATASETS in cli.py
uv run build py123d_flow                    # packs the current checkout
uv run build py123d_flow --dry_run          # prints the docker commands only
```

- To build another py123d_flow version, check it out first.
- `py123d-<dataset>` clones the py123d tag set by `PY123D_VERSION` in its Dockerfile. Keep that tag inside the `py123d` range in `pyproject.toml`, so both stages agree on the Arrow format.
- `--push <registry>` also tags and pushes the image.

## Run

Both images read from `/input` and write to `/output`: mount host folders there. Give both a high `nofile` limit and a large `--shm-size`, as below.

```bash
# Raw dataset → Arrow. For nuPlan, mount the folder that holds maps/ and nuplan-v1.1/.
docker run --rm \
  -v /data/nuplan:/input -v /data/py123d_out:/output \
  --shm-size=10g --ulimit nofile=1048576:1048576 \
  py123d-nuplan-mini --splits nuplan-mini_train nuplan-mini_val

# Arrow → .bin. Arguments after the image name go to `convert`.
docker run --rm \
  -v /data/py123d_out:/input -v /data/bins:/output \
  --shm-size=10g --ulimit nofile=1048576:1048576 \
  py123d_flow --preset nuplan --datasets nuplan-mini --workers 8
```

`py123d_entrypoint.py` lists the arguments of the `py123d-<dataset>` image.
