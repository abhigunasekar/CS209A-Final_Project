"""Create a local environment and open the Milestone 4 notebook."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
import venv

PROJECT = Path(__file__).resolve().parent
ENVIRONMENT = PROJECT / ".venv"
NOTEBOOK = "cs1090a_ms4_main_group04.ipynb"
KERNEL_NAME = "criteo-ms4-project"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--setup-only", action="store_true", help="Prepare the kernel without opening JupyterLab.")
    args = parser.parse_args()
    if sys.version_info[:2] != (3, 13):
        parser.error("Run this launcher with Python 3.13. See README.md for the platform-specific command.")

    python = ENVIRONMENT / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.exists():
        venv.create(ENVIRONMENT, with_pip=True, symlinks=os.name != "nt")

    subprocess.run([python, "-m", "pip", "install", "-r", "requirements.txt"], cwd=PROJECT, check=True)
    subprocess.run(
        [
            python, "-m", "ipykernel", "install", "--prefix", ENVIRONMENT,
            "--name", KERNEL_NAME, "--display-name", "Python (Criteo MS4 Project)",
        ],
        cwd=PROJECT,
        check=True,
    )
    if not args.setup_only:
        env = dict(os.environ, JUPYTER_PREFER_ENV_PATH="1")
        subprocess.run([python, "-m", "jupyterlab", NOTEBOOK], cwd=PROJECT, env=env, check=True)


if __name__ == "__main__":
    main()
