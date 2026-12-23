"""Tests import the plugin from the repo root and isolate HERMES_HOME per test."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(autouse=True)
def hermes_home(tmp_path, monkeypatch):
    monkeypatch.setenv("HERMES_HOME", str(tmp_path / "hermes"))
    return tmp_path / "hermes"


@pytest.fixture(autouse=True)
def no_real_account(tmp_path, monkeypatch):
    """No test reads the user's credentials or calls the real usage meter. A test that needs the meter
    replaces it; reaching this guard fails that test, even if the code under test swallows the error."""
    for name in ("HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA", "CLAUDE_CONFIG_DIR", "CODEX_HOME"):
        monkeypatch.setenv(name, str(tmp_path / "home"))
    for name in ("ANTHROPIC_API_KEY", "ANTHROPIC_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN", "OPENAI_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    calls = []

    def real_meter_guard(provider=None, **_):
        calls.append(provider)

    monkeypatch.setattr("agent.account_usage.fetch_account_usage", real_meter_guard)
    yield tmp_path / "home"
    assert not calls, f"the test reached the real usage meter: {calls}"


@pytest.fixture(autouse=True)
def fresh_measurements(monkeypatch):
    # Measurements are cached for a few seconds: no test sees another one's.
    from orquehelx import quota
    monkeypatch.setattr(quota, "_measured", {})
