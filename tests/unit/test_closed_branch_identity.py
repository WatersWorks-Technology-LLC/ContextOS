from contextos.identity import IdentityScope
from contextos.storage.semantic_store import SemanticStore


def test_closed_branch_is_visible_to_its_own_identity_only(tmp_path):
    sem = SemanticStore(tmp_path)
    mine = IdentityScope("claude", "ws1", "projA", "s1", "main")
    other = IdentityScope("claude", "ws2", "projB", "s1", "main")
    sem.record_closed_branch("D1", "Redis", "too heavy", "reopen_if_needed", identity=mine)
    assert len(sem.query_conflicts_and_closed_branches(identity=mine)["closed_branches"]) == 1
    assert sem.query_conflicts_and_closed_branches(identity=other)["closed_branches"] == []
