"""Entrypoint wrapper for the py123d_flow converter Docker image."""

import os
import sys


if __name__ == "__main__":
    os.chdir("/app/py123d_flow")
    os.environ["PY123D_DATA_ROOT"] = "/input"  # py123d's global map resolver reads this in convert workers
    cmd = ["uv", "run", "convert", "--py123d_path", "/input", "--output", "/output", *sys.argv[1:]]
    print(f"$ {' '.join(cmd)}")
    os.execvp("uv", cmd)
