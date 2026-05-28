import os
import socket
import statistics
import time

import pytest
import requests


def _require_perf_enabled() -> None:
    if os.getenv("RUN_PERF_TESTS") != "1":
        pytest.skip("Set RUN_PERF_TESTS=1 to execute performance tests")


def _require_endpoint(host: str, port: int) -> None:
    try:
        with socket.create_connection((host, port), timeout=1):
            return
    except OSError:
        pytest.skip(f"Gateway endpoint {host}:{port} is not reachable")


@pytest.mark.perf
def test_gateway_p95_latency_baseline():
    """Measure P95 latency of gateway health endpoint"""
    _require_perf_enabled()
    host = os.getenv("TEST_GATEWAY_HOST", "localhost")
    port = int(os.getenv("TEST_GATEWAY_PORT", "8000"))
    request_count = int(os.getenv("PERF_REQUEST_COUNT", "50"))
    p95_threshold = float(os.getenv("PERF_P95_SECONDS", "0.5"))
    _require_endpoint(host, port)
    
    url = f"http://{host}:{port}/health"
    durations = []
    
    for _ in range(request_count):
        start = time.perf_counter()
        response = requests.get(url, timeout=2)
        durations.append(time.perf_counter() - start)
        assert response.status_code == 200
    
    if len(durations) < 2:
        pytest.fail("Not enough measurements collected")
    
    quantiles = statistics.quantiles(durations, n=100, method="inclusive")
    p95 = quantiles[94]
    assert p95 <= p95_threshold, f"P95 latency {p95}s exceeds threshold {p95_threshold}s"


@pytest.mark.perf
def test_bookings_endpoint_p95_latency():
    """Measure P95 latency of bookings list endpoint"""
    _require_perf_enabled()
    host = os.getenv("TEST_GATEWAY_HOST", "localhost")
    port = int(os.getenv("TEST_GATEWAY_PORT", "8000"))
    request_count = int(os.getenv("PERF_REQUEST_COUNT", "50"))
    p95_threshold = float(os.getenv("PERF_P95_SECONDS", "0.5"))
    _require_endpoint(host, port)
    
    url = f"http://{host}:{port}/bookings"
    durations = []
    
    for _ in range(request_count):
        start = time.perf_counter()
        response = requests.get(url, timeout=2)
        durations.append(time.perf_counter() - start)
        assert response.status_code == 200
    
    if len(durations) < 2:
        pytest.fail("Not enough measurements collected")
    
    quantiles = statistics.quantiles(durations, n=100, method="inclusive")
    p95 = quantiles[94]
    assert p95 <= p95_threshold, f"P95 latency {p95}s exceeds threshold {p95_threshold}s"
