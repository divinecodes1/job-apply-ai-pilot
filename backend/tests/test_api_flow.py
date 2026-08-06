from fastapi.testclient import TestClient


def _register_and_login(client: TestClient, email: str) -> str:
    resp = client.post("/api/auth/register", json={"email": email, "password": "correct horse battery staple"})
    assert resp.status_code == 201, resp.text
    return resp.json()["access_token"]


def _auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_health(client: TestClient):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_full_pipeline_flow(client: TestClient):
    token = _register_and_login(client, "candidate@example.com")
    headers = _auth_headers(token)

    candidate_payload = {
        "full_name": "Jordan Candidate",
        "skills": ["python", "kubernetes", "azure", "ci/cd"],
        "education": [{"field": "computer science"}],
        "experience": [{"title": "Backend Intern"}],
        "projects": [{"name": "p1"}, {"name": "p2"}],
        "languages": [{"language": "English", "level": "C1"}],
        "weekly_availability_hours": 20,
        "preferred_locations": ["Berlin"],
        "target_job_categories": ["werkstudent_employment"],
    }
    resp = client.post("/api/candidates/me", json=candidate_payload, headers=headers)
    assert resp.status_code == 201, resp.text

    job_payload = {
        "company": "Acme GmbH",
        "title": "Werkstudent Cloud Engineer",
        "location": "Berlin",
        "description": (
            "Werkstudent Cloud Engineer, 20 hours/week. "
            "Required: Python, Kubernetes, Azure, CI/CD. English C1 required."
        ),
    }
    resp = client.post("/api/jobs", json=job_payload, headers=headers)
    assert resp.status_code == 201, resp.text
    ingest = resp.json()
    assert ingest["is_duplicate"] is False
    assert ingest["match_report"]["eligibility_decision"] == "eligible"
    assert ingest["match_report"]["total_score"] > 0
    job_id = ingest["job"]["id"]

    # Re-submitting the same posting should be detected as a duplicate.
    resp = client.post("/api/jobs", json=job_payload, headers=headers)
    assert resp.status_code == 201
    assert resp.json()["is_duplicate"] is True

    resp = client.post("/api/applications", json={"job_id": job_id}, headers=headers)
    assert resp.status_code == 201, resp.text
    application = resp.json()
    assert application["stage"] == "discovered"

    resp = client.patch(
        f"/api/applications/{application['id']}/stage",
        json={"stage": "documents_ready", "notes": "Resume generated"},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["stage"] == "documents_ready"

    resp = client.get("/api/applications", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1

    resp = client.post(
        "/api/documents/generate",
        json={
            "job_id": job_id,
            "application_id": application["id"],
            "doc_type": "resume",
            "master_variant": "cloud_devops_engineering",
        },
        headers=headers,
    )
    assert resp.status_code == 201, resp.text
    document = resp.json()
    assert document["doc_type"] == "resume"
    assert document["approval_status"] == "pending"
    assert document["application_id"] == application["id"]

    resp = client.patch(
        f"/api/documents/{document['id']}/approval",
        json={"approval_status": "approved"},
        headers=headers,
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["approval_status"] == "approved"

    resp = client.get("/api/audit-events", headers=headers)
    assert resp.status_code == 200
    events = resp.json()
    assert any(event["action"] == "application_created" for event in events)
    assert any(event["action"] == "generated_resume" for event in events)

    resp = client.get(f"/api/documents/{document['id']}/content", headers=headers)
    assert resp.status_code == 200, resp.text
    assert "Jordan Candidate" in resp.json()["content"]

    resp = client.post(
        "/api/screening-answers/generate",
        json={
            "application_id": application["id"],
            "questions": ["What is your weekly availability?", "What relevant skills do you have?"],
        },
        headers=headers,
    )
    assert resp.status_code == 200, resp.text
    assert len(resp.json()["answers"]) == 2

    resp = client.post(
        "/api/automation/prepare",
        json={"application_id": application["id"]},
        headers=headers,
    )
    assert resp.status_code == 200, resp.text
    automation = resp.json()
    assert automation["submission_allowed"] is False
    assert automation["manual_takeover_required"] is True
    assert automation["stage"] == "form_prepared"

    resp = client.post(
        "/api/follow-ups/scan-email",
        json={
            "application_id": application["id"],
            "email_text": "Thank you for applying. We would like to invite you to an interview.",
        },
        headers=headers,
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["detected_stage"] == "interview"

    resp = client.post(
        "/api/follow-ups/draft",
        json={"application_id": application["id"]},
        headers=headers,
    )
    assert resp.status_code == 200, resp.text
    assert "Follow-up" in resp.json()["subject"]

    resp = client.post(
        "/api/discovery/run",
        json={"query": "cloud", "location": "Berlin", "limit": 2},
        headers=headers,
    )
    assert resp.status_code == 200, resp.text
    discovery = resp.json()
    assert discovery["source"] == "local_discovery"
    assert discovery["created"] + discovery["duplicates"] == 2


def test_candidate_required_before_job_ingest(client: TestClient):
    token = _register_and_login(client, "nocandidate@example.com")
    resp = client.post(
        "/api/jobs",
        json={"description": "Werkstudent role, 20 hours/week."},
        headers=_auth_headers(token),
    )
    assert resp.status_code == 404
