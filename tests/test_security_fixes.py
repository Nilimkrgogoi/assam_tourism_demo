import io
import uuid


def test_public_register_blocks_privileged_roles(client):
    for role in ("admin", "super_admin", "dto"):
        res = client.post("/api/auth/register", json={
            "full_name": "Privilege Escalation Attempt",
            "email": f"privesc_{role}_{uuid.uuid4().hex[:6]}@example.com",
            "password": "StrongPassword@123",
            "role": role,
        })
        assert res.status_code in (403, 422), f"Role {role} should not be allowed on public registration"


def test_query_param_userid_auth_bypass_blocked(client):
    res_id = client.get("/api/auth/me?userId=1")
    assert res_id.status_code == 401

    res_demo = client.get("/api/auth/me?userId=usr_dto_glg")
    assert res_demo.status_code == 401


def test_public_upload_requires_authentication(client):
    fake_jpg = io.BytesIO(b"\xff\xd8\xff\xe0" + b"\x00" * 32)
    res = client.post(
        "/api/public/upload-image?category=guide_images",
        files={"file": ("photo.jpg", fake_jpg, "image/jpeg")},
    )
    assert res.status_code == 401


def test_svg_upload_rejected_for_authenticated_user(client):
    login = client.post("/api/auth/login", json={
        "email": "guide@example.com",
        "password": "Assam@2024",
    }).json()
    headers = {"Authorization": f"Bearer {login['access_token']}"}
    svg_payload = io.BytesIO(b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>')
    res = client.post(
        "/api/guide/upload-image",
        files={"file": ("xss.svg", svg_payload, "image/svg+xml")},
        headers=headers,
    )
    assert res.status_code == 400


def test_dto_cannot_dump_all_users(client):
    login = client.post("/api/auth/login", json={
        "email": "dto.golaghat@assam.gov.in",
        "password": "Assam@2024",
    }).json()
    headers = {"Authorization": f"Bearer {login['access_token']}"}
    res = client.get("/api/admin/users", headers=headers)
    assert res.status_code == 403


def test_security_headers_present(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "SAMEORIGIN"
    assert res.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
