from contextos.identity import IdentityScope
from contextos.core.campaigns import CampaignManager, ContextCanary

ID = IdentityScope("codex", "ws", "proj", "s1")


def test_two_managers_do_not_lose_each_others_campaigns(tmp_path):
    a = CampaignManager(tmp_path)
    b = CampaignManager(tmp_path)
    a.create_campaign("one", identity=ID)
    b.create_campaign("two", identity=ID)
    fresh = CampaignManager(tmp_path)
    assert {c["name"] for c in fresh.list_campaigns()} == {"one", "two"}


def test_record_turn_does_not_clobber_other_writers(tmp_path):
    a = CampaignManager(tmp_path)
    b = CampaignManager(tmp_path)
    a.create_campaign("one", identity=ID)
    b.create_campaign("two", identity=ID)
    a.record_campaign_turn("one", "ncc_vcl", 0.1, identity=ID)
    fresh = CampaignManager(tmp_path)
    assert fresh.get_campaign("two", identity=ID) is not None
    assert fresh.get_campaign("one", identity=ID)["completed_turns"] == 1


def test_incident_log_appends_across_instances(tmp_path):
    import json
    a, b = ContextCanary(tmp_path), ContextCanary(tmp_path)
    a.log_incident("x", {})
    b.log_incident("y", {})
    assert len(json.loads((tmp_path / "incidents.json").read_text())) == 2


def test_canary_instances_do_not_lose_each_others_turns(tmp_path):
    a, b = ContextCanary(tmp_path), ContextCanary(tmp_path)
    a.record_eligible_turn({})
    b.record_eligible_turn({})
    fresh = ContextCanary(tmp_path)
    assert fresh.get_status()["fresh_stage_turns"] == 2
    assert len(fresh.rolling_history) == 2


def test_canary_rollback_is_seen_by_other_instance(tmp_path):
    a, b = ContextCanary(tmp_path), ContextCanary(tmp_path)
    a.trigger_rollback("boom")
    b.record_eligible_turn({})  # must not resurrect the stale pre-rollback stage
    fresh = ContextCanary(tmp_path)
    assert fresh.state["current_stage"] == 0
    assert fresh.state["rollback_count"] == 1
