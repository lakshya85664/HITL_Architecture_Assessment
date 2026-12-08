
"""Tests for readiness rubric loading and validation."""

import copy

import pytest
import yaml

from hitl_assessment.scoring import load_rubric, RubricError


RUBRIC_PATH = "rubric/hitl_readiness_v1.yaml"


def read_rubric():
    with open(RUBRIC_PATH, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def test_valid_rubric_loads_successfully():
    rubric = load_rubric(RUBRIC_PATH)

    assert rubric["rubric"]["id"] == "HITL-READINESS"
    assert rubric["rubric"]["version"] == "1.0"
    assert len(rubric["controls"]) == 10


def test_severity_weights_match_assessment_contract():
    rubric = load_rubric(RUBRIC_PATH)

    weights = rubric["scoring"]["severity_weights"]

    assert weights["critical"] == 0
    assert weights["high"] == 25
    assert weights["medium"] == 60
    assert weights["low"] == 85
    assert weights["unspecified"] == 100


def test_critical_release_blockers_are_declared():
    rubric = load_rubric(RUBRIC_PATH)

    assert rubric["release_blockers"] == [
        "HITL-01",
        "HITL-02",
        "HITL-03",
        "HITL-04",
    ]


def test_missing_rubric_file_is_rejected(tmp_path):
    missing_path = tmp_path / "missing.yaml"

    with pytest.raises(RubricError):
        load_rubric(str(missing_path))


def test_duplicate_control_ids_are_rejected(tmp_path):
    rubric = read_rubric()
    rubric["controls"].append(copy.deepcopy(rubric["controls"][0]))

    path = tmp_path / "duplicate.yaml"
    path.write_text(yaml.safe_dump(rubric), encoding="utf-8")

    with pytest.raises(RubricError):
        load_rubric(str(path))


def test_unknown_release_blocker_is_rejected(tmp_path):
    rubric = read_rubric()
    rubric["release_blockers"].append("HITL-UNKNOWN")

    path = tmp_path / "unknown_blocker.yaml"
    path.write_text(yaml.safe_dump(rubric), encoding="utf-8")

    with pytest.raises(RubricError):
        load_rubric(str(path))
