import pytest

def test_booking_creation_and_retrieval(client):
    # 1. Login as Tourist
    tourist_login = client.post("/api/auth/login", json={
        "email": "tourist@example.com",
        "password": "Assam@2024"
    }).json()
    tourist_headers = {"Authorization": f"Bearer {tourist_login['access_token']}"}

    # 2. Get approved properties
    props = client.get("/api/public/properties").json()
    assert len(props) > 0
    prop_id = props[0]["id"]

    # 3. Book property
    booking_res = client.post("/api/bookings", json={
        "booking_type": "property",
        "service_id": prop_id,
        "start_date": "2026-11-01",
        "end_date": "2026-11-03",
        "guests_count": 2
    }, headers=tourist_headers)

    assert booking_res.status_code == 201
    booking = booking_res.json()
    assert booking["booking_reference"].startswith("BK-")
    assert booking["service_id"] == prop_id
    assert booking["provider_id"] > 0
    assert booking["district_id"] > 0

    # 4. Retrieve tourist bookings
    my_bookings = client.get("/api/bookings/my", headers=tourist_headers).json()
    assert any(b["id"] == booking["id"] for b in my_bookings)
