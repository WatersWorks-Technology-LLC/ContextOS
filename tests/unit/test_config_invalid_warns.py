import logging
from contextos.config import ContextOSConfig


def test_invalid_config_logs_warning_and_uses_defaults(tmp_path, caplog):
    (tmp_path / ".contextos").mkdir()
    (tmp_path / ".contextos" / "config.yaml").write_text("budget: [unclosed\n  : :")
    with caplog.at_level(logging.WARNING):
        cfg = ContextOSConfig.load(tmp_path)
    assert cfg.project_id == "default"
    assert any("config.yaml" in r.getMessage() for r in caplog.records)
