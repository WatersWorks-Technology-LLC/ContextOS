"""Campaign/canary/experiment stores must not destroy a corrupt state file."""
from pathlib import Path

import pytest

from contextos.core.campaigns import CampaignManager, ContextCanary
from contextos.core.experiment_runner import AutonomousExperimentRunner
from contextos.identity import IdentityScope


def _corrupt_backups(directory: Path, stem: str):
    return list(directory.glob(f"{stem}.json.corrupt-*"))


def test_campaign_manager_preserves_corrupt_file(tmp_path):
    (tmp_path / "campaigns.json").write_text("{not json", encoding="utf-8")
    mgr = CampaignManager(tmp_path)
    mgr.create_campaign("c1", identity=IdentityScope(runtime_id="codex", workspace_id="w", project_id="p", session_id="s", agent_id="a"))
    assert _corrupt_backups(tmp_path, "campaigns")


def test_canary_controller_preserves_corrupt_file(tmp_path):
    (tmp_path / "canary.json").write_text("{not json", encoding="utf-8")
    ctl = ContextCanary(tmp_path)
    ctl._save()
    assert _corrupt_backups(tmp_path, "canary")


def test_experiment_runner_preserves_corrupt_file(tmp_path):
    (tmp_path / "experiments.json").write_text("[not json", encoding="utf-8")
    runner = AutonomousExperimentRunner(tmp_path)
    runner._save()
    assert _corrupt_backups(tmp_path, "experiments")


def test_incident_log_preserves_corrupt_file_and_leaves_no_temp(tmp_path):
    ctl = ContextCanary(tmp_path)
    (tmp_path / "incidents.json").write_text("[oops", encoding="utf-8")
    ctl.log_incident("r", {})
    assert _corrupt_backups(tmp_path, "incidents")
    assert not list(tmp_path.glob("*.tmp*"))
