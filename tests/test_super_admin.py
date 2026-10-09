import pytest
import uuid

def test_super_admin_login_and_privileges(client):
    # 1. Login as Super Admin
    login_res = client.post("/api/auth/login", json={
        "email": "superadmin@assamtourism.gov.in",
        "password": "Assam@2024"
    })
    assert login_res.status_code == 200
    data = login_res.json()
    assert data["role"] == "super_admin"
    assert "access_token" in data
    token = data["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Super Admin can view all system users
    users_res = client.get("/api/admin/users", headers=headers)
    assert users_res.status_code == 200
    users = users_res.json()
    assert len(users) >= 5
    assert any(u["role"] == "super_admin" for u in users)

    # 3. Super Admin can view system stats
    stats_res = client.get("/api/admin/system-stats", headers=headers)
    assert stats_res.status_code == 200
    stats = stats_res.json()
    assert stats["total_districts"] == 35
    assert stats["super_admins"] >= 1

    # 4. Super Admin can access DTO queues as well
    dto_dash = client.get("/api/dto/dashboard", headers=headers)
    assert dto_dash.status_code == 200

def test_super_admin_add_dto_officer_and_dto_login(client):
    # 1. Login as Super Admin
    login_res = client.post("/api/auth/login", json={
        "email": "superadmin@assamtourism.gov.in",
        "password": "Assam@2024"
    })
    assert login_res.status_code == 200
    admin_headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    # 2. Super Admin adds DTO officer credentials for a district
    uid = uuid.uuid4().hex[:6]
    dto_email = f"dto.test_{uid}@assam.gov.in"
    dto_password = "SecureDtoPassword@2024"

    create_res = client.post("/api/admin/dto-officers", json={
        "full_name": "DTO Test District Officer",
        "email": dto_email,
        "phone": "+91 361 223344",
        "district_id": 1, # Baksa district
        "password": dto_password,
        "designation": "District Tourism Officer (DTO)",
        "jurisdiction": "Baksa District Tourism Jurisdiction"
    }, headers=admin_headers)

    assert create_res.status_code == 200, create_res.text
    dto_created = create_res.json()
    assert dto_created["email"] == dto_email
    assert dto_created["role"] == "dto"
    assert dto_created["district_id"] == 1

    # 3. The new DTO officer logs in using their newly created credentials
    dto_login = client.post("/api/auth/login", json={
        "email": dto_email,
        "password": dto_password
    })
    assert dto_login.status_code == 200
    dto_data = dto_login.json()
    assert dto_data["role"] == "dto"
    assert dto_data["district_id"] == 1
    dto_token = dto_data["access_token"]
    dto_headers = {"Authorization": f"Bearer {dto_token}"}

    # 4. The DTO officer accesses their DTO home panel
    dto_dash = client.get("/api/dto/dashboard", headers=dto_headers)
    assert dto_dash.status_code == 200
    dash_data = dto_dash.json()
    assert dash_data["district"] == "Baksa"
    assert dash_data["officer_name"] == "DTO Test District Officer"

def test_super_admin_can_see_everything_in_database(client):
    # 1. Login as Super Admin
    login_res = client.post("/api/auth/login", json={
        "email": "superadmin@assamtourism.gov.in",
        "password": "Assam@2024"
    })
    admin_headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    # 2. View all DTO officers
    officers_res = client.get("/api/admin/dto-officers", headers=admin_headers)
    assert officers_res.status_code == 200
    assert isinstance(officers_res.json(), list)

    # 3. View statewide properties
    props_res = client.get("/api/admin/properties", headers=admin_headers)
    assert props_res.status_code == 200
    assert len(props_res.json()) >= 1

    # 4. View statewide guide packages
    pkgs_res = client.get("/api/admin/guide-packages", headers=admin_headers)
    assert pkgs_res.status_code == 200
    assert len(pkgs_res.json()) >= 1

    # 5. View statewide bookings
    bks_res = client.get("/api/admin/bookings", headers=admin_headers)
    assert bks_res.status_code == 200
    assert len(bks_res.json()) >= 1

    # 6. View statewide grievances
    grvs_res = client.get("/api/admin/grievances", headers=admin_headers)
    assert grvs_res.status_code == 200
    assert len(grvs_res.json()) >= 1

    # 7. View statewide reviews
    revs_res = client.get("/api/admin/reviews", headers=admin_headers)
    assert revs_res.status_code == 200

    # 8. Raw Database Explorer: List all database tables
    tables_res = client.get("/api/admin/db/tables", headers=admin_headers)
    assert tables_res.status_code == 200
    tables = tables_res.json()["tables"]
    table_names = [t["name"] for t in tables]
    assert "users" in table_names
    assert "districts" in table_names
    assert "properties" in table_names
    assert "officers" in table_names

    # 9. Raw Database Explorer: Query specific table data
    table_data_res = client.get("/api/admin/db/table/districts", headers=admin_headers)
    assert table_data_res.status_code == 200
    dist_table = table_data_res.json()
    assert dist_table["total_count"] == 35
    assert len(dist_table["rows"]) == 35
    assert "name" in dist_table["columns"]

