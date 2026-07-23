import re

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_metrics_endpoint_returns_200_after_traffic():
    for _ in range(3):
        client.post("/echo", json={"message": "hello"})

    for _ in range(2):
        client.get("/sum?a=1&b=2")

    response = client.get("/metrics")

    assert response.status_code == 200


def test_metrics_body_contains_three_metric_families():
    response = client.get("/metrics")

    assert "requests_total" in response.text
    assert "request_latency_seconds" in response.text
    assert "inflight_requests" in response.text


def test_echo_counter_has_expected_value():
    for _ in range(3):
        client.post("/echo", json={"message": "hello"})

    response = client.get("/metrics")

    match = re.search(
        r'requests_total\{path="/echo",status="200"\}\s+([0-9.]+)',
        response.text,
    )

    assert match is not None
    assert float(match.group(1)) >= 3


def test_x_request_id_header_set_on_every_non_metrics_response():
    response1 = client.post("/echo", json={"message": "hello"})
    response2 = client.get("/sum?a=5&b=7")

    assert "X-Request-ID" in response1.headers
    assert response1.headers["X-Request-ID"] != ""

    assert "X-Request-ID" in response2.headers
    assert response2.headers["X-Request-ID"] != ""