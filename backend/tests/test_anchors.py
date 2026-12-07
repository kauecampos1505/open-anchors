"""Tests for the Anchor API: CRUD, proximity search, validation."""

import pytest


def test_health_endpoint(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "open-anchors"
    assert body["localization_configured"] is False


def test_create_and_get_anchor(client, anchor_payload):
    created = client.post("/api/v1/anchors", json=anchor_payload)
    assert created.status_code == 201, created.text
    body = created.json()
    assert body["name"] == anchor_payload["name"]
    assert body["geopose"]["position"]["lat"] == -23.5505
    assert body["geopose"]["quaternion"]["w"] == 1.0
    assert body["tags"] == ["praça", "história"]

    fetched = client.get(f"/api/v1/anchors/{body['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == body["id"]


def test_create_anchor_with_ypr_angles(client, anchor_payload):
    payload = dict(anchor_payload)
    payload.pop("quaternion")
    payload["angles"] = {"yaw": 90.0, "pitch": 0.0, "roll": 0.0}
    created = client.post("/api/v1/anchors?form=ypr", json=payload)
    assert created.status_code == 201, created.text
    assert created.json()["geopose"]["angles"]["yaw"] == pytest.approx(90.0)


def test_create_anchor_rejects_bad_coordinates(client, anchor_payload):
    payload = dict(anchor_payload)
    payload["position"] = {"lat": 200.0, "lon": 0.0, "h": 0.0}
    response = client.post("/api/v1/anchors", json=payload)
    assert response.status_code == 422


def test_create_anchor_rejects_non_unit_quaternion(client, anchor_payload):
    payload = dict(anchor_payload)
    payload["quaternion"] = {"x": 1.0, "y": 1.0, "z": 0.0, "w": 0.0}
    response = client.post("/api/v1/anchors", json=payload)
    assert response.status_code == 422


def test_update_and_delete_anchor(client, anchor_payload):
    created = client.post("/api/v1/anchors", json=anchor_payload).json()
    anchor_id = created["id"]

    updated = client.put(
        f"/api/v1/anchors/{anchor_id}",
        json={"name": "Novo nome", "tags": ["atualizado"]},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Novo nome"
    assert updated.json()["tags"] == ["atualizado"]

    deleted = client.delete(f"/api/v1/anchors/{anchor_id}")
    assert deleted.status_code == 204
    assert client.get(f"/api/v1/anchors/{anchor_id}").status_code == 404


def test_get_missing_anchor_returns_404(client):
    assert client.get("/api/v1/anchors/does-not-exist").status_code == 404


def test_nearby_search_orders_by_distance(client, anchor_payload):
    near = dict(anchor_payload, name="Perto")
    far = dict(anchor_payload, name="Longe")
    far["position"] = {"lat": -23.5405, "lon": -46.6333, "h": 760.0}  # ~1.1 km away
    client.post("/api/v1/anchors", json=near)
    client.post("/api/v1/anchors", json=far)

    response = client.get(
        "/api/v1/anchors/nearby",
        params={"lat": -23.5505, "lon": -46.6333, "radius_m": 500},
    )
    assert response.status_code == 200
    names = [a["name"] for a in response.json()]
    assert names == ["Perto"]

    response = client.get(
        "/api/v1/anchors/nearby",
        params={"lat": -23.5505, "lon": -46.6333, "radius_m": 2000},
    )
    names = [a["name"] for a in response.json()]
    assert names == ["Perto", "Longe"]


def test_list_anchors_filters_by_tag(client, anchor_payload):
    client.post("/api/v1/anchors", json=anchor_payload)
    other = dict(anchor_payload, name="Outro", tags=["outro"])
    client.post("/api/v1/anchors", json=other)

    response = client.get("/api/v1/anchors", params={"tag": "praça"})
    assert [a["name"] for a in response.json()] == ["Praça da Sé — placa"]


def test_localize_without_backend_returns_501(client):
    response = client.post(
        "/api/v1/localize",
        files={"image": ("photo.jpg", b"fake-bytes", "image/jpeg")},
    )
    assert response.status_code == 501
    assert "not configured" in response.json()["detail"]


def test_scan_upload_and_list(client):
    response = client.post(
        "/api/v1/scans",
        files={"file": ("scan.zip", b"PK\x03\x04fake", "application/zip")},
        data={"map_name": "praca-se", "note": "teste"},
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["status"] == "uploaded"
    assert body["map_name"] == "praca-se"

    listed = client.get("/api/v1/scans")
    assert len(listed.json()) == 1
