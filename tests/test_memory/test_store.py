"""Tests for the DB layer."""

import pytest
from career_os.memory.db import init_db, get_session
from career_os.memory.store import set_preference, get_preference, save_message, get_recent_messages


@pytest.fixture(autouse=True)
def setup_db(tmp_path, monkeypatch):
    """Use a temp DB for each test."""
    db = tmp_path / "test.db"
    monkeypatch.setenv("DB_PATH", str(db))
    # Re-import settings with patched env
    import career_os.config as cfg
    cfg.get_settings.cache_clear()
    init_db()
    yield
    cfg.get_settings.cache_clear()


def test_preference_roundtrip():
    set_preference("test_key", {"foo": "bar"})
    val = get_preference("test_key")
    assert val == {"foo": "bar"}


def test_preference_default():
    val = get_preference("nonexistent", default="default_val")
    assert val == "default_val"


def test_conversation_history():
    save_message("sess-1", "user", "Hello!")
    save_message("sess-1", "assistant", "Hi there!")
    history = get_recent_messages("sess-1")
    assert len(history) == 2
    roles = {m["role"] for m in history}
    assert roles == {"user", "assistant"}
    # The assistant message content is preserved
    contents = [m["content"] for m in history]
    assert "Hi there!" in contents
    assert "Hello!" in contents

