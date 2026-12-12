import pytest

def test_complete_grievance_workflow(client):
    """
    Tests the exact chain requested by user:
    BOOK -> SERVICE -> GRIEVANCE ->
    IDENTIFY PROVIDER -> IDENTIFY DISTRICT -> FIND DTO ->
    DTO INVESTIGATION -> (RESOLVED / ESCALATE / OTHER ACTION) ->
    TOURIST NOTIFIED
    """
    # 1. Login Tourist
    tourist_login = client.post("/api/auth/login", json={
        "email": "tourist@example.com",
        "password": "Assam@2024"
    }).json()
    tourist_headers = {"Authorization": f"Bearer {tourist_login['access_token']}"}

    # 2. Get an existing Golaghat booking for the tourist
    bookings = client.get("/api/bookings/my", headers=tourist_headers).json()
    assert len(bookings) > 0
    booking = next((b for b in bookings if b["district_id"] == 15), bookings[0])
    booking_id = booking["id"]

    # 3. TOURIST FILES GRIEVANCE
    grv_res = client.post("/api/grievances", json={
        "booking_id": booking_id,
        "category": "Overcharging / Pricing Dispute",
        "description": "Extra unexpected safari maintenance levy was charged contrary to registered rate."
    }, headers=tourist_headers)

    assert grv_res.status_code == 201
    grv = grv_res.json()
    grv_id = grv["id"]

    # Step: Verify PROVIDER IDENTIFIED
    assert grv["provider_id"] == booking["provider_id"]
    assert grv["provider_name"] == booking["provider_name"]

    # Step: Verify DISTRICT IDENTIFIED
    assert grv["district_id"] == booking["district_id"]

    # Step: Verify FIND DTO
    assert grv["assigned_dto_id"] is not None

    # Initial status is investigating
    assert grv["status"] == "investigating"
    assert grv["tourist_notified"] is False

    # 4. DTO INVESTIGATION
    # Login as DTO Golaghat
    dto_login = client.post("/api/auth/login", json={
        "email": "dto.golaghat@assam.gov.in",
        "password": "Assam@2024"
    }).json()
    dto_headers = {"Authorization": f"Bearer {dto_login['access_token']}"}

    # DTO Investigates and decides: RESOLVED
    inv_res = client.post(f"/api/dto/grievances/{grv_id}/investigate", json={
        "status": "resolved",
        "dto_decision": "resolved",
        "dto_investigation_notes": "DTO conducted inquiry under Section 8. Provider refunded unauthorized surcharge ₹500 to tourist.",
        "tourist_notified": True
    }, headers=dto_headers)

    assert inv_res.status_code == 200
    updated_grv = inv_res.json()

    # Step: Verify DTO Decision
    assert updated_grv["status"] == "resolved"
    assert updated_grv["dto_decision"] == "resolved"

    # Step: Verify TOURIST NOTIFIED
    assert updated_grv["tourist_notified"] is True

    # 5. Tourist receives notification
    notifs = client.get("/api/tourist/notifications", headers=tourist_headers).json()
    assert any("RESOLVED" in n["title"] or updated_grv["grievance_number"] in n["title"] for n in notifs)

def test_direct_user_grievance_submission_without_booking(client):
    # 1. Login Tourist
    tourist_login = client.post("/api/auth/login", json={
        "email": "tourist@example.com",
        "password": "Assam@2024"
    }).json()
    tourist_headers = {"Authorization": f"Bearer {tourist_login['access_token']}"}

    # 2. Tourist files direct grievance without booking
    res = client.post("/api/grievances", json={
        "district_id": 15, # Golaghat
        "provider_name": "Kaziranga River Boat Agency",
        "service_type": "cruise",
        "category": "Overcharging / Pricing Dispute",
        "description": "Ferry boat service charged double the statutory fee without safety lifejackets."
    }, headers=tourist_headers)

    assert res.status_code == 201, res.text
    grv = res.json()
    assert grv["district_id"] == 15
    assert grv["provider_name"] == "Kaziranga River Boat Agency"
    assert grv["status"] == "investigating"
    assert "GRV-" in grv["grievance_number"]
    assert "GOL" in grv["grievance_number"]

    # 3. Tourist views their complaints list
    my_grvs = client.get("/api/grievances/my", headers=tourist_headers).json()
    assert any(g["id"] == grv["id"] for g in my_grvs)

