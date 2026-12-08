
"""Integration tests for the assessment command-line interface."""

import subprocess
import sys


def test_cli_returns_not_ready_exit_code():
    result = subprocess.run(
        [sys.executable, "-m", "hitl_assessment.cli"],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2
    assert "NOT READY FOR PRODUCTION" in result.stdout
    assert "Critical blockers:  4" in result.stdout


def test_cli_supports_custom_output_directory(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "hitl_assessment.cli",
            "--architecture",
            "examples/support_agent_architecture.json",
            "--rubric",
            "rubric/hitl_readiness_v1.yaml",
            "--output",
            str(tmp_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2
    assert "Assessment ID:" in result.stdout
    assert (tmp_path / "assessment_report.json").exists()


def test_cli_rejects_missing_architecture_file():
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "hitl_assessment.cli",
            "--architecture",
            "examples/does_not_exist.json",
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1
    assert "Assessment failed:" in result.stderr
