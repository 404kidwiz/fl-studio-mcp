"""Shared fixtures for FL Studio MCP tests."""

import mido
import pytest

from fl_studio_mcp.bridge import FLStudioBridge


@pytest.fixture(autouse=True)
def reset_bridge(monkeypatch):
    """Reset the bridge singleton between tests to avoid state bleed."""
    # Tests opt into dry runs explicitly. A global flag would start every
    # bridge connected and bypass the disconnected-path assertions.
    monkeypatch.delenv("FL_MCP_DRY_RUN", raising=False)
    # Headless runners have no hardware MIDI ports or ALSA sequencer.
    monkeypatch.setattr(mido, "get_input_names", lambda: [])
    monkeypatch.setattr(mido, "get_output_names", lambda: [])
    # Tear down any existing instance
    if FLStudioBridge._instance is not None:
        FLStudioBridge._instance.disconnect()
        FLStudioBridge._instance = None
    yield
    # Clean up after test
    if FLStudioBridge._instance is not None:
        FLStudioBridge._instance.disconnect()
        FLStudioBridge._instance = None


@pytest.fixture
def mock_home(tmp_path, monkeypatch):
    """Keep CLI state in a fresh directory on both POSIX and Windows."""
    from fl_studio_mcp.cli import get_config_path

    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    assert get_config_path() == tmp_path / ".fl_studio_mcp.json"
    return tmp_path


@pytest.fixture
def dry_bridge() -> FLStudioBridge:
    """A pre-connected bridge in dry-run mode — no MIDI hardware required."""
    bridge = FLStudioBridge.get()
    bridge.connect("(test)", dry_run=True)
    return bridge
