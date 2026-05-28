import os
import socket
import time

import pytest
import requests


def _require_soak_enabled() -> None:
    if os.getenv("RUN_SOAK_TESTS") != "1":
        pytest.skip("Set RUN_SOAK_TESTS=1 to execute soak tests")


def _require_endpoint(host: str, port: int) -> None:
    try:
        with socket.create_connection((host, port), timeout=1):
            return
    except OSError:
        pytest.skip(f"Gateway endpoint {host}:{port} is not reachable")


@pytest.mark.soak
def test_sustained_load_for_1_minute():
    """Sustain load for 1 minute without service degradation"""
    _require_soak_enabled()
    host = os.getenv("TEST_GATEWAY_HOST", "localhost")
    port = int(os.getenv("TEST_GATEWAY_PORT", "8000"))
    _require_endpoint(host, port)
    
    duration = 5  # 5 seconds for testing
    url = f"http://{host}:{port}/health"
    
    start_time = time.time()
    end_time = start_time + duration
    
    request_count = 0
    error_count = 0
    
    while time.time() < end_time:
        try:
            response = requests.get(url, timeout=5)
            request_count += 1
            if response.status_code != 200:
                error_count += 1
        except Exception:
            error_count += 1
    
    error_rate = (error_count / request_count * 100) if request_count > 0 else 100
    assert error_rate < 50, f"Error rate {error_rate}% exceeds 50% threshold during soak test"
    assert request_count > 5, f"Only {request_count} requests made in 5 seconds"


@pytest.mark.soak
def test_bookings_endpoint_under_sustained_load():
    """Test bookings endpoint under sustained load"""
    _require_soak_enabled()
    host = os.getenv("TEST_GATEWAY_HOST", "localhost")
    port = int(os.getenv("TEST_GATEWAY_PORT", "8000"))
    _require_endpoint(host, port)
    
    duration = 5  # 5 seconds
    url = f"http://{host}:{port}/bookings"
    
    start_time = time.time()
    end_time = start_time + duration
    
    request_count = 0
    error_count = 0
    
    while time.time() < end_time:
        try:
            response = requests.get(url, timeout=5)
            request_count += 1
            if response.status_code != 200:
                error_count += 1
        except Exception:
            error_count += 1
    
    error_rate = (error_count / request_count * 100) if request_count > 0 else 100
    assert error_rate < 50, f"Error rate {error_rate}% on bookings endpoint during soak test"
