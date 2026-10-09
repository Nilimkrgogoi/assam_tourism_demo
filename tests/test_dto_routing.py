import pytest
from app.database.session import SessionLocal

def test_property_dto_approval_workflow(client):
    # 1. Login as Property Owner
    owner_login = client.post("/api/auth/login", json={
        "email": "owner@example.com",
        "password": "Assam@2024"
    }).json()
    owner_token = owner_login["access_token"]
    owner_headers = {"Authorization": f"Bearer {owner_token}"}

    # 2. Submit new homestay
    prop_res = client.post("/api/property-owner/properties", json={
        "property_name": "Test Brahmaputra View Homestay",
        "property_type": "homestay",
        "district_id": 15, # Golaghat
        "pin_code": "785609",
        "theme": "river",
        "address": "Brahmaputra Bank, Bokakhat",
        "property_description": "Tranquil river view homestay near Kaziranga.",
        "total_rooms": 3,
        "max_guest_capacity": 6,
        "price_per_night": 2200,
        "facilities": "Wi-Fi, Parking, Restaurant",
        "front_image_url": "/static/images/homestay_river.jpg"
    }, headers=owner_headers)
    assert prop_res.status_code == 201
    prop = prop_res.json()
    prop_id = prop["id"]
    assert prop["status"] == "pending_dto", "Newly submitted homestay must be in pending_dto status"

    # 3. Login as DTO Golaghat
    dto_login = client.post("/api/auth/login", json={
        "email": "dto.golaghat@assam.gov.in",
        "password": "Assam@2024"
    }).json()
    dto_token = dto_login["access_token"]
    dto_headers = {"Authorization": f"Bearer {dto_token}"}

    # 4. DTO rejects first to test resubmission workflow
    reject_res = client.post(f"/api/dto/properties/{prop_id}/review", json={
        "action": "reject",
        "rejection_reason": "Incomplete fire safety inspection certificate."
    }, headers=dto_headers)
    assert reject_res.status_code == 200
    assert reject_res.json()["status"] == "rejected"
    assert "fire safety" in reject_res.json()["rejection_reason"]

    # 5. Owner resubmits
    resubmit_res = client.post(f"/api/property-owner/properties/{prop_id}/resubmit", headers=owner_headers)
    assert resubmit_res.status_code == 200
    assert resubmit_res.json()["status"] == "pending_dto"

    # 6. DTO approves
    approve_res = client.post(f"/api/dto/properties/{prop_id}/review", json={
        "action": "approve"
    }, headers=dto_headers)
    assert approve_res.status_code == 200
    approved_prop = approve_res.json()
    assert approved_prop["status"] == "approved"
    assert approved_prop["registration_number"].startswith("ASM-TOUR-")

    # Cleanup test property so production DB isn't polluted
    from app.database.session import SessionLocal
    from app.models.property import Property
    with SessionLocal() as session:
        p = session.query(Property).filter(Property.id == prop_id).first()
        if p:
            session.delete(p)
            session.commit()

def test_guide_package_dto_approval_workflow(client):
    # 1. Login as Guide
    guide_login = client.post("/api/auth/login", json={
        "email": "guide@example.com",
        "password": "Assam@2024"
    }).json()
    guide_headers = {"Authorization": f"Bearer {guide_login['access_token']}"}

    # 2. Add guide package
    pkg_res = client.post("/api/guide/packages", json={
        "package_name": "Test Majuli Art & Pottery Trail",
        "destination": "Majuli Island",
        "district_id": 25, # Majuli
        "duration": "1 Day",
        "min_tourists": 1,
        "max_tourists": 6,
        "price_per_person": 1800,
        "description": "Interactive trail visiting indigenous Salmora potteries.",
        "activity_type": "Cultural Heritage Trail"
    }, headers=guide_headers)
    assert pkg_res.status_code == 201
    pkg = pkg_res.json()
    assert pkg["status"] == "pending_dto"

    # 3. DTO Majuli approves
    dto_login = client.post("/api/auth/login", json={
        "email": "dto.majuli@assam.gov.in",
        "password": "Assam@2024"
    }).json()
    dto_headers = {"Authorization": f"Bearer {dto_login['access_token']}"}

    approve_res = client.post(f"/api/dto/guide-packages/{pkg['id']}/review", json={
        "action": "approve"
    }, headers=dto_headers)
    assert approve_res.status_code == 200
    assert approve_res.json()["status"] == "approved"

    # Cleanup test package
    from app.models.guide_package import GuidePackage
    with SessionLocal() as session:
        gp = session.query(GuidePackage).filter(GuidePackage.id == pkg["id"]).first()
        if gp:
            session.delete(gp)
            session.commit()
