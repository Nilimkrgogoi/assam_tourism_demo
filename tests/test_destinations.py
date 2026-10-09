import pytest

def test_get_all_destinations(client):
    res = client.get("/api/public/destinations")
    assert res.status_code == 200
    places = res.json()
    assert len(places) >= 70
    # Every district should have at least 1 destination
    district_ids = {p["district_id"] for p in places}
    assert len(district_ids) == 35, "All 35 Assam districts must have tourist destinations"

def test_filter_destinations_by_district(client):
    # District 15: Golaghat
    res = client.get("/api/public/destinations?district_id=15")
    assert res.status_code == 200
    places = res.json()
    assert len(places) >= 2
    assert all(p["district_name"] == "Golaghat" for p in places)
    assert any("Kaziranga" in p["name"] for p in places)

def test_filter_destinations_by_category(client):
    res = client.get("/api/public/destinations?category=wildlife")
    assert res.status_code == 200
    places = res.json()
    assert len(places) > 0
    assert all(p["category_code"] == "wildlife" for p in places)

def test_search_destinations(client):
    res = client.get("/api/public/destinations?q=Majuli")
    assert res.status_code == 200
    places = res.json()
    assert len(places) >= 3

def test_get_single_destination_detail(client):
    res = client.get("/api/public/destinations/1")
    assert res.status_code == 200
    data = res.json()
    assert data["id"] == 1
    assert "Manas" in data["name"]
    assert data["lat"] is not None
    assert data["lng"] is not None
