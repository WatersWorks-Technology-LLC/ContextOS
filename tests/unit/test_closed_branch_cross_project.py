from contextos.identity import IdentityScope
from contextos.storage.semantic_store import SemanticStore


def _id(project, session="s1"):
    return IdentityScope("codex", "ws", project, session, "main")


def test_closed_branch_with_same_decision_id_does_not_overwrite_other_project(tmp_path):
    store = SemanticStore(tmp_path)
    a, b = _id("proj_a"), _id("proj_b")
    store.record_closed_branch("D1", "use redis", "too heavy", "if load grows", identity=a)
    store.record_closed_branch("D1", "use kafka", "too complex", "if scale", identity=b)

    rej_a = store.query_conflicts_and_closed_branches(identity=a)["closed_branches"]
    rej_b = store.query_conflicts_and_closed_branches(identity=b)["closed_branches"]
    assert [r["object"] for r in rej_a] == ["use redis"]
    assert [r["object"] for r in rej_b] == ["use kafka"]
