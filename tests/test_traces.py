import json

from src.traces import _sanitize, read_trace, write_trace


def test_sanitize_redacts():
    payload = {"openrouter_api_key": "secret", "nested": {"token": "abc", "ok": 1}}
    clean = _sanitize(payload)
    assert clean["openrouter_api_key"] == "[REDACTED]"
    assert clean["nested"]["token"] == "[REDACTED]"
    assert clean["nested"]["ok"] == 1


def test_write_and_read_trace(tmp_path, monkeypatch):
    monkeypatch.setenv("TRACE_DIR", str(tmp_path))
    # reload settings by monkeypatching get_settings in traces
    import src.traces as traces

    class S:
        trace_dir = "."
    monkeypatch.setattr(traces, "get_settings", lambda: type("X", (), {"trace_dir": str(tmp_path)})())
    path = write_trace("test_event", {"a": 1})
    assert path.exists()
    data = read_trace(path)
    assert data["event_type"] == "test_event"
    assert data["payload"]["a"] == 1
