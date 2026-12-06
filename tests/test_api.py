"""API tests: receive, dedupe, validation, auth, analytics."""
import uuid

from conftest import HEADERS, API_KEY


def _payload(text="Two people are trapped", **extra):
    body = {
        "message_id": str(uuid.uuid4()),
        "message": text,
        "sender_id": "PHONE-TEST",
    }
    body.update(extra)
    return body


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "online"


def test_receive_sets_server_route_and_hop(client):
    r = client.post("/api/messages/receive", json=_payload(), headers=HEADERS)
    assert r.status_code == 200
    data = r.json()
    assert data["route"] == ["PHONE-TEST", "GATEWAY"]
    assert data["hop_count"] == 1
    assert data["status"] == "classified"
    assert data["simulated"] is False


def test_receive_ignores_client_supplied_route(client):
    # A malicious client tries to claim 5 hops; the server must override it.
    body = _payload(route=["X", "R1", "R2", "R3", "GATEWAY"], hop_count=5)
    data = client.post("/api/messages/receive", json=body, headers=HEADERS).json()
    assert data["route"] == ["PHONE-TEST", "GATEWAY"]
    assert data["hop_count"] == 1


def test_dedupe_same_message_id(client):
    body = _payload()
    first = client.post("/api/messages/receive", json=body, headers=HEADERS).json()
    second = client.post("/api/messages/receive", json=body, headers=HEADERS).json()
    assert first["id"] == second["id"]
    assert len(client.get("/api/messages", headers=HEADERS).json()) == 1


def test_simulated_flag_is_stored(client):
    data = client.post(
        "/api/messages/receive", json=_payload(simulated=True), headers=HEADERS
    ).json()
    assert data["simulated"] is True


def test_validation_too_short(client):
    r = client.post("/api/messages/receive", json=_payload(text="hi"), headers=HEADERS)
    assert r.status_code == 422
    assert "detail" in r.json()


def test_validation_missing_message_id(client):
    r = client.post(
        "/api/messages/receive", json={"message": "flood everywhere"}, headers=HEADERS
    )
    assert r.status_code == 422


def test_auth_required(client):
    r = client.post("/api/messages/receive", json=_payload(), headers={})
    assert r.status_code == 401


def test_auth_wrong_key(client):
    r = client.post(
        "/api/messages/receive", json=_payload(), headers={"X-API-Key": "wrong"}
    )
    assert r.status_code == 401


def test_analytics(client):
    client.post(
        "/api/messages/receive",
        json=_payload("Two people are trapped"),
        headers=HEADERS,
    )
    client.post(
        "/api/messages/receive",
        json=_payload("There is smoke and fire"),
        headers=HEADERS,
    )
    a = client.get("/api/analytics", headers=HEADERS).json()
    assert a["total"] == 2
    assert a["by_priority"]["CRITICAL"] == 1
    assert a["classified"] == 2
    assert a["simulated"] == 0


def test_get_by_message_id_and_404(client):
    body = _payload()
    created = client.post("/api/messages/receive", json=body, headers=HEADERS).json()
    by_uuid = client.get(f"/api/messages/{body['message_id']}", headers=HEADERS)
    by_display = client.get(f"/api/messages/{created['id']}", headers=HEADERS)
    missing = client.get("/api/messages/does-not-exist", headers=HEADERS)
    assert by_uuid.status_code == 200
    assert by_display.status_code == 200
    assert missing.status_code == 404


def test_websocket_broadcast(client):
    with client.websocket_connect(f"/ws/live?api_key={API_KEY}") as ws:
        client.post("/api/messages/receive", json=_payload(), headers=HEADERS)
        message = ws.receive_json()
        assert message["type"] == "incident_received"


def test_websocket_rejects_bad_key(client):
    import pytest
    from starlette.websockets import WebSocketDisconnect

    with pytest.raises(WebSocketDisconnect):
        with client.websocket_connect("/ws/live?api_key=nope") as ws:
            ws.receive_json()
