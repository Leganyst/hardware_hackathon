"""Интеграционные тесты REST API."""

from datetime import datetime, timezone

import pytest


@pytest.mark.asyncio
async def test_health(client):
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_default_sensors_loaded(client):
    response = await client.get("/api/v1/sensors")
    assert response.status_code == 200
    payload = response.json()
    slugs = {item["slug"] for item in payload}
    assert {"temperature", "humidity", "smoke", "fire", "vibration"}.issubset(slugs)


@pytest.mark.asyncio
async def test_create_sensor(client):
    response = await client.post(
        "/api/v1/sensors",
        json={"name": "Давление", "slug": "pressure", "unit": "kPa"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["slug"] == "pressure"


@pytest.mark.asyncio
async def test_create_and_list_readings(client):
    ts = datetime.now(timezone.utc).isoformat()
    response = await client.post(
        "/api/v1/readings",
        json={"sensor_slug": "temperature", "value": 23.5, "timestamp": ts},
    )
    assert response.status_code == 201
    resp_list = await client.get("/api/v1/readings", params={"sensor_slug": "temperature"})
    assert resp_list.status_code == 200
    readings = resp_list.json()
    assert len(readings) >= 1
    assert readings[0]["sensor_slug"] == "temperature"


@pytest.mark.asyncio
async def test_bulk_insert(client):
    payload = {
        "items": [
            {"sensor_slug": "temperature", "value": 24.2},
            {"sensor_slug": "humidity", "value": 45.1},
        ]
    }
    response = await client.post("/api/v1/readings/bulk", json=payload)
    assert response.status_code == 202
    assert response.json()["accepted"] == 2


@pytest.mark.asyncio
async def test_summary_endpoint(client):
    response = await client.get("/api/v1/sensors/summary", params={"hours": 24})
    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, list)
    assert payload
