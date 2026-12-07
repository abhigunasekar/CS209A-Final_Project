# Criteo Milestone 4 | Canvas Group 4

## Run the notebook

Extract the entire ZIP into one folder. With Python 3.13 installed, open a terminal in that folder and run the command for your platform.

| Platform | Command |
|---|---|
| macOS or Linux | `python3.13 run_notebook.py` |
| Windows | `py -3.13 run_notebook.py` |

The launcher creates a virtual environment in `.venv/`, installs the pinned packages in `requirements.txt`, and opens JupyterLab from that environment. It registers the **Python (Criteo MS4 Project)** kernel inside the project environment. In JupyterLab, confirm that kernel is selected and choose **Kernel → Restart Kernel and Run All Cells**. Internet access is needed for the first dependency installation.

Keep the main notebook and `policy_evaluation.py` together. The first code cell checks dependencies before loading data. If Jupyter reports that packages are missing, reopen the notebook using the launcher and select **Python (Criteo MS4 Project)**.

## Dataset

The corrected Criteo v2.1 archive is about 311 MB compressed. The notebook downloads it to `./data/` on first run and verifies its SHA-256. If downloads are restricted, download [the Criteo v2.1 archive](https://huggingface.co/datasets/criteo/criteo-uplift/resolve/main/criteo-research-uplift-v2.1.csv.gz) separately and save it as `./data/criteo-research-uplift-v2.1.csv.gz` without decompressing it. Allow a few GB of free RAM and disk space. Training uses a CPU.

## Files

- `cs1090a_ms4_main_group04.ipynb` contains the analysis, figures, saved results, citations, and AI disclosure.
- `policy_evaluation.py` contains the policy evaluation and paired bootstrap.
- `requirements.txt` pins the notebook dependencies.
- `run_notebook.py` prepares the environment and starts JupyterLab.

The launcher uses Python's [virtual environment tools](https://docs.python.org/3.13/library/venv.html) and the [IPython kernel registration workflow](https://ipython.readthedocs.io/en/stable/install/kernel_install.html).
