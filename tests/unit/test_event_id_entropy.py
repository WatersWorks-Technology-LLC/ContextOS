import re

from contextos.identity import IdentityScope
from contextos.storage.event_store import EventStore


def test_event_ids_use_full_uuid_entropy(tmp_path):
    """8 hex chars (32 bits) collide after ~65k events (birthday bound); ids are provenance keys."""
    identity = IdentityScope(runtime_id="codex", workspace_id="w", project_id="p",
                             session_id="s", agent_id="main")
    store = EventStore(tmp_path)
    evt = store.append_event("note", {"x": 1}, identity=identity)
    assert re.fullmatch(r"EVT-[0-9a-f]{32}", evt["event_id"])
