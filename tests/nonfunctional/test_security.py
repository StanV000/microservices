import importlib.util
import os
import subprocess
import sys

import pytest


def _require_security_enabled() -> None:
    if os.getenv("RUN_SECURITY_TESTS") != "1":
        pytest.skip("Set RUN_SECURITY_TESTS=1 to execute security scans")


@pytest.mark.security
def test_bandit_scan_services():
    """Scan services code for security issues with bandit"""
    _require_security_enabled()
    if importlib.util.find_spec("bandit") is None:
        pytest.skip("bandit is not installed")
    
    result = subprocess.run(
        [sys.executable, "-m", "bandit", "-q", "-r", "services"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"Bandit found security issues:\n{result.stdout}{result.stderr}"


@pytest.mark.security
def test_pip_audit_dependencies():
    """Scan dependencies for known vulnerabilities"""
    _require_security_enabled()
    if importlib.util.find_spec("pip_audit") is None:
        pytest.skip("pip-audit is not installed")
    
    result = subprocess.run(
        [sys.executable, "-m", "pip_audit", "-r", "requirements.txt"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"Vulnerabilities found:\n{result.stdout}{result.stderr}"
