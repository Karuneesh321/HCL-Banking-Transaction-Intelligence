"""Execute actual Python pipelines in isolated test workspaces."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def create_workspace(register_cleanup):
    temporary = tempfile.TemporaryDirectory(
        prefix="banking_pipeline_test_"
    )

    register_cleanup(temporary.cleanup)

    workspace = Path(temporary.name)

    shutil.copytree(
        ROOT / "src",
        workspace / "src",
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
    )

    return workspace


def run_python(workspace, *arguments):
    result = subprocess.run(
        [sys.executable, *arguments],
        cwd=workspace,
        capture_output=True,
        text=True,
        timeout=120
    )

    if result.returncode != 0:
        raise AssertionError(
            f"Pipeline execution failed: {arguments}\n"
            f"{result.stdout}\n{result.stderr}"
        )

    return result.stdout


def build_workspace(register_cleanup, detection=False):

    workspace = create_workspace(register_cleanup)

    run_python(
        workspace, "-m", "src.etl.generate_data"
    )

    run_python(
        workspace, "-m", "src.etl.pipeline"
    )

    if detection:
        run_python(
            workspace, "-m", "src.detection.risk_scoring"
        )

    return workspace
