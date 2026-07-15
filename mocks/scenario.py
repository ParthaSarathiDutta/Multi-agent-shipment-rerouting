"""Canned scenario + ground truth loaders."""

from __future__ import annotations

from schemas.fixtures import CannedScenario, GroundTruth

from mocks.json_store import load_json


def load_canned_scenario() -> CannedScenario:
    return CannedScenario.model_validate(load_json("canned_scenario.json"))


def load_ground_truth() -> GroundTruth:
    return GroundTruth.model_validate(load_json("ground_truth.json"))
