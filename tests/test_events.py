import pytest

def test_get_all_events(client):
    res = client.get("/api/public/events")
    assert res.status_code == 200
    events = res.json()
    assert len(events) >= 8
    # Must include concerts
    assert any(e["category_code"] == "concert" for e in events)

def test_filter_events_by_category(client):
    res = client.get("/api/public/events?event_type=concert")
    assert res.status_code == 200
    events = res.json()
    assert len(events) >= 2
    assert all(e["category_code"] == "concert" for e in events)

def test_search_events_by_artist_or_keyword(client):
    res = client.get("/api/public/events?q=Papon")
    assert res.status_code == 200
    events = res.json()
    assert len(events) >= 1
    assert any("Rongali" in e["title"] for e in events)

def test_get_single_event_detail(client):
    res = client.get("/api/public/events/1")
    assert res.status_code == 200
    ev = res.json()
    assert ev["id"] == 1
    assert "Rongali" in ev["title"]
    assert "Papon" in ev["artists"] or any("Papon" in a for a in ev["artists"])

def test_dto_create_and_delete_event(client):
    # 1. Login as DTO Golaghat
    dto_login = client.post("/api/auth/login", json={
        "email": "dto.golaghat@assam.gov.in",
        "password": "Assam@2024"
    }).json()
    dto_token = dto_login["access_token"]
    dto_headers = {"Authorization": f"Bearer {dto_token}"}

    # 2. Create Event as DTO
    create_res = client.post("/api/dto/events", json={
        "title": "Kaziranga Spring Hornbill & Music Gala",
        "category": "Concert & Music Extravaganza",
        "category_code": "concert",
        "venue": "Kohora Open Stage, Kaziranga",
        "dates": "November 24 – 27, 2026",
        "month": "NOV",
        "day": "24-27",
        "ticket_price": "Free Public Entry",
        "artists": "Zubeen Garg, Local Karbi Ensembles",
        "highlights": "Open-air amphitheater, Orchid exhibitions",
        "description": "Special musical evening celebrating wildlife conservation."
    }, headers=dto_headers)
    assert create_res.status_code == 200
    res_data = create_res.json()
    assert res_data["status"] == "success"
    event_id = res_data["event"]["id"]
    assert res_data["event"]["title"] == "Kaziranga Spring Hornbill & Music Gala"
    assert res_data["event"]["district_id"] == 15

    # 3. Check that it is accessible publicly
    public_res = client.get(f"/api/public/events/{event_id}")
    assert public_res.status_code == 200
    assert public_res.json()["title"] == "Kaziranga Spring Hornbill & Music Gala"

    # 4. Check DTO list
    dto_list_res = client.get("/api/dto/events", headers=dto_headers)
    assert dto_list_res.status_code == 200
    dto_events = dto_list_res.json()
    assert any(e["id"] == event_id for e in dto_events)

    # 5. Delete Event
    del_res = client.delete(f"/api/dto/events/{event_id}", headers=dto_headers)
    assert del_res.status_code == 200

    # 6. Verify deleted
    get_del = client.get(f"/api/public/events/{event_id}")
    assert get_del.status_code == 404

