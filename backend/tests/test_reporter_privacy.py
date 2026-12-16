from datetime import datetime, timezone
from unittest.mock import AsyncMock

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.deps import AuthenticatedUser, get_current_user
from app.api.v1 import complaint, knowledge_graph, notifications
from app.schemas.complaint_case import ComplaintCase
from app.schemas.knowledge_graph import KnowledgeGraphSubgraph
from app.schemas.notification import NotificationListResponse


OWN = "CVKI-20261216-AAAAAA"
OTHER = "CVKI-20261216-BBBBBB"
NOW = datetime.now(timezone.utc)


def test_reporter_case_and_notification_hide_legacy_duplicate_reference(monkeypatch):
    case = ComplaintCase.model_validate({
        "reference_id": OWN,
        "user_id": "citizen-one",
        "status": "submitted_to_cvki",
        "created_at": NOW,
        "issue": {
            "class_name": "open_blocked_drain", "label": "Drain", "severity": "high",
            "confidence": 0.0,
        },
        "location": {},
        "authority": {"authority_status": "not_verified"},
        "complaint": {"language": "en", "title": "Drain report", "description": "Test description"},
        "follow_up": {"guidance": "Test guidance"},
        "duplicate_analysis": {
            "classification": "possible_duplicate", "similarity_score": 0.8,
            "matched_reference_id": OTHER, "distance_meters": 6, "time_difference_hours": 0.5,
            "issue_match": True, "reason": "A report was filed 6 meters away half an hour ago.",
        },
        "priority_analysis": {
            "priority_score": 52, "priority_level": "P3", "risk_level": "Medium",
            "reasons": [f"A nearby similar report may describe the same incident (reference {OTHER}); recurrence is evaluated separately."],
        },
    })
    notification = {
        "notification_id": "test-notification", "reference_id": OWN, "user_id": "citizen-one",
        "type": "duplicate_detected", "title": "Similar report",
        "message": f"Your complaint matches related case {OTHER}.",
        "metadata": {"matched_reference_id": OTHER, "classification": "possible_duplicate"},
        "created_at": NOW,
    }
    batch = NotificationListResponse.model_validate({
        "items": [notification], "total": 1, "page": 1, "page_size": 20,
        "pages": 1, "unread_count": 1,
    })
    monkeypatch.setattr(complaint, "get_case", AsyncMock(return_value=case))
    monkeypatch.setattr(notifications, "list_user_notifications", AsyncMock(return_value=batch))
    monkeypatch.setattr(notifications, "mark_notification_as_read", AsyncMock(return_value=batch.items[0]))

    app = FastAPI()
    app.include_router(complaint.router, prefix="/complaint")
    app.include_router(notifications.router, prefix="/notifications")
    app.dependency_overrides[get_current_user] = lambda: AuthenticatedUser(
        user_id="citizen-one", email="qa@example.test", role="citizen",
    )
    with TestClient(app) as client:
        case_response = client.get(f"/complaint/cases/{OWN}")
        listing = client.get("/notifications")
        marked = client.post("/notifications/test-notification/read")

    for response in (case_response, listing, marked):
        assert response.status_code == 200
        assert OTHER not in response.text
        assert OWN in response.text
    assert case_response.json()["duplicate_analysis"]["distance_meters"] is None
    assert case_response.json()["duplicate_analysis"]["classification"] == "possible_duplicate"
    assert case.duplicate_analysis.matched_reference_id == OTHER
    assert batch.items[0].metadata["matched_reference_id"] == OTHER


def test_reporter_graph_omits_another_citizens_duplicate():
    own_key, other_key = f"case:{OWN}", f"case:{OTHER}"
    graph = KnowledgeGraphSubgraph.model_validate({
        "root_node_key": own_key,
        "nodes": [
            {"node_id": "own", "node_type": "case", "canonical_key": own_key,
             "display_name": OWN, "case_references": [OWN, OTHER]},
            {"node_id": "other", "node_type": "case", "canonical_key": other_key,
             "display_name": OTHER, "case_references": [OWN]},
        ],
        "edges": [{
            "edge_id": "duplicate", "canonical_edge_key": "duplicate",
            "from_node": own_key, "to_node": other_key, "relation_type": "DUPLICATE_OF",
            "case_reference": OWN, "explanation": f"Duplicate of {OTHER}",
        }],
    })

    visible = knowledge_graph._sanitize_subgraph_for_citizen(graph, OWN)

    assert visible.total_nodes == 1
    assert visible.total_edges == 0
    assert OTHER not in visible.model_dump_json()
    assert OTHER in graph.model_dump_json()
