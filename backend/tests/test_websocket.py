"""Tests for the multi-user WebSocket synchronization."""


def test_websocket_receives_presence_and_anchor_events(client, anchor_payload):
    with client.websocket_connect("/ws/anchors") as websocket:
        presence = websocket.receive_json()
        assert presence["type"] == "presence"
        assert presence["count"] == 1

        created = client.post("/api/v1/anchors", json=anchor_payload)
        assert created.status_code == 201
        event = websocket.receive_json()
        assert event["type"] == "anchor.created"
        assert event["anchor"]["id"] == created.json()["id"]

        anchor_id = created.json()["id"]
        client.delete(f"/api/v1/anchors/{anchor_id}")
        event = websocket.receive_json()
        assert event["type"] == "anchor.deleted"
        assert event["anchor"]["id"] == anchor_id


def test_websocket_second_client_gets_presence_update(client):
    with client.websocket_connect("/ws/anchors") as first:
        assert first.receive_json()["count"] == 1
        with client.websocket_connect("/ws/anchors") as second:
            assert second.receive_json()["count"] == 2
            # The first client also receives the updated presence.
            assert first.receive_json()["count"] == 2
