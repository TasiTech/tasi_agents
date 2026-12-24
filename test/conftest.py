"""Explicit fixtures for legacy execution unit tests. All other tests use Web defaults."""

import pytest


@pytest.fixture
def development_tools(monkeypatch):
    """Run local backend units with synthetic, trusted development identities."""
    from src.agent import vm

    for key in ("HOST", "PORT", "CA", "CERT", "KEY", "USERS"):
        monkeypatch.delenv("TASI_VM_" + key, raising=False)
    monkeypatch.setenv("TASI_REQUIRE_VM", "false")
    monkeypatch.setenv("TASI_ALLOW_LOCAL_EXECUTION", "true")
    # These units provide synthetic owners instead of running a user directory.
    # Request identity checks remain active. Real role tests use test_vm_defaults.
    monkeypatch.setattr(vm, "_local_admin", lambda user: bool(user))
