from io import BytesIO
import json
import uuid

from fastapi.testclient import TestClient
from PIL import Image
from pymongo import MongoClient
from pymongo.errors import PyMongoError
import pytest

from app.core.config import settings
from app.main import app


@pytest.fixture
def cvki_database(monkeypatch):
    client = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=1000)
    try:
        try:
            client.admin.command("ping")
        except PyMongoError:
            pytest.skip("A dedicated MongoDB instance is required for the persistence test.")
        db_name = f"cvki_ci_{uuid.uuid4().hex}"
        monkeypatch.setattr(settings, "MONGODB_DB_NAME", db_name)
        monkeypatch.setattr(settings, "CV_ENABLED", False)
        monkeypatch.setattr(settings, "NLP_ENABLED", False)
        try:
            yield client[db_name]
        finally:
            client.drop_database(db_name)
    finally:
        client.close()


def test_manual_report_with_photo_uses_private_persistence(cvki_database):
    password = "Civic-report-test-2026!"
    original_origin = settings.allowed_cors_origins[0]
    with TestClient(app, headers={"Origin": original_origin}) as client:
        account = client.post("/api/v1/auth/register", json={
            "email": "citizen@example.test", "password": password, "full_name": "Test Citizen",
            "city": "Modinagar", "locality": "Test area", "preferred_language": "en",
        })
        assert account.status_code == 201, account.text
        assert account.json()["user"]["full_name"] == "Test Citizen"
        profile = client.patch("/api/v1/auth/me", json={"locality": "Updated area"})
        assert profile.status_code == 200, profile.text
        assert profile.json()["locality"] == "Updated area"

        response = client.post("/api/v1/complaint/draft", json={
            "detection": {"class_name": "garbage_overflow", "confidence": 0, "source": "manual"},
            "subcategory": "Illegal dumping",
        })
        assert response.status_code == 200, response.text
        draft = response.json()
        report = {
            "issue": {
                "class_name": "garbage_overflow", "source": "manual", "confidence": 0,
                "label": draft["issue_label"], "severity": draft["severity"], "subcategory": "Illegal dumping",
            },
            "location": {"latitude": 28.83, "longitude": 77.54, "city": "Modinagar"},
            "complaint": {"language": "en", "title": draft["title"], "description": draft["description"]},
        }
        image = BytesIO()
        Image.new("RGB", (32, 32), "green").save(image, format="PNG")
        created = client.post(
            "/api/v1/complaint/cases/with-photo", data={"report": json.dumps(report)},
            files={"photo": ("evidence.png", image.getvalue(), "image/png")},
        )
        assert created.status_code == 200, created.text
        case = created.json()
        assert case["issue"]["subcategory"] == "Illegal dumping"
        assert case["has_photo"] and "photo_blob" not in case
        reference = case["reference_id"]
        endpoint = f"/api/v1/complaint/cases/{reference}/photo"
        saved = cvki_database.complaint_cases.find_one({"reference_id": reference})
        assert saved["photo_blob"].startswith(b"\xff\xd8")
        assert client.get(endpoint).headers["content-type"] == "image/jpeg"
        assert client.get("/api/v1/complaint/cases/map").json()["mapped_cases"][0]["reference_id"] == reference

        old_token = client.cookies[settings.AUTH_COOKIE_NAME]
        changed = client.post("/api/v1/auth/me/password", json={
            "current_password": password, "new_password": "Another-civic-test-password",
        })
        assert changed.status_code == 204, changed.text
        assert client.get(endpoint, headers={"Authorization": f"Bearer {old_token}"}).status_code == 401
        other = client.post("/api/v1/auth/register", json={"email": "other@example.test", "password": password})
        assert other.status_code == 201, other.text
        assert client.get(endpoint).status_code == 404
        assert client.get("/api/v1/complaint/cases/map").json()["mapped_cases"] == []

        directory = client.get("/api/v1/departments", params={"state": "Uttar Pradesh", "city": "Modinagar"})
        assert directory.status_code == 200, directory.text
        entries = {entry["slug"]: entry for entry in directory.json()}
        assert "muradnagar-municipal-council" not in entries
        updated_entry = {**entries["modinagar-municipal-council"], "scope": "Municipal council pilot entry"}
        update_url = "/api/v1/departments/modinagar-municipal-council"
        assert client.put(update_url, json=updated_entry).status_code == 403
        cvki_database.users.update_one({"email": "other@example.test"}, {"$set": {"role": "admin"}})
        assert client.put(update_url, json=updated_entry).status_code == 200
        refreshed = client.get("/api/v1/departments?city=Modinagar")
        assert any(entry["scope"] == "Municipal council pilot entry" for entry in refreshed.json())


def test_report_photo_is_reencoded_and_strips_metadata():
    from app.services.report_photo import InvalidReportPhoto, normalize_report_photo

    source = BytesIO()
    metadata = Image.Exif()
    metadata[270] = "Example source metadata"
    Image.new("RGB", (30, 20)).save(source, format="JPEG", exif=metadata)
    with Image.open(BytesIO(normalize_report_photo(source.getvalue()))) as result:
        assert result.format == "JPEG"
        assert len(result.getexif()) == 0
    with pytest.raises(InvalidReportPhoto):
        normalize_report_photo(b"invalid photo")


def test_category_and_subcategory_are_validated_together():
    from app.services.complaint import UnsupportedIssueError, get_issue_definition

    assert get_issue_definition("garbage_overflow", "Illegal dumping").severity == "medium"
    assert get_issue_definition("open_blocked_drain", "Blocked channel").severity == "high"
    with pytest.raises(UnsupportedIssueError):
        get_issue_definition("garbage_overflow", "Blocked channel")
