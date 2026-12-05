"""JSON-RPC error replies must carry the request id (null if unparseable)."""
import io
import json

from contextos.mcp.server import ContextOSMCPServer


def _run(monkeypatch, lines, boom=False):
    server = ContextOSMCPServer.__new__(ContextOSMCPServer)
    if boom:
        def fail(req):
            raise RuntimeError("boom")
        server.handle_request = fail
    else:
        server.handle_request = lambda req: None
    out = io.StringIO()
    monkeypatch.setattr("sys.stdin", io.StringIO(lines))
    monkeypatch.setattr("sys.stdout", out)
    server.run_stdio()
    return [json.loads(l) for l in out.getvalue().splitlines()]


def test_parse_error_has_null_id_and_parse_code(monkeypatch):
    (resp,) = _run(monkeypatch, "{not json\n")
    assert resp["id"] is None and resp["error"]["code"] == -32700


def test_handler_error_echoes_request_id(monkeypatch):
    (resp,) = _run(monkeypatch, json.dumps({"jsonrpc": "2.0", "id": 7, "method": "x"}) + "\n", boom=True)
    assert resp["id"] == 7 and resp["error"]["code"] == -32603
