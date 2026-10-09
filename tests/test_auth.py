import pytest
import uuid

def test_tourist_registration_has_no_district(client):
    unique_email = f"tourist_{uuid.uuid4().hex[:6]}@example.com"
    res = client.post("/api/auth/register", json={
        "full_name": "Test Tourist User",
        "email": unique_email,
        "phone": "+91 98765 00001",
        "password": "Password@123",
        "role": "tourist",
        "district_code": "golaghat" # should be ignored for tourist
    })
    assert res.status_code == 201
    data = res.json()
    assert data["role"] == "tourist"
    assert data["district_id"] is None, "Tourists must never have an assigned district"

def test_guide_registration_requires_and_assigns_district(client):
    unique_email = f"guide_{uuid.uuid4().hex[:6]}@example.com"
    res = client.post("/api/auth/register", json={
        "full_name": "Test Guide User",
        "email": unique_email,
        "phone": "+91 98765 00002",
        "password": "Password@123",
        "role": "guide",
        "district_code": "golaghat"
    })
    assert res.status_code == 201
    data = res.json()
    assert data["role"] == "guide"
    assert data["district_id"] is not None, "Guides must have an assigned district for DTO routing"

def test_owner_registration_assigns_district(client):
    unique_email = f"owner_{uuid.uuid4().hex[:6]}@example.com"
    res = client.post("/api/auth/register", json={
        "full_name": "Test Owner User",
        "email": unique_email,
        "phone": "+91 98765 00003",
        "password": "Password@123",
        "role": "property_owner",
        "district_code": "majuli"
    })
    assert res.status_code == 201
    data = res.json()
    assert data["role"] == "property_owner"
    assert data["district_id"] is not None

def test_login_success(client):
    res = client.post("/api/auth/login", json={
        "email": "tourist@example.com",
        "password": "Assam@2024"
    })
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["role"] == "tourist"

def test_login_invalid_credentials(client):
    res = client.post("/api/auth/login", json={
        "email": "tourist@example.com",
        "password": "WrongPassword"
    })
    assert res.status_code == 401
