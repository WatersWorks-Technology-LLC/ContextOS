from contextos.core.experiment_runner import AutonomousExperimentRunner

IDENT = {"runtime_id": "codex", "workspace_id": "ws", "project_id": "p", "session_id": "s", "agent_id": "main"}


def _rec(r):
    return r.record_turn_metrics("hybrid_packet", 10, 100, 1.0, True, 1, identity=IDENT)


def test_two_runners_do_not_lose_each_others_turns(tmp_path):
    a = AutonomousExperimentRunner(tmp_path)
    b = AutonomousExperimentRunner(tmp_path)
    _rec(a)
    _rec(b)
    fresh = AutonomousExperimentRunner(tmp_path)
    assert len(fresh.history) == 2
    assert sorted(h["turn_id"] for h in fresh.history) == [1, 2]
