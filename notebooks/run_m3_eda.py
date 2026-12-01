"""Execute M3 EDA in a new kernel; persist success, blockers, and failure evidence."""

from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
from datetime import datetime, timezone
import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--kernel", default="arxiv-review")
    args = parser.parse_args()
    out = args.output.resolve()
    if out.exists() and any(out.iterdir()):
        raise SystemExit("Output directory must be empty; refuse stale results")
    out.mkdir(parents=True, exist_ok=True)
    notebook = ROOT / "notebooks/03_eda_m3.ipynb"
    nb = nbformat.read(notebook, as_version=4)
    env = {
        "M3_EDA_MANIFEST": str(args.manifest.resolve()),
        "M3_EDA_OUTPUT": str(out),
        "ARXIV_REVIEW_PYTHON": sys.executable,
        "OPENBLAS_NUM_THREADS": "1",
        "OMP_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "PYTHONHASHSEED": "42",
    }
    previous = {key: os.environ.get(key) for key in env}
    os.environ.update(env)
    evidence = {
        "started_at": datetime.now(timezone.utc).isoformat(),
        "kernel_started_fresh": True,
        "runner_python": platform.python_version(),
        "runner_executable": sys.executable,
        "notebook_sha256": hashlib.sha256(notebook.read_bytes()).hexdigest(),
        "manifest_sha256": hashlib.sha256(args.manifest.read_bytes()).hexdigest(),
        "production_models_refit": False,
    }
    error = None
    try:
        NotebookClient(
            nb,
            kernel_name=args.kernel,
            timeout=1800,
            resources={"metadata": {"path": str(ROOT / "notebooks")}},
        ).execute()
        evidence["notebook_completed"] = True
    except Exception as exc:
        evidence["notebook_completed"] = False
        evidence["exception_type"] = type(exc).__name__
        error = exc
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
        nbformat.write(nb, out / "03_eda_m3.executed.ipynb")
    audit = (
        json.loads((out / "input_audit.json").read_text())
        if (out / "input_audit.json").exists()
        else {"status": "failed_before_input_audit"}
    )
    evidence["input_status"] = audit["status"]
    evidence["blockers"] = audit.get("blockers", [])
    evidence["completed_at"] = datetime.now(timezone.utc).isoformat()
    (out / "execution.json").write_text(json.dumps(evidence, indent=2) + "\n")
    if error:
        raise SystemExit(
            f"Notebook execution failed; saved evidence: {out}/execution.json ({type(error).__name__})"
        )
    if audit["status"] != "inputs_validated":
        print(f"Notebook completed; review BLOCKED. Evidence: {out}/execution.json")
        raise SystemExit(2)
    print(f"Notebook completed; ready for human review: {out}")


if __name__ == "__main__":
    main()
