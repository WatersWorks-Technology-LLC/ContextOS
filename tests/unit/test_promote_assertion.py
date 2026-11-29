from contextos.storage.semantic_store import SemanticStore


def test_promote_assertion_creates_promoted_record(tmp_path):
    store = SemanticStore(tmp_path / "semantic.db")
    store.add_assertion("A1", "svc", "uses", "postgres", scope="session")
    promoted_id = store.promote_assertion("A1", "project")
    assert promoted_id and promoted_id.startswith("AST-PROM-")
    rows = store.search_assertions(promoted_id)
    assert rows and rows[0]["scope"] == "project"
    assert rows[0]["origin_assertion_id"] == "A1"
